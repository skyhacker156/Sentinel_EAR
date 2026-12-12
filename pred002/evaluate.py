"""PRED-002-I frozen primary evaluation (PRED-002-I_PROTOCOL.md section 4). Stdlib only.

  python -m pred002.evaluate SESSION_DIR [SESSION_DIR ...]   (chronological order; each has rows.csv)

No hyperparameters, no search. OLS with symbol intercepts and common slopes.
Baseline B: ret_30s_bp ~ symbol + mom_bp + flow.   Full F: B + nli.
Training = first floor(n/2) sessions, held-out = the rest. z-scores from training rows only.
"""
import csv
import json
import math
from pathlib import Path
import sys

SYMS = ('BTC-USD', 'ETH-USD', 'SOL-USD')
Y, BASE, BOOK = 'ret_30s_bp', ('mom_bp', 'flow'), 'nli'
MIN_SESSIONS, MIN_TRAIN, MIN_TEST, MIN_COVERAGE, ALPHA, NW_LAG = 2, 1500, 1500, 0.70, 0.01, 4


def load(dirs):
    sessions = []
    for d in dirs:
        with open(Path(d) / 'rows.csv', newline='', encoding='utf8') as fh:
            sessions.append(list(csv.DictReader(fh)))
    return sessions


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
    k = len(sessions) // 2
    train = [r for s in sessions[:k] for r in s if eligible(r)]
    test = [r for s in sessions[k:] for r in s if eligible(r)]
    chk['sample'] = dict(sessions=len(sessions), train_rows=len(train), test_rows=len(test),
                         pass_=len(sessions) >= MIN_SESSIONS and len(train) >= MIN_TRAIN and len(test) >= MIN_TEST)
    if not chk['sample']['pass_'] or not train or not test:
        return out
    cols = (*BASE, BOOK)
    stats = {}
    for s in SYMS:
        rr = [r for r in train if r['symbol'] == s]
        stats[s] = {}
        for c in cols:
            v = [float(r[c]) for r in rr]
            if len(v) < 2:
                raise ValueError(f'no training rows for {s}')
            mu = sum(v) / len(v)
            sd = math.sqrt(sum((x - mu) ** 2 for x in v) / (len(v) - 1))
            if sd == 0:
                raise ValueError(f'degenerate {c} for {s}')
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
    print(json.dumps(evaluate(load(sys.argv[1:])), indent=1, default=str))
