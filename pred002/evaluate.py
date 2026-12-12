"""PRED-002-I frozen primary evaluation (PRED-002-I_PROTOCOL.md sections 4 and 7). Stdlib only.

  python -m pred002.evaluate SESSION_DIR_1 ... SESSION_DIR_6   (campaign order)

Each directory is a capture output (authorization.json, session.json, summary.json, raw.jsonl).
Admission rejects sizing sessions, other candidates, duplicates, overlaps, misordering and any
campaign other than exactly N_EVAL sessions; rows are recomputed from raw.jsonl by replay.
No hyperparameters, no search. OLS with symbol intercepts and common slopes.
Baseline B: ret_30s_bp ~ symbol + mom_bp + flow.   Full F: B + nli.
Training = sessions 1-3, held-out = sessions 4-6. z-scores from training rows only.
"""
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import sys

from pred002 import replay as rp
from pred002.admission import N_EVAL, AdmissionError, check_authorization

SYMS = ('BTC-USD', 'ETH-USD', 'SOL-USD')
Y, BASE, BOOK = 'ret_30s_bp', ('mom_bp', 'flow'), 'nli'
MIN_TRAIN, MIN_TEST, MIN_COVERAGE, ALPHA, NW_LAG = 1500, 1500, 0.70, 0.01, 4


def admit(dirs):
    """Return per-session rows (as CSV-string dicts) or raise AdmissionError."""
    if len(dirs) != N_EVAL:
        raise AdmissionError(f'exactly {N_EVAL} evaluation sessions required; no interim evaluation')
    seen = dict(session=set(), release=set(), raw=set(), path=set())
    gate, prev_end, out = None, None, []
    for i, d in enumerate(map(Path, dirs), 1):
        real = d.resolve()
        if real in seen['path']:
            raise AdmissionError(f'duplicate session directory {d}')
        seen['path'].add(real)
        meta = json.loads((d / 'session.json').read_text(encoding='utf8'))
        auth_bytes = (d / 'authorization.json').read_bytes()
        if hashlib.sha256(auth_bytes).hexdigest() != meta['authorization_sha256']:
            raise AdmissionError(f'{d}: authorization does not match session record')
        auth = check_authorization(auth_bytes, meta['start_utc_ns'])
        if auth['purpose'] != 'evaluation' or meta['purpose'] != 'evaluation':
            raise AdmissionError(f'{d}: sizing sessions are not admissible as evaluation data')
        if auth['release_id'] != meta['release_id'] or auth['campaign_index'] != meta['campaign_index']:
            raise AdmissionError(f'{d}: session record disagrees with authorization')
        if auth['campaign_index'] != i:
            raise AdmissionError(f'{d}: campaign_index {auth["campaign_index"]} given in position {i}')
        g = (auth['sizing_release_id'], auth['sizing_raw_sha256'])
        if gate is None:
            gate = g
        elif g != gate:
            raise AdmissionError(f'{d}: sessions cite different sizing gates')
        raw = (d / 'raw.jsonl').read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        lines = raw.splitlines()
        if not lines:
            raise AdmissionError(f'{d}: empty raw archive')
        first, last = json.loads(lines[0]), json.loads(lines[-1])
        if any(json.loads(x)['session'] != meta['session'] for x in lines):
            raise AdmissionError(f'{d}: raw records from another session')
        start, end = first['utc_ns'], last['utc_ns']
        if start < meta['start_utc_ns'] or end < start:
            raise AdmissionError(f'{d}: raw times precede session start or are reversed')
        for key, value in (('session', meta['session']), ('release', auth['release_id']), ('raw', digest)):
            if value in seen[key]:
                raise AdmissionError(f'{d}: duplicate {key}')
            seen[key].add(value)
        if auth['release_id'] == gate[0] or digest == gate[1]:
            raise AdmissionError(f'{d}: sizing session reused as evaluation')
        if prev_end is not None and start <= prev_end:
            raise AdmissionError(f'{d}: overlaps or precedes the previous session')
        prev_end = end
        rows = rp.build_rows(rp.replay_file(d / 'raw.jsonl'))
        buf = io.StringIO()
        cols = sorted({k for r in rows for k in r})
        w = csv.DictWriter(buf, cols, lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k: '' if r.get(k) is None else repr(r[k]) if isinstance(r.get(k), float) else r.get(k) for k in cols})
        out.append(list(csv.DictReader(io.StringIO(buf.getvalue()))))
    return out


def eligible(r):
    return r['valid'] == 'True' and all(r.get(k, '') != '' for k in (Y, *BASE, BOOK))


def solve(a, b):
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for c in range(n):
        p = max(range(c, n), key=lambda i: abs(m[i][c]))
        if abs(m[p][c]) < 1e-12:
            raise ValueError('singular design')
        m[c], m[p] = m[p], m[c]
        for i in range(n):
            if i != c:
                f = m[i][c] / m[c][c]
                m[i] = [x - f * y for x, y in zip(m[i], m[c])]
    return [m[i][n] / m[i][i] for i in range(n)]


def ols(X, y):
    k = len(X[0])
    xtx = [[sum(r[i] * r[j] for r in X) for j in range(k)] for i in range(k)]
    xty = [sum(r[i] * v for r, v in zip(X, y)) for i in range(k)]
    return solve(xtx, xty)


def design(rows, stats, cols):
    X = []
    for r in rows:
        z = [(float(r[c]) - stats[r['symbol']][c][0]) / stats[r['symbol']][c][1] for c in cols]
        X.append([1.0 if r['symbol'] == s else 0.0 for s in SYMS] + z)
    return X


def nw_tstat(d, lag):
    n = len(d)
    mu = sum(d) / n
    e = [x - mu for x in d]
    var = sum(x * x for x in e) / n
    for k in range(1, lag + 1):
        var += 2 * (1 - k / (lag + 1)) * sum(e[i] * e[i - k] for i in range(k, n)) / n
    return mu / math.sqrt(var / n) if var > 0 else float('nan')


def evaluate(sessions):
    out = dict(protocol='PRED-002-I primary', accepted=False, checks={})
    chk = out['checks']
    allrows = [r for s in sessions for r in s]
    cover = {}
    for s in SYMS:
        rr = [r for r in allrows if r['symbol'] == s]
        cover[s] = sum(r['valid'] == 'True' for r in rr) / len(rr) if rr else 0.0
    chk['coverage'] = dict(values=cover, pass_=all(v >= MIN_COVERAGE for v in cover.values()))
    k = N_EVAL // 2
    train = [r for s in sessions[:k] for r in s if eligible(r)]
    test = [r for s in sessions[k:] for r in s if eligible(r)]
    chk['sample'] = dict(sessions=len(sessions), train_rows=len(train), test_rows=len(test),
                         pass_=len(sessions) == N_EVAL and len(train) >= MIN_TRAIN and len(test) >= MIN_TEST)
    if not chk['sample']['pass_'] or not train or not test:
        return out
    cols = (*BASE, BOOK)
    stats = {}
    for s in SYMS:
        rr = [r for r in train if r['symbol'] == s]
        stats[s] = {}
        for c in cols:
            v = [float(r[c]) for r in rr]
            mu = sum(v) / len(v) if len(v) >= 2 else 0.0
            sd = math.sqrt(sum((x - mu) ** 2 for x in v) / (len(v) - 1)) if len(v) >= 2 else 0.0
            if sd == 0:  # cannot standardize: not evaluable, therefore not accepted
                chk['evaluable'] = dict(reason=f'no or constant training {c} for {s}', pass_=False)
                return out
            stats[s][c] = (mu, sd)
    ytr, yte = [float(r[Y]) for r in train], [float(r[Y]) for r in test]
    bB = ols([x[:5] for x in design(train, stats, cols)], ytr)
    bF = ols(design(train, stats, cols), ytr)
    out['coefficients'] = dict(baseline=bB, full=bF)
    chk['A1_sign'] = dict(nli_coef=bF[5], pass_=bF[5] > 0)
    Xte = design(test, stats, cols)
    eB = [y - sum(a * b for a, b in zip(x[:5], bB)) for x, y in zip(Xte, yte)]
    eF = [y - sum(a * b for a, b in zip(x, bF)) for x, y in zip(Xte, yte)]
    byt, bysym = {}, {s: 0.0 for s in SYMS}
    for r, b, f in zip(test, eB, eF):
        dl = b * b - f * f
        byt[int(r['utc_ns'])] = byt.get(int(r['utc_ns']), 0.0) + dl  # pooled across symbols per timestamp
        bysym[r['symbol']] += dl
    d = [byt[k] for k in sorted(byt)]
    t = nw_tstat(d, NW_LAG)
    p = 0.5 * math.erfc(t / math.sqrt(2)) if t == t else float('nan')
    chk['A2_heldout'] = dict(timestamps=len(d), mean_loss_diff=sum(d) / len(d), nw_t=t, p_one_sided=p, pass_=p < ALPHA)
    chk['A3_symbols'] = dict(delta_sse=bysym, pass_=sum(v > 0 for v in bysym.values()) >= 2)
    out['accepted'] = all(v['pass_'] for v in chk.values())
    return out


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    try:
        sessions = admit(sys.argv[1:])
    except (AdmissionError, OSError, KeyError, ValueError) as exc:
        raise SystemExit(f'refused: {exc}')
    print(json.dumps(evaluate(sessions), indent=1, default=str))
