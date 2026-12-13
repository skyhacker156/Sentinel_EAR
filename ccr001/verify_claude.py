"""CCR-001-I-V: Claude independent offline controls for Codex 8e428be against CCR-001-B-C2.
Synthetic data only. Reference logic below is written from the protocol text, not from analysis.py.
Run from repo root: python -IB ccr001/verify_claude.py"""
import hashlib
import io
import json
from math import log, isfinite
from pathlib import Path
import random
import statistics
import sys
import tempfile
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import acquire as Q
import analysis as A
import integrity as I

H, M = 3600, 900
RESULTS = []


def check(name, cond, detail=''):
    RESULTS.append((name, bool(cond), detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' | ' + detail if detail else ''))


def synthetic(first, end, seed=5, gap=0.02):
    """15-min candles {start: (open, close)} from first-721h-15m to end+26h; heavy tails; random gaps."""
    rnd = random.Random(seed)
    p, out = 100.0, {}
    for t in range(first - 722 * H, end + 26 * H, M):
        o = p
        step = rnd.gauss(0, 0.002) if rnd.random() > 0.004 else rnd.gauss(0, 0.04)
        p = o * np.exp(step)
        if rnd.random() > gap:
            out[t] = (o, p)
    return out


# ---------- reference implementation from protocol text ----------
def ref_r(pr, t):
    a, b = pr.get(t - H - M), pr.get(t - M)           # C(t-1h), C(t): closes of candles ending t-1h, t
    return log(b[1] / a[1]) if a and b else None


def ref_select(pr, first, end):
    E_cand, out = [], []
    lastE = lastO = None
    for t in range(first, end, H):
        r = ref_r(pr, t)
        hist = [ref_r(pr, t - k * H) for k in range(1, 721)]         # tau = t-1h .. t-720h: 720 returns
        hist = [x for x in hist if x is not None]
        sd = statistics.stdev(hist) if len(hist) >= 648 else 0.0
        if r is None or not sd > 0:
            continue
        if abs(r) >= 3 * sd:
            E_cand.append(t)
            if lastE is None or not (t - 24 * H <= lastE < t):
                lastE = t
                out.append((t, 'E', 1 if r > 0 else -1, sd))
        elif sd <= abs(r) < 2 * sd:
            aftermath = any(t - 24 * H <= c <= t for c in E_cand)
            if not aftermath and (lastO is None or not (t - 24 * H <= lastO < t)):
                lastO = t
                out.append((t, 'O', 1 if r > 0 else -1, sd))
    return out, E_cand


def main():
    first, end = A.FIRST, A.FIRST + 59 * 24 * H   # 2017-01-01..2017-03-01, month-aligned like the frozen spans
    A.FIRST, A.END = first, end            # small span; analysis reads module globals at call time
    pr = synthetic(first, end)

    # 1 selection and sigma equal an independent brute-force reference
    sel, blocked, _ = A.select(A.signals(pr))
    ref, E_cand = ref_select(pr, first, end)
    same = [(e.t, e.kind, e.d) for e in sel] == [(t, k, d) for t, k, d, _ in ref]
    sig = max((abs(e.sigma - s) for e, (_, _, _, s) in zip(sel, ref)), default=0)
    kinds = {k: sum(1 for x in ref if x[1] == k) for k in 'EO'}
    check('C1 selection == protocol reference', same and sig < 1e-12,
          f'events={len(sel)} {kinds} E-candidates={len(E_cand)} max|dsigma|={sig:.1e}')
    check('C1b fixture exercises E cooldown and O aftermath',
          len(E_cand) > kinds['E'] and kinds['E'] >= 3 and kinds['O'] >= 20)

    # 2 causality: deleting every candle starting at or after T leaves selection for t <= T unchanged
    T = first + 30 * 24 * H
    cut = {k: v for k, v in pr.items() if k < T}
    sel2, _, _ = A.select(A.signals(cut))
    before = [(e.t, e.kind, e.d) for e in sel if e.t <= T]
    check('C2 selection invariant to future candle deletion', before ==
          [(e.t, e.kind, e.d) for e in sel2 if e.t <= T], f'{len(before)} events <= T')
    # and an event whose exit candle is deleted stays selected (unmeasured), still holding cooldown
    e0 = next(e for e in sel if e.kind == 'E')
    drop = dict(pr)
    drop.pop(e0.t + M + 24 * H, None)
    sel3, _, _ = A.select(A.signals(drop))
    meas, counts = A.measure(drop, sel3)
    check('C2b missing exit -> unmeasured, not deselected', any(e.t == e0.t for e in sel3)
          and all(e.t != e0.t for e in meas) and [e.t for e in sel3] == [e.t for e in sel])

    # 3 bootstrap: Pool multiplicities equal explicit month resampling with the same draws
    span = (A.CONF, A.CONF + 48 * 0 + (A.END if False else 0))
    span = (1640995200, 1767225600)
    pool = A.Pool(span)
    rnd = random.Random(9)
    pts = [(1640995200 + rnd.randrange(0, 1461) * 86400 + rnd.randrange(24) * H, rnd.choice((1, -1)),
            rnd.gauss(0, 300), 1.0) for _ in range(300)]
    got = A.balance(pool, pts)
    idx = np.random.Generator(np.random.PCG64(20261213)).integers(48, size=(10000, 48))
    bym = {}
    for t, s, g, w in pts:
        bym.setdefault(A.month(t) - A.month(span[0]), []).append((s, g, w))

    def explicit(months):
        out = []
        for d in (1, -1):
            num = den = 0.0
            for m in months:
                for s, g, w in bym.get(m, []):
                    if s == d:
                        num += g * w
                        den += w
            out.append(num / den if den else float('nan'))
        return (out[0] + out[1]) / 2
    diffs = [abs(explicit(idx[r]) - got[r + 1]) for r in range(300)]
    check('C3 bootstrap == explicit pooled resample (300 replicates)',
          max(diffs) < 1e-9 and abs(explicit(range(48)) - got[0]) < 1e-9, f'max diff {max(diffs):.1e}')

    # 4 placebo construction and weights by hand
    w = 168 * H
    t0 = 1640995200 + 200 * 24 * H + 5 * H
    lo, hi = 1640995200 + 0, t0 + 6 * w            # +6 week placebo lies outside (hi exclusive)
    pp = {t: (1.0, 1.0) for t in range(lo - 10 * w, hi + 10 * w, M)}
    pp.pop(t0 - 3 * w + M)                         # k=-3 entry invalid -> dropped
    blk = {t0 + 2 * w}                              # k=+2 blocked
    ev = [A.Event(t0, 'E', -1, 1.0), A.Event(t0 + 7 * H, 'O', 1, 1.0)]
    out = list(A.placebo(pp, ev, blk, (lo, hi)))
    ks = sorted((t - t0) // w for t, *_ in out)
    check('C4 placebo retention, exclusions and 1/n weights',
          ks == [-6, -5, -4, -2, -1, 1, 3, 4, 5] and all(abs(x[3] - 1 / 9) < 1e-15 and x[1] == -1 for x in out),
          f'retained k={ks}')

    # 5 economic excess point estimate equals brute force (synthetic, descriptive Part II)
    sp = (first, end)
    pool2 = A.Pool(sp)
    m2, _ = A.measure(pr, sel)
    eco = A.economic(pool2, pr, m2, sp)
    base = {}
    for h in range(24):
        v = [A.gross(pr, t) for t in range(first + h * H, end, 24 * H)]
        base[h] = np.mean([x for x in v if x is not None])
    for d, rule in ((1, 'L-cont'), (-1, 'L-rev')):
        rows = [(e.t, v[24 * H]) for e, v in m2.items() if e.kind == 'E' and e.d == d]
        if rows:
            bf = np.mean([g - base[t // H % 24] for t, g in rows])
            net = np.mean([g for _, g in rows]) - 60
            got_e, got_n = eco[rule][60]['excess']['mean_bp'], eco[rule][60]['net']['mean_bp']
            check(f'C5 Part II {rule} excess/net == brute force', abs(bf - got_e) < 1e-9 and abs(net - got_n) < 1e-9,
                  f'n={len(rows)}')

    # 6 raw two-sided p with exact-zero ties
    z = A.describe(np.zeros(10001))
    check('C6 p>1 under all-zero ties (limitation, not decision-bearing)', z['p'] == 2.0, f"p={z['p']}")
    hp = {1: {k: {'p': 2.0} for k in ('E', 'O', 'delta')}, 2: {k: {'p': 0.01} for k in ('E', 'O', 'delta')},
          3: {k: {'p': None} for k in ('E', 'O', 'delta')}}
    A.holm(hp)
    check('C6b Holm caps at 1, keeps undefined slot', hp[2]['delta']['holm_p'] == 0.03 and
          hp[1]['delta']['holm_p'] == 1.0 and hp[3]['delta']['holm_p'] is None)

    # 7 decision labels
    yrs = lambda vals, ne=12: {2022 + i: {'delta': {'mean_bp': v}, 'n': {'E+1': ne}} for i, v in enumerate(vals)}
    D = A.decision
    check('C7 labels', D({'ci95': [5, 90], 'mean_bp': 40}, yrs([1, 1, 1, -1]))['label'] == 'CONFIRMED'
          and D({'ci95': [5, 90], 'mean_bp': 40}, yrs([1, 1, 0, None]))['label'].startswith('REGIME')
          and D({'ci95': [5, 90], 'mean_bp': 40}, yrs([1, 1, 1, 1], ne=9))['label'].startswith('REGIME')
          and D({'ci95': [-40, 45], 'mean_bp': 1}, yrs([1] * 4))['label'] == 'BOUNDED NULL'
          and D({'ci95': [-60, 45], 'mean_bp': 1}, yrs([1] * 4))['label'] == 'INCONCLUSIVE')

    # 8 integrity: full-plan fake archive (acquire.run), pass, then tamper and wrong seal fail closed
    class R(io.BytesIO):
        status = 200
        def __enter__(self): return self
        def __exit__(self, *a): return False
    def opener(req, timeout=30):
        q = req.full_url
        s = Q.calendar.timegm(Q.time.strptime(q.split('start=')[1].split('&')[0], '%Y-%m-%dT%H:%M:%SZ'))
        e = Q.calendar.timegm(Q.time.strptime(q.split('end=')[1], '%Y-%m-%dT%H:%M:%SZ'))
        return R(json.dumps([[t, 99.0, 102.0, 100.0, 101.0, 1.5] for t in range(e, s - 1, -M)]).encode())
    d = Path(tempfile.mkdtemp()) / 'arch'
    Q.time.sleep, real = (lambda x: None), Q.time.sleep
    summ = Q.run(d, opener, pause=0)
    Q.time.sleep = real
    seal = hashlib.sha256((d / 'SEAL.sha256').read_bytes()).hexdigest()
    rep, prices = I.inspect_archive(d, seal)
    check('C8 integrity accepts clean full-plan archive', summ['protocol'] == 'CCR-001-B-C2' and
          len(prices) == 318628 and rep['coverage_missing'] == 0)
    for label, mutate, expect in (
            ('wrong external seal', lambda: None, 'external seal'),
            ('raw byte flipped', lambda: (d / 'raw' / ('0005_%d.json' % Q.windows()[5][0])).write_bytes(
                (d / 'raw' / ('0005_%d.json' % Q.windows()[5][0])).read_bytes().replace(b'101.0', b'101.1', 1)),
             'response hash')):
        mutate()
        try:
            I.inspect_archive(d, seal if expect != 'external seal' else '0' * 64)
            check('C8 ' + label, False)
        except I.Stop as e:
            check('C8 fails closed: ' + label, expect in str(e), str(e)[:40])

    n = len(RESULTS)
    ok = sum(1 for _, c, _ in RESULTS if c)
    print(f'CLAUDE CONTROLS {ok}/{n} PASS (synthetic only; no historical data)')
    return 0 if ok == n else 1


if __name__ == '__main__':
    sys.exit(main())
