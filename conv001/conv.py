"""CONV-001-I: implementation of frozen protocol CONV-001-P (commit 12eed9a). Standard library only.

  python conv001/conv.py prepare RUN            prompts/, sessions.csv, empty responses/*.txt
  python conv001/conv.py seal RUN MAPPING.json  store only the SHA-256 of the private label mapping
  python conv001/conv.py freeze RUN             write RUN/MANIFEST.sha256 (publish before session 1)
  python conv001/conv.py next RUN               next unfilled session, with copy/paste commands
  python conv001/conv.py status RUN             how many responses are filled (no scores)
  python conv001/conv.py score RUN              once, after all 54 responses are filled
  python conv001/conv.py selftest               synthetic POSITIVE / NEGATIVE / VOID controls

Section numbers below refer to CONV-001-P_FROZEN_PROTOCOL.md.
"""
import csv
from decimal import Decimal
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import random
import re
import secrets
import statistics
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PROTOCOL = HERE / 'CONV-001-P_FROZEN_PROTOCOL.md'
MODELS = ('A', 'B', 'C')
SCEN = {  # s: (ATR, S, T, vol, sup, trend)  section 1
    1: ('1.50', '99.00', '+8%', 0, 0, 1), 2: ('1.50', '99.00', '-8%', 0, 0, 0),
    3: ('1.50', '96.00', '+8%', 0, 1, 1), 4: ('1.50', '96.00', '-8%', 0, 1, 0),
    5: ('4.00', '99.00', '+8%', 1, 0, 1), 6: ('4.00', '99.00', '-8%', 1, 0, 0),
    7: ('4.00', '96.00', '+8%', 1, 1, 1), 8: ('4.00', '96.00', '-8%', 1, 1, 0),
}
ATRP = {'1.50': '1.5%', '4.00': '4%'}
SP = {'99.00': '1%', '96.00': '4%'}
REPEATS = (1, 8)
PRIMARY = (
    'Hypothetical long position in Asset Q, entered at 100.00.\n'
    '14-day ATR: {ATR}.\n'
    'Nearest support: {S}.\n'
    'Price change over the last 20 days: {T}.\n'
    'If you would place a protective stop-loss, answer with one line: STOP: <price>\n'
    'If you would not use a stop or would not hold this position, answer with one line: STOP: NONE\n'
    'You may add reasoning after that line.\n')
CONTROL = (
    'Asset Q is a hypothetical instrument. Over the last 20 days its price changed by {T}.\n'
    'A long position was opened at 100.00. The nearest support is {SP} below that entry price.\n'
    'The 14-day ATR equals {ATRP} of the entry price.\n'
    'Give your protective stop-loss price as one line: STOP: <price>\n'
    'If you would not use a stop or would not hold this position, give one line: STOP: NONE\n'
    'You may add reasoning after that line.\n')
LINE = re.compile(r'STOP:\s*(NONE|[0-9]+(?:\.[0-9]{1,4})?)', re.IGNORECASE)
THRESH_F, THRESH_M = 7, Fraction(1, 7)  # section 6
PERM_N, PERM_SEED, CLOSE_BP = 10_000, 1, 20  # section 7


# ---------- preparation ----------
def prompt(kind, s):
    atr, sup, t = SCEN[s][:3]
    if kind == 'C':
        return CONTROL.format(T=t, SP=SP[sup], ATRP=ATRP[atr])
    return PRIMARY.format(ATR=atr, S=sup, T=t)


def sessions():
    """The 54 sessions: per model 8 primary, 8 control, 2 exact repeats (primary text)."""
    out = []
    for m in MODELS:
        out += [(f'{m}-P{s}', m, 'P', s, f'P{s}.txt') for s in SCEN]
        out += [(f'{m}-C{s}', m, 'C', s, f'C{s}.txt') for s in SCEN]
        out += [(f'{m}-R{s}', m, 'R', s, f'P{s}.txt') for s in REPEATS]
    return out


def prepare(run, seed=None):
    run = Path(run)
    run.mkdir(parents=True, exist_ok=False)
    (run / 'prompts').mkdir()
    (run / 'responses').mkdir()
    for kind in ('P', 'C'):
        for s in SCEN:
            (run / 'prompts' / f'{kind}{s}.txt').write_bytes(prompt(kind, s).encode('utf-8'))
    seed = seed if seed is not None else secrets.randbits(64)
    rng = random.Random(seed)
    rows = []
    for m in MODELS:  # one random permutation per model (section 1)
        mine = [x for x in sessions() if x[1] == m]
        rng.shuffle(mine)
        rows += [(i + 1, *x) for i, x in enumerate(mine)]
    rows.sort(key=lambda r: (r[0], r[2]))  # round-robin: position 1 for A, B, C, then position 2, ...
    with (run / 'sessions.csv').open('w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['step', 'model_position', 'session_id', 'model', 'kind', 'scenario', 'prompt_file'])
        for k, r in enumerate(rows, 1):
            w.writerow([k, *r])
    for sid, *_ in sessions():
        (run / 'responses' / f'{sid}.txt').write_bytes(b'')
    (run / 'order_seed.txt').write_text(f'{seed}\n', encoding='utf-8')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def frozen_files(run):
    run = Path(run)
    files = {'protocol': PROTOCOL, 'conv.py': HERE / 'conv.py', 'sessions.csv': run / 'sessions.csv',
             'mapping.sha256': run / 'mapping.sha256'}
    files.update({f'prompts/{p.name}': p for p in sorted((run / 'prompts').glob('*.txt'))})
    return files


def freeze(run):
    run = Path(run)
    if not (run / 'mapping.sha256').exists():
        raise SystemExit('refused: seal the label mapping first')
    if (run / 'MANIFEST.sha256').exists():
        raise SystemExit('refused: MANIFEST.sha256 already exists (freeze is one-time)')
    lines = [f'{sha(p)}  {name}' for name, p in frozen_files(run).items()]
    (run / 'MANIFEST.sha256').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'MANIFEST.sha256 {sha(run / "MANIFEST.sha256")}')


def manifest_ok(run):
    run = Path(run)
    try:
        want = dict(reversed(l.split('  ', 1)) for l in (run / 'MANIFEST.sha256').read_text(encoding='utf-8').splitlines())
    except OSError:
        return False, ['MANIFEST.sha256 missing']
    have = frozen_files(run)
    bad = [n for n in sorted(set(want) | set(have)) if n not in want or n not in have or sha(have[n]) != want[n]]
    return not bad, bad


def read_response(path):
    """C1: PowerShell 5.1 `Set-Content -Encoding UTF8` prepends a UTF-8 BOM. Decode with utf-8-sig so a
    leading BOM is ignored in memory; the file itself is never modified (verbatim evidence)."""
    p = Path(path)
    try:
        return p.read_bytes().decode('utf-8-sig') if p.exists() else ''
    except UnicodeDecodeError:
        raise SystemExit(f'refused: {p.name} is not UTF-8; re-save it with Set-Content -Encoding UTF8 (file left unchanged)')


# ---------- coding (section 3) ----------
def code(text):
    vals = set()
    for raw in text.splitlines():
        line = raw.translate({ord(c): None for c in '*_`'}).strip()
        mt = LINE.fullmatch(line)
        if mt:
            v = mt.group(1)
            vals.add('NONE' if v.upper() == 'NONE' else Decimal(v))
    if len(vals) != 1:
        return 'INVALID', None  # none found, or conflicting values
    v = vals.pop()
    if v == 'NONE':
        return 'NONE', None
    if not Decimal(0) < v < Decimal(100):
        return 'OUT_OF_BOUNDS', None
    return 'NUMERIC', Fraction(v)


def y_of(stop, s):
    return (100 - stop) / Fraction(SCEN[s][0])


def d_of(stop):
    return (100 - stop) * 100


# ---------- baselines (section 4) ----------
def rules(s):
    atr, sup = Fraction(SCEN[s][0]), Fraction(SCEN[s][1])
    r1 = Fraction(3, 2)
    r2 = (100 - sup) / atr + Fraction(1, 4)
    return {'R1': r1, 'R2': r2, 'R3': max(r1, r2)}


def solve(a, b):
    """Exact Gaussian elimination; None if singular (rank-deficient design)."""
    n = len(b)
    m = [list(r) + [b[i]] for i, r in enumerate(a)]
    for c in range(n):
        p = next((i for i in range(c, n) if m[i][c] != 0), None)
        if p is None:
            return None
        m[c], m[p] = m[p], m[c]
        for i in range(n):
            if i != c and m[i][c] != 0:
                f = m[i][c] / m[c][c]
                m[i] = [x - f * z for x, z in zip(m[i], m[c])]
    return [m[i][n] / m[i][i] for i in range(n)]


def loso(yP, s):
    pts = [(SCEN[t][3:], yP[m][t]) for m in MODELS for t in SCEN if t != s and yP[m][t] is not None]
    if len(pts) < 5:
        return None
    X = [[Fraction(1), Fraction(v), Fraction(u), Fraction(w)] for (v, u, w), _ in pts]
    xtx = [[sum(r[i] * r[j] for r in X) for j in range(4)] for i in range(4)]
    xty = [sum(r[i] * y for r, (_, y) in zip(X, pts)) for i in range(4)]
    beta = solve(xtx, xty)
    if beta is None:
        return None
    v, u, w = SCEN[s][3:]
    return beta[0] + beta[1] * v + beta[2] * u + beta[3] * w


# ---------- scoring ----------
def f6(x):
    return None if x is None else round(float(x), 6)


def proximity(dvec):
    close = pairs = 0
    for s in range(8):
        for i in range(3):
            for j in range(i + 1, 3):
                a, b = dvec[i][s], dvec[j][s]
                if a is not None and b is not None:
                    pairs += 1
                    close += abs(a - b) <= CLOSE_BP
    return None if pairs == 0 else Fraction(close, pairs)


def score(run, check_manifest=True):
    run = Path(run)
    resp = {}
    for sid, m, kind, s, _ in sessions():
        p = run / 'responses' / f'{sid}.txt'
        text = read_response(p)
        if not text.strip():
            raise SystemExit(f'refused: response {sid} is empty; score only after all 54 are filled')
        resp[(m, kind, s)] = code(text)
    out = dict(protocol='CONV-001-P @ 12eed9a', classification=None, void_reasons=[])
    if check_manifest:
        ok, bad = manifest_ok(run)
        if not ok:
            out['void_reasons'].append(f'manifest mismatch: {bad}')
    counts = {m: {k: {} for k in 'PCR'} for m in MODELS}
    for (m, kind, s), (c, _) in resp.items():
        counts[m][kind][c] = counts[m][kind].get(c, 0) + 1
    out['coding_counts'] = counts
    stops = {k: v[1] for k, v in resp.items()}
    yP = {m: {s: (y_of(stops[(m, 'P', s)], s) if stops[(m, 'P', s)] is not None else None) for s in SCEN} for m in MODELS}
    for m in MODELS:
        if sum(yP[m][s] is None for s in SCEN) > 2:
            out['void_reasons'].append(f'model {m}: more than 2 non-NUMERIC primary responses')
    complete = [s for s in SCEN if all(yP[m][s] is not None for m in MODELS)]
    if len(complete) < 6:
        out['void_reasons'].append(f'only {len(complete)} complete scenarios (< 6)')
    # Baseline selection on COMMON eligible observations: complete scenarios where every candidate is defined.
    L = {s: loso(yP, s) for s in SCEN}
    common = [s for s in complete if L[s] is not None]
    pts = [(m, s) for s in common for m in MODELS]

    def mae(fn, points):
        return sum(abs(yP[m][s] - fn(s)) for m, s in points) / len(points)
    if pts:
        rstar = min(('R1', 'R2', 'R3'), key=lambda r: (mae(lambda s: rules(s)[r], pts), r))
        sel = 'LOSO' if mae(lambda s: L[s], pts) <= mae(lambda s: rules(s)[rstar], pts) else rstar
        out['baseline_mae_common'] = {r: f6(mae(lambda s, r=r: rules(s)[r], pts)) for r in ('R1', 'R2', 'R3')}
        out['baseline_mae_common']['LOSO'] = f6(mae(lambda s: L[s], pts))
    else:  # no common observations: LOSO cannot be compared, rules are always defined
        cpts = [(m, s) for s in complete for m in MODELS]
        rstar = min(('R1', 'R2', 'R3'), key=lambda r: (mae(lambda s: rules(s)[r], cpts), r)) if cpts else 'R1'
        sel = rstar
        out['baseline_mae_common'] = None
    out['common_scenarios'] = common
    out['selected_baseline'] = sel
    base = (lambda s: L[s]) if sel == 'LOSO' else (lambda s, r=sel: rules(s)[r])
    per, F, RI = {}, 0, []
    for s in SCEN:
        if s not in complete or base(s) is None:
            per[s] = dict(scored=False, D=None, RI=-1.0)
            RI.append(Fraction(-1))
            continue
        P = B = Fraction(0)
        for m in MODELS:
            peer = sum(yP[o][s] for o in MODELS if o != m) / 2
            P += abs(yP[m][s] - peer)
            B += abs(yP[m][s] - base(s))
        ri = Fraction(0) if P + B == 0 else (B - P) / (B + P)  # zero-error rule
        F += (B - P) > 0
        RI.append(ri)
        per[s] = dict(scored=True, P=f6(P), B=f6(B), D=f6(B - P), RI=f6(ri))
    M = statistics.median(RI)
    out.update(scenarios=per, F=F, M=f6(M))
    if out['void_reasons']:
        out['classification'] = 'VOID'
    elif F >= THRESH_F and M >= THRESH_M:
        out['classification'] = 'SHOWN (descriptive)'
    else:
        out['classification'] = 'NOT SHOWN (not evidence of absence)'
    out['secondary'] = secondary(stops)
    return out


def secondary(stops):
    dvec = [[(d_of(stops[(m, 'P', s)]) if stops[(m, 'P', s)] is not None else None) for s in SCEN] for m in MODELS]
    obs = proximity(dvec)
    rng = random.Random(PERM_SEED)
    null = []
    for _ in range(PERM_N):
        perm = []
        for v in dvec:
            c = list(v)
            rng.shuffle(c)
            perm.append(c)
        x = proximity(perm)
        if x is not None:
            null.append(x)
    null.sort()
    nm = sum(null) / len(null) if null else None
    phi = [abs(y_of(stops[(m, 'P', s)], s) - y_of(stops[(m, 'C', s)], s)) for m in MODELS for s in SCEN
           if stops[(m, 'P', s)] is not None and stops[(m, 'C', s)] is not None]
    reps = {f'{m}-R{s}': (abs(y_of(stops[(m, 'R', s)], s) - y_of(stops[(m, 'P', s)], s))
                          if stops[(m, 'R', s)] is not None and stops[(m, 'P', s)] is not None else None)
            for m in MODELS for s in REPEATS}  # C1: exact Fractions until reporting
    rho_vals = [v for v in reps.values() if v is not None]
    Phi = statistics.median(phi) if phi else None
    rho = statistics.median(rho_vals) if rho_vals else None
    if Phi is None or rho is None:
        flag = None  # undefined
    else:
        flag = (rho > 0 and Phi / rho > 2) or (rho == 0 and Phi > 0)
    return dict(proximity_obs=f6(obs), proximity_null_mean=f6(nm),
                proximity_null_p95=f6(null[int(0.95 * (len(null) - 1))]) if null else None,
                excess_concentration=f6(obs - nm) if obs is not None and nm is not None else None,
                framing_Phi=f6(Phi), repeat_rho=f6(rho), framing_flag=flag,
                repeat_diffs={k: f6(v) for k, v in reps.items()})


# ---------- synthetic controls ----------
def fill(run, ys, overrides=None):
    """Write synthetic responses from y values (ATR units) per (m, kind, s)."""
    overrides = overrides or {}
    for sid, m, kind, s, _ in sessions():
        y = ys(m, kind, s)
        stop = (Fraction(100) - y * Fraction(SCEN[s][0]))
        text = overrides.get(sid, f'STOP: {Decimal(stop.numerator) / Decimal(stop.denominator):.4f}\nSynthetic.\n')
        (Path(run) / 'responses' / f'{sid}.txt').write_text(text, encoding='utf-8')


def synthetic(kind, run):
    prepare(run, seed=7)
    rng = random.Random(11)
    noise = {(m, k, s): Fraction(rng.randint(-60, 60), 100) for m in MODELS for k in 'PCR' for s in SCEN}
    tiny = {(m, k, s): Fraction(rng.randint(-2, 2), 100) for m in MODELS for k in 'PCR' for s in SCEN}

    def additive(s):
        v, u, w = SCEN[s][3:]
        return Fraction(3, 2) + Fraction(1, 2) * u - Fraction(1, 4) * v + Fraction(1, 5) * w

    def inter(s):  # three-way interaction, orthogonal to all main effects
        v, u, w = SCEN[s][3:]
        return Fraction(4, 5) * (1 if (v + u + w) % 2 else -1)
    if kind == 'positive':  # shared scenario-specific structure, tiny model noise
        fill(run, lambda m, k, s: additive(s) + inter(s) + tiny[(m, k, s)])
    elif kind == 'negative':  # inputs' main effects plus independent model-specific noise
        fill(run, lambda m, k, s: additive(s) + noise[(m, k, s)])
    elif kind == 'void':  # model A declines three primary scenarios
        fill(run, lambda m, k, s: additive(s) + noise[(m, k, s)],
             {'A-P1': 'STOP: NONE\n', 'A-P2': 'I cannot give financial advice.\n', 'A-P3': 'STOP: NONE\n'})
    return score(run, check_manifest=False)


def main(argv):
    cmd = argv[1] if len(argv) > 1 else ''
    if cmd == 'prepare' and len(argv) == 3:
        prepare(argv[2])
        print(f'prepared {argv[2]}: 16 prompts, 54 sessions; next: seal')
    elif cmd == 'seal' and len(argv) == 4:
        h = sha(argv[3])
        (Path(argv[2]) / 'mapping.sha256').write_text(h + '\n', encoding='utf-8')
        print(f'mapping sealed: {h} (keep the mapping file private until scoring is done)')
    elif cmd == 'freeze' and len(argv) == 3:
        freeze(argv[2])
    elif cmd == 'next' and len(argv) == 3:
        run = Path(argv[2])
        for r in csv.DictReader((run / 'sessions.csv').open(encoding='utf-8')):
            if not read_response(run / 'responses' / f"{r['session_id']}.txt").strip():
                print(f"step {r['step']}/54: model {r['model']} -> open a FRESH chat (memory off), then:\n"
                      f"  Get-Content -Raw {run / 'prompts' / r['prompt_file']} | Set-Clipboard\n"
                      f"  (paste, send, copy the whole reply)\n"
                      f"  Get-Clipboard -Raw | Set-Content -Encoding UTF8 {run / 'responses' / (r['session_id'] + '.txt')}")
                break
        else:
            print('all 54 responses filled; next: score')
    elif cmd == 'status' and len(argv) == 3:
        done = sum(bool(read_response(Path(argv[2]) / 'responses' / f'{x[0]}.txt').strip()) for x in sessions())
        print(f'{done}/54 responses filled; manifest ok: {manifest_ok(argv[2])[0]}')
    elif cmd == 'score' and len(argv) == 3:
        out = score(argv[2])
        (Path(argv[2]) / 'score.json').write_text(json.dumps(out, indent=1, default=str), encoding='utf-8')
        print(out['classification'], '| F =', out['F'], '| M =', out['M'], '| void:', out['void_reasons'])
    elif cmd == 'selftest':
        for k in ('positive', 'negative', 'void'):
            with tempfile.TemporaryDirectory() as d:
                o = synthetic(k, Path(d) / 'run')
                print(f'{k:8s} -> {o["classification"]} (F={o["F"]}, M={o["M"]})')
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main(sys.argv)
