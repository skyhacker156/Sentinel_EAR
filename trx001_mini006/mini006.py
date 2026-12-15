"""TRX-001-MINI-006: feedback-delay ablation for observers and the reliability monitor (exploratory; NOT verification).

Worlds A, B, C on the MINI-005 seeds (reused deliberately: the natural arm must reproduce MINI-005 byte-for-byte).
Generator, u paths, stage-1 cross-fitting, bases, EFF-C fit, RH/RH30/EST definitions and the monitor rule are spliced
verbatim from trx001_mini005/mini005.py. Only the availability time of each completed observation varies by arm:
    a_j(d) = min(g_j, t_j + d)  for d in {0, 15, 30, 60, 90} minutes   (PRIVILEGED: may reveal y_j before gate-out)
    a_j(nat) = g_j                                                          (NATURAL: causal, = MINI-005)
An observation j is usable at prediction time t_i iff a_j <= t_i - 1, j != i, same service day; information age for
weights is t_i - a_j. Factor M: monitor-only acceleration (observers natural). Factor O: observer + monitor acceleration.
Design fixed in PLAN.md before execution.

Usage:  python mini006.py              -> supervisor
        python mini006.py child W k     -> one world-seed
"""
import os, sys, time, json, hashlib, subprocess, platform
from pathlib import Path

BUDGET = 1200
CHILD_DEADLINE = 1170
CAP = 6_000_000_000
EXCLUDED = {(1, 1), (3, 10), (11, 3), (12, 31)}
ORDER = [('C', 1), ('B', 1), ('A', 1), ('C', 2), ('B', 2), ('A', 2), ('C', 3), ('B', 3), ('A', 3)]
TAU_RH, LAMBDA, THETA_FLAG, LATENCY_RHO = 120.0, 10.0, 0.25, 0.5
TAU_RH30 = 30.0
TAU_MON = 60.0
NEFF_MIN = 5.0
ARMS = [0, 15, 30, 60, 90, 'nat']          # 'nat' = natural completion feedback (causal)
PRIVILEGED = {0: True, 15: True, 30: True, 60: True, 90: True, 'nat': False}
HOUR_BINS = [(5, 7), (7, 9), (9, 12), (12, 16), (16, 24)]
SINCE_BINS = [('pre', None, None), ('0-30', 0, 30), ('30-60', 30, 60), ('60-120', 60, 120),
              ('120-240', 120, 240), ('240+', 240, 10**9)]
STATE = ('R', 'B', 'A', 'D', 'C1')
NAT_MODELS = {'SBA_H': STATE + ('H',), 'SBA_H_RH': STATE + ('H', 'RH'),
              'SBA_H_RH30': STATE + ('H', 'RH30'), 'SBA_H_EST': STATE + ('H', 'EST')}
MINI005_SUMS = 'trx001_mini005/run'      # for the natural-arm reproduction check (read-only)


def derived(label):
    return int.from_bytes(hashlib.sha256(label.encode()).digest()[:16], 'little')


def seed_of(w, k):
    return derived(f'TRX-001-MINI-005|world|{w}|{k}')   # deliberate reuse of MINI-005 development seeds


def save(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, sort_keys=True) + '\n', encoding='utf8')


def arm_name(d):
    return 'nat' if d == 'nat' else f'd{d:02d}'


def u_path(world, impair):
    """Return (u_of_minute, change_minutes) for one day. Local minutes from midnight. Fixed RNG consumption."""
    import math
    if world == 'A':
        return (lambda m: 0.0), []
    if world == 'B':
        u = float(impair.choice([0.5, 1.0, 1.5]))
        return (lambda m: u), []
    if world == 'C':
        u1 = float(impair.choice([0.5, 1.5]))
        tau = int(impair.integers(600, 961))                       # 10:00..16:00 local
        return (lambda m: u1 if m < tau else 2.0 - u1), [tau]
    if world == 'D':
        cur = float(impair.choice([0.5, 1.0, 1.5]))
        segs, changes = [(0, cur)], []
        for b in range(360, 1321, 30):                             # 06:00..22:00 every 30 min
            if impair.random() < 1 / 3:
                new = float(impair.choice([0.5, 1.0, 1.5]))
                if new != cur:
                    cur = new; segs.append((b, cur)); changes.append(b)
        def f(m, segs=segs):
            v = segs[0][1]
            for b, val in segs:
                if m >= b: v = val
                else: break
            return v
        return f, changes
    if world == 'E':
        phi = float(impair.uniform(0.0, 2 * math.pi))
        return (lambda m: 1.0 + 0.5 * math.sin(2 * math.pi * m / 720.0 + phi)), []
    raise ValueError(world)


def bootstrap(day, diff, label, reps=2000):
    """Exploratory stationary day-block bootstrap (mean block 7), vectorized over replicates."""
    import numpy as np
    days = np.unique(day)
    if len(days) < 2:
        return None, None
    pos = np.searchsorted(days, day)
    sums = np.bincount(pos, weights=diff, minlength=len(days))
    cnts = np.bincount(pos, minlength=len(days)).astype(float)
    n = len(days)
    rng = np.random.Generator(np.random.PCG64(derived('TRX-001-MINI-006|boot|' + label)))
    idx = np.empty((reps, n), dtype=np.int64)
    idx[:, 0] = rng.integers(0, n, size=reps)
    for j in range(1, n):
        restart = rng.random(reps) < 1 / 7
        idx[:, j] = np.where(restart, rng.integers(0, n, size=reps), (idx[:, j - 1] + 1) % n)
    stats = sums[idx].sum(1) / cnts[idx].sum(1)
    lo, hi = np.percentile(stats, [2.5, 97.5], method='linear')
    return float(lo), float(hi)


def label(lo, hi):
    if lo is None: return None
    if lo >= 0.5: return 'PRACTICAL BENEFIT'
    if lo > -0.5 and hi < 0.5: return 'PRACTICAL EQUIVALENCE'
    if hi <= -0.5: return 'PRACTICAL DETERIORATION'
    return 'INCONCLUSIVE'


def child(world, k):
    import numpy as np, scipy, resource
    from scipy import sparse as sp
    from scipy.optimize import linprog
    from scipy.optimize._highspy import _core
    from scipy.stats import spearmanr
    from zoneinfo import ZoneInfo
    from datetime import datetime, timedelta
    from collections import Counter
    from math import exp
    from statistics import median
    from bisect import bisect_left
    highs = '.'.join(str(getattr(_core, 'HIGHS_VERSION_' + x)) for x in ('MAJOR', 'MINOR', 'PATCH'))
    versions = dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__, highs=highs)
    assert (np.__version__, scipy.__version__, highs) == ('2.3.5', '1.17.0', '1.8.0')
    SEED = seed_of(world, k)
    hidden = world != 'A'
    start = time.monotonic()
    days = [datetime(2024, 1, 1) + timedelta(days=i) for i in range(366)]

    def minute(day, zone):
        return int(day.replace(tzinfo=ZoneInfo(zone)).timestamp() // 60)

    bos, phx, noise, impair = [np.random.Generator(np.random.PCG64(x))
                               for x in np.random.SeedSequence(SEED).spawn(4)]

    def background(rng):
        down = False
        for m in range(240, 1410, 5):
            if rng.random() < (.12 if down else .035):
                down = not down
            yield m, int(rng.integers(42, 95) if down else rng.integers(0, 12))

    # ---- generator: MINI World B mechanism with time-varying u(t) evaluated at the turn's prediction minute ----
    host, place, pairs, labels, gen = [], [], [], {}, {}
    prev = []
    n_changes = []
    for di, day in enumerate(days):
        base = minute(day, 'America/New_York')
        west = minute(day, 'America/Phoenix')
        ufun, changes = u_path(world, impair)
        n_changes.append(len(changes))
        for m, y in background(phx):
            place.append((west + m, west + m + y, None))
        events = [(base + m, base + m + y, None) for m, y in background(bos)]
        turns = []
        for j in range(220):
            m = 300 + (j * 1040) // 220 + int(bos.integers(0, 4))
            r = int(bos.integers(2, 46))
            carrier = 'C%02d' % int(bos.integers(0, 13))
            key = f'BOS|{day.date()}|{carrier}|{j:03}|BOS|XXX|{m//60:02}{m%60:02}'
            turns.append((base + m - r, key, base + m, carrier, m // 60))
        carry = [e for e in prev if e[1] >= base - 600]
        for t, key, s, carrier, hour in sorted(turns):
            b = sum(a < t <= g for a, g, _ in events)
            r = s - t
            y = 7 + min(85, 3 * b) + (46 - r) // 4 + int(noise.integers(-7, 8))
            mt = t - base
            u_now = ufun(mt)
            imp = 0
            if hidden:
                kk = sum(max(0, g - a - 15) * exp(-(t - g) / 180)
                         for a, g, _ in carry + events if t - 360 <= g <= t - 61)
                imp = min(20, int(u_now * kk / 100))
                y = min(120, y + imp)
            assert 0 <= y <= 120 and r + y >= 1
            events.append((s, s + y, key))
            if (day.month, day.day) not in EXCLUDED:
                past = [c for c in changes if c <= mt]
                since = (mt - past[-1]) if past else -1
                u_prev = ufun(past[-1] - 1) if past else float('nan')
                pairs.append((key, t, r, carrier, hour, day.isoweekday(), day.month,
                              day.isocalendar().week, di))
                labels[key] = (y, b)
                gen[key] = (u_now, s, since, u_prev)
        host.extend(events)
        prev = events

    def accessor(events):
        events.sort(key=lambda z: (z[0], z[2] or ''))
        times = [e[0] for e in events]
        def view(t, exclude):
            left, right = (bisect_left(times, t + i) for i in (-480, 60))
            return [(s, g if g < t else None) for s, g, kk in events[left:right] if kk != exclude]
        return view
    local, remote = accessor(host), accessor(place)

    def flow(t, view):
        recent = [g - s for s, g in view if g is not None and g >= t - 60]
        h = sum(max(0, g - s - 15) * exp((g - t) / 120) for s, g in view
                if g is not None and t - 360 <= g < t - 60)
        return (median(recent) if len(recent) >= 3 else 0, int(len(recent) < 3), h)

    def build(pair, view, other):
        key, t, r, carrier, hour, dow, month, week, di = pair
        ages = [t - s for s, g in view if g is None and 1 <= t - s <= 120]
        demand = sum(t <= s < t + 60 for s, g in view) + int(0 <= r <= 59)
        return (r, len(ages), sum(ages), demand, *flow(t, view), *flow(t, other),
                int(carrier[1:]), hour, dow, month, week, di)
    pairs.sort()
    assert len(pairs) == len(labels) == 79640
    rows = [build(p, local(p[1], p[0]), remote(p[1], False)) for p in pairs]
    names = 'R B A D C1 thin H C1_PHX thin_PHX H_PHX carrier hour weekday month week day'.split()
    x = {n: np.array(v, dtype='<f8' if n in ('C1', 'H', 'C1_PHX', 'H_PHX') else '<i8')
         for n, v in zip(names, zip(*rows))}
    y = np.array([labels[p[0]][0] for p in pairs], dtype='<i8')
    assert np.array_equal(x['B'], [labels[p[0]][1] for p in pairs])
    t_arr = np.array([p[1] for p in pairs], dtype='<i8')
    u_arr = np.array([gen[p[0]][0] for p in pairs], dtype='<f8')      # oracle / diagnostics only
    s_arr = np.array([gen[p[0]][1] for p in pairs], dtype='<i8')
    since = np.array([gen[p[0]][2] for p in pairs], dtype='<i8')       # diagnostics only
    u_prev = np.array([gen[p[0]][3] for p in pairs], dtype='<f8')      # diagnostics only
    g_arr = s_arr + y
    fold = x['week'] % 4
    tr = fold != 0
    build_s = time.monotonic() - start
    cells = np.array([f'C{c:02}|{h:02}' for c, h in zip(x['carrier'], x['hour'])])
    dfs = dict(R=5, B=4, A=4, D=4, C1=4, H=4, RH=4, RH30=4, EST=4, ORC=4)

    def design(feats, fit_rows):
        cols = []
        def add(key, v, scale=True):
            v = np.asarray(v, dtype=float)
            if key != 'intercept':
                a = v[fit_rows]
                if a.min() == a.max(): return
                if scale: v = (v - a.mean()) / a.std(ddof=0)
            cols.append(sp.csr_matrix(v[:, None]))
        add('intercept', np.ones(len(y)), False)
        for name in feats:
            v = x[name].astype(float)
            use = fit_rows & (x['thin'] == 0) if name == 'C1' else fit_rows
            if not use.any(): continue
            df = dfs[name]
            kn = np.unique(np.quantile(v[use], .05 + .90 * np.arange(df + 1) / df, method='linear'))
            add(name, v)
            if len(kn) >= 3:
                a, b2 = kn[-2:]
                for j, kv in enumerate(kn[:-2]):
                    add(name + ':' + str(j), (np.maximum(v - kv, 0)**3 - np.maximum(v - a, 0)**3 * (b2 - kv) / (b2 - a)
                                            + np.maximum(v - b2, 0)**3 * (a - kv) / (b2 - a)) / (b2 - kn[0])**2)
            if name == 'C1': add('thin', x['thin'], False)
            if name == 'RH': add('RH_none', x['RH_none'], False)
            if name == 'RH30': add('RH30_none', x['RH30_none'], False)
        for key, v in [('cell', cells), ('weekday', x['weekday']), ('month', x['month'])]:
            freq = Counter(v[fit_rows])
            if key == 'cell': assert min(freq.values()) >= 20 and set(v) == set(freq)
            else: assert len(freq) == (7 if key == 'weekday' else 12)
            ref = min(freq, key=lambda q: (-freq[q], q))
            for q in sorted(freq):
                if q != ref: add(key + str(q), v == q, False)
        return sp.hstack(cols, format='csr')

    def fit_predict(feats, fit_rows, pred_rows):
        D = design(feats, fit_rows)
        X, T = D[fit_rows], D[pred_rows]
        p = X.shape[1]
        tic = time.monotonic()
        res = linprog(-y[fit_rows].astype(float), A_eq=X.T.tocsr(), b_eq=np.zeros(p), bounds=(-1, 1), method='highs-ipm')
        fs = time.monotonic() - tic
        assert res.status == 0, res.message
        beta = -res.eqlin.marginals
        obj = float(np.abs(y[fit_rows] - X @ beta).sum())
        return T @ beta, dict(fit_s=fs, nit=int(res.nit), p=int(p), rel_obj_gap=abs(obj + res.fun) / obj)

    # ---- stage 1 (identical to MINI-003): cross-fitted present-state residuals ----
    stage1 = {}
    yhat = np.full(len(y), np.nan)
    for f in (1, 2, 3):
        pr, info = fit_predict(STATE, tr & (fold != f), fold == f)
        yhat[fold == f] = pr; stage1[f'inner_fold{f}'] = info
    pr, info = fit_predict(STATE, tr, fold == 0)
    yhat[fold == 0] = pr; stage1['outer_fold0'] = info
    resid = y - yhat
    assert np.isfinite(resid).all()

    # ---- arm-specific availability; natural arm reproduces MINI-005 exactly (a = g) ----
    hx = x['H'] / 100.0
    days_all = x['day']

    def avail(d):
        return g_arr.copy() if d == 'nat' else np.minimum(g_arr, t_arr + d)

    def observer_features(a, tau):
        RHv = np.zeros(len(y)); RHn = np.ones(len(y), dtype='<i8'); th = np.zeros(len(y))
        for dd_ in np.unique(days_all):
            idx = np.nonzero(days_all == dd_)[0]
            tt, aa, rr, xx = t_arr[idx], a[idx], resid[idx], hx[idx]
            done = aa[None, :] <= (tt[:, None] - 1)
            np.fill_diagonal(done, False)
            w = np.where(done, np.exp(-(tt[:, None] - aa[None, :]) / tau), 0.0)
            sw = w.sum(1); has = sw > 0
            RHv[idx[has]] = (w @ rr)[has] / sw[has]
            RHn[idx] = (~has).astype('<i8')
            dm = done.astype(float)
            th[idx] = (dm @ (rr * xx)) / (dm @ (xx * xx) + LAMBDA)
        return RHv, RHn, th

    A = {d: avail(d) for d in ARMS}
    feats = {}
    for d in ARMS:
        RHv, RHn, th = observer_features(A[d], TAU_RH)
        feats[d] = dict(RH=RHv, RH_none=RHn, theta=th, EST=th * hx)
    RH30v, RH30n, _ = observer_features(A['nat'], TAU_RH30)     # comparator stays natural (causal)
    x['RH30'], x['RH30_none'] = RH30v, RH30n
    feat_s = time.monotonic() - start - build_s

    te = fold == 0
    ye = y[te].astype(float)
    errs, preds, models = {}, {}, {}

    def put(d):
        x['RH'], x['RH_none'], x['EST'] = feats[d]['RH'], feats[d]['RH_none'], feats[d]['EST']

    put('nat')
    for name, fl in NAT_MODELS.items():
        pr, info = fit_predict(fl, tr, te)
        key = name if name in ('SBA_H', 'SBA_H_RH30') else f'{name}@nat'
        errs[key] = np.abs(ye - pr); preds[key] = pr
        info['mae'] = float(errs[key].mean()); info['pred_sha256'] = hashlib.sha256(pr.astype('<f8').tobytes()).hexdigest()
        models[key] = info
    for d in ARMS:
        if d == 'nat': continue
        put(d)
        for name in ('SBA_H_RH', 'SBA_H_EST'):
            pr, info = fit_predict(NAT_MODELS[name], tr, te)
            key = f'{name}@{arm_name(d)}'
            errs[key] = np.abs(ye - pr); preds[key] = pr
            info['mae'] = float(errs[key].mean()); info['pred_sha256'] = hashlib.sha256(pr.astype('<f8').tobytes()).hexdigest()
            models[key] = info
    put('nat')
    fit_s = time.monotonic() - start - build_s - feat_s

    # ---- monitor (MINI-005 rule) with arm availability ----
    tt_te, dd = t_arr[te], x['day'][te]

    def monitor(adapt_key, a_te):
        dif = errs[adapt_key] - errs['SBA_H']
        fb = np.ones(len(dif), dtype=bool)
        for d_ in np.unique(dd):
            idx = np.nonzero(dd == d_)[0]
            tt, aa, df = tt_te[idx], a_te[idx], dif[idx]
            done = aa[None, :] <= (tt[:, None] - 1)
            np.fill_diagonal(done, False)
            w = np.where(done, np.exp(-(tt[:, None] - aa[None, :]) / TAU_MON), 0.0)
            sw, sw2 = w.sum(1), (w * w).sum(1)
            ne = np.where(sw2 > 0, sw * sw / np.where(sw2 > 0, sw2, 1), 0.0)
            db = np.where(sw > 0, (w @ df) / np.where(sw > 0, sw, 1), np.nan)
            fb[idx] = ~(ne >= NEFF_MIN) | (db > 0)
        return np.where(fb, errs['SBA_H'], errs[adapt_key]), np.where(fb, preds['SBA_H'], preds[adapt_key]), fb

    fbs = {}
    for d in ARMS:
        a_te = A[d][te]
        for obs in ('EST', 'RH'):
            for fac in ('M', 'O'):
                if d == 'nat' and fac == 'O': continue           # identical to M at nat
                src = f'SBA_H_{obs}@nat' if fac == 'M' else f'SBA_H_{obs}@{arm_name(d)}'
                key = f'MON_{obs}_{fac}@{arm_name(d)}'
                e, p, fb = monitor(src, a_te)
                errs[key] = e; preds[key] = p; fbs[key] = fb
                models[key] = dict(mae=float(e.mean()), fallback_rate=float(fb.mean()),
                                   pred_sha256=hashlib.sha256(p.astype('<f8').tobytes()).hexdigest())
    for obs in ('EST', 'RH'):                                   # alias O@nat -> M@nat for uniform tables
        errs[f'MON_{obs}_O@nat'] = errs[f'MON_{obs}_M@nat']; fbs[f'MON_{obs}_O@nat'] = fbs[f'MON_{obs}_M@nat']
    mon_s = time.monotonic() - start - build_s - feat_s - fit_s

    # ---- natural-arm reproduction check against MINI-005 (read-only) ----
    repro = {}
    ref = Path(os.environ.get('MINI005_RUN', '')) / f'seed_{world}{k}.json'
    if ref.is_file():
        r5 = json.loads(ref.read_text())['models']
        for mine, theirs in (('SBA_H', 'SBA_H'), ('SBA_H_RH30', 'SBA_H_RH30'), ('SBA_H_RH@nat', 'SBA_H_RH'),
                             ('SBA_H_EST@nat', 'SBA_H_EST'), ('MON_EST_M@nat', 'MON_EST'), ('MON_RH_M@nat', 'MON_RH')):
            repro[mine] = models[mine]['pred_sha256'] == r5[theirs]['pred_sha256']
    else:
        repro['status'] = 'MINI-005 reference not found'

    # ---- scoring ----
    comps = []
    def comp(cname, a, b, boot=True):
        diff = errs[a] - errs[b]
        lo, hi = bootstrap(dd, diff, f'{world}|{k}|{cname}') if boot else (None, None)
        comps.append(dict(comparison=cname, first=a, second=b, delta=float(diff.mean()), ci_low=lo, ci_high=hi,
                          label=label(lo, hi), statistically_positive=(lo is not None and lo > 0),
                          statistically_negative=(hi is not None and hi < 0)))
    for d in ARMS:
        n = arm_name(d)
        comp(f'RH@{n}_vs_H', 'SBA_H', f'SBA_H_RH@{n}')
        comp(f'EST@{n}_vs_H', 'SBA_H', f'SBA_H_EST@{n}')
        for obs in ('EST', 'RH'):
            for fac in ('M', 'O'):
                if d == 'nat' and fac == 'O': continue
                comp(f'MON_{obs}_{fac}@{n}_vs_H', 'SBA_H', f'MON_{obs}_{fac}@{n}')
                comp(f'MON_{obs}_{fac}@{n}_vs_RH30', 'SBA_H_RH30', f'MON_{obs}_{fac}@{n}')
        comp(f'EST@{n}_vs_RH30', 'SBA_H_RH30', f'SBA_H_EST@{n}')
        comp(f'RH@{n}_vs_RH30', 'SBA_H_RH30', f'SBA_H_RH@{n}')
    comp('RH30_vs_H', 'SBA_H', 'SBA_H_RH30')

    hr, sc, uu = x['hour'][te], since[te], u_arr[te]
    diag = dict(fallback_rate={key: float(fb.mean()) for key, fb in fbs.items()},
                fallback_rate_by_hour={key: {f'{lo:02}-{hi:02}': float(fb[(hr >= lo) & (hr < hi)].mean()) for lo, hi in HOUR_BINS}
                                       for key, fb in fbs.items()})
    models_scored = ['SBA_H_RH30'] + [f'SBA_H_{o}@{arm_name(d)}' for d in ARMS for o in ('RH', 'EST')] + list(fbs.keys())

    def rho(a, b):
        from scipy.stats import spearmanr
        if len(a) < 10 or np.all(a == a[0]) or np.all(b == b[0]): return None
        return float(spearmanr(a, b).statistic)

    if world == 'C':
        sb = {}
        for name, lo, hi in SINCE_BINS:
            m = (sc < 0) if lo is None else ((sc >= lo) & (sc < hi))
            sb[name] = dict(n=int(m.sum()),
                            delta_vs_H={mm: float((errs['SBA_H'][m] - errs[mm][m]).mean()) for mm in models_scored},
                            fallback_rate={key: float(fb[m].mean()) for key, fb in fbs.items()},
                            rho_theta_ucur={arm_name(d): rho(feats[d]['theta'][te][m], uu[m]) for d in ARMS},
                            rho_RH_ucur={arm_name(d): rho(feats[d]['RH'][te][m], uu[m]) for d in ARMS})
        diag['since_change'] = sb
        post = [n_ for n_, lo, hi in SINCE_BINS if lo is not None]
        # inversion end (pre-declared): first post-change bin with rho(feature, u_current) > 0
        diag['inversion_end_bin'] = {f'{f}@{arm_name(d)}': next((b for b in post if (sb[b][f'rho_{f}_ucur'][arm_name(d)] or -9) > 0), 'not within day')
                                     for f in ('theta', 'RH') for d in ARMS}
        diag['recovery_first_post_bin_delta_ge_0'] = {mm: next((b for b in post if sb[b]['delta_vs_H'][mm] >= 0), 'not within day')
                                                      for mm in models_scored}
        ch_abs = np.where(sc >= 0, tt_te - sc, -1)
        ev_keys = sorted(set(zip(dd[sc >= 0].tolist(), ch_abs[sc >= 0].tolist())))
        cum = {mm: [] for mm in models_scored}
        lat = {key: [] for key in fbs}; back = {key: [] for key in fbs}
        for dday, cabs in ev_keys:
            m = (dd == dday) & (ch_abs == cabs)
            order = np.nonzero(m)[0]
            order = order[np.lexsort((order, tt_te[order]))]      # time order; ties by row (pair_id) order
            win = order[sc[order] < 240]
            for mm in models_scored:
                cum[mm].append(float((errs[mm][win] - errs['SBA_H'][win]).sum()))
            for key, fb in fbs.items():
                f = fb[order]; on = np.nonzero(f)[0]
                if len(on):
                    lat[key].append(float(sc[order][on[0]]))
                    off = np.nonzero(~f[on[0]:])[0]
                    back[key].append(float(sc[order][on[0] + off[0]]) if len(off) else None)
                else:
                    lat[key].append(None); back[key].append(None)
        def med_cens(v):   # median with undetected (None) treated as +inf; None if > half undetected
            arr = sorted([np.inf if z is None else z for z in v])
            m_ = float(np.median(arr)) if arr else None
            return None if (m_ is None or not np.isfinite(m_)) else m_
        diag['events'] = dict(
            n_events=len(ev_keys),
            cumulative_excess_error_first_240min_per_event={mm: dict(mean=float(np.mean(v)), median=float(np.median(v))) for mm, v in cum.items()},
            detection_latency_min={key: dict(median_detected=(float(np.median([z for z in v if z is not None])) if any(z is not None for z in v) else None),
                                             median_censored=med_cens(v), undetected=sum(z is None for z in v),
                                             share_within_240=float(np.mean([z is not None and z < 240 for z in v])))
                                   for key, v in lat.items()},
            switch_back_min={key: dict(median=(float(np.median([z for z in v if z is not None])) if any(z is not None for z in v) else None),
                                       never=sum(z is None for z in v)) for key, v in back.items()})
    out = dict(world=world, k=k, seed=str(SEED), versions=versions, build_s=build_s, feature_s=feat_s, fit_s_total=fit_s,
               monitor_s=mon_s, n_train=int(tr.sum()), n_test=int(te.sum()), stage1=stage1, models=models,
               comparisons=comps, diagnostics=diag, natural_arm_reproduces_mini005=repro,
               privileged_arms=[arm_name(d) for d in ARMS if PRIVILEGED[d]])
    out['score_s'] = time.monotonic() - start - build_s - feat_s - fit_s - mon_s
    out['peak_rss_bytes'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    out['child_s'] = time.monotonic() - start
    save(f'seed_{world}{k}.json', out)


def run():
    import psutil, resource
    t0 = time.monotonic()
    here = Path(os.path.abspath(__file__)).parent
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', PYTHONHASHSEED='0',
               MINI005_RUN=os.environ.get('MINI005_RUN', str(here.parent / MINI005_SUMS)))
    Path('run').mkdir()
    os.chdir('run')
    ledger, done, hold = [], [], None
    for w, k in ORDER:
        if time.monotonic() - t0 >= CHILD_DEADLINE:
            hold = 'aggregate budget (not started: %s%d)' % (w, k); break
        tic = time.monotonic()
        cap = min(CAP, psutil.virtual_memory().available - 1_500_000_000)
        proc = subprocess.Popen([sys.executable, os.path.abspath(__file__), 'child', w, str(k)], env=env,
                                preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (cap, cap)))
        ps, peak, why = psutil.Process(proc.pid), 0, None
        while proc.poll() is None:
            try: peak = max(peak, ps.memory_info().rss)
            except psutil.NoSuchProcess: break
            if time.monotonic() - t0 >= CHILD_DEADLINE: why = 'aggregate budget'
            if why: proc.kill(); break
            time.sleep(.1)
        rc = proc.wait()
        rec = dict(world=w, k=k, exit=rc, wall=time.monotonic() - tic, elapsed=time.monotonic() - t0,
                   sampled_peak=peak, guard=why)
        ledger.append(rec); save('ledger.json', ledger); print(rec, flush=True)
        if rc or why:
            hold = why or f'child exit {rc}'
            break
        done.append((w, k))
    table = {}
    for w, k in done:
        j = json.loads(Path(f'seed_{w}{k}.json').read_text())
        for c in j['comparisons']:
            table.setdefault(w, {}).setdefault(c['comparison'], []).append(c['delta'])
    agg = {w: {c: dict(n=len(v), mean=sum(v) / len(v), min=min(v), max=max(v)) for c, v in cs.items()} for w, cs in table.items()}
    save('summary.json', dict(status='HOLD: ' + hold if hold else 'COMPLETE', budget_s=BUDGET,
                              aggregate_s=time.monotonic() - t0, completed=[f'{w}{k}' for w, k in done], by_world=agg))
    print('done', time.monotonic() - t0)


if __name__ == '__main__':
    if len(sys.argv) == 1: run()
    elif sys.argv[1] == 'child': child(sys.argv[2], int(sys.argv[3]))
