"""TRX-001-MINI-007: observer memory x feedback-latency factorial (exploratory; NOT verification).

Worlds A, B, C on the MINI-005/006 seeds (same three exploratory seeds per world, for paired comparison).
Generator, u paths, stage-1 cross-fitting, bases and EFF-C fit are spliced verbatim from trx001_mini006/mini006.py.
Only the RH observer is varied: RH_{tau,d} = sum_j w_j r_j / sum_j w_j over same-day turns with a_j(d) <= t_i - 1,
w_j = exp(-(t_i - a_j(d)) / tau), with a_j(d) = min(g_j, t_j + d) (PRIVILEGED for d in {0, 30, 60}) or g_j (natural).
Memory tau in {15, 30, 60, 120, 240} min x latency d in {0, 30, 60, nat}: 20 SBA_H_RH fits per world-seed.
No monitor. No parameter optimization, winner selection or law fitting. Design fixed in PLAN.md before execution.

Usage:  python mini007.py              -> supervisor (at most 2 children concurrently; each fit single-threaded)
        python mini007.py child W k     -> one world-seed
"""
import os, sys, time, json, hashlib, subprocess, platform
from pathlib import Path

BUDGET = 1200
CHILD_DEADLINE = 1170
MAX_CONCURRENT = 2
CAP = 3_200_000_000
EXCLUDED = {(1, 1), (3, 10), (11, 3), (12, 31)}
ORDER = [('C', 1), ('B', 1), ('A', 1), ('C', 2), ('B', 2), ('A', 2), ('C', 3), ('B', 3), ('A', 3)]
TAU_RH, LAMBDA, THETA_FLAG, LATENCY_RHO = 120.0, 10.0, 0.25, 0.5    # LAMBDA/THETA unused here (spliced names)
TAUS = [15, 30, 60, 120, 240]
ARMS = [0, 30, 60, 'nat']
PRIVILEGED = {0: True, 30: True, 60: True, 'nat': False}
HOUR_BINS = [(5, 7), (7, 9), (9, 12), (12, 16), (16, 24)]
SINCE_BINS = [('pre', None, None), ('0-30', 0, 30), ('30-60', 30, 60), ('60-120', 60, 120),
              ('120-240', 120, 240), ('240+', 240, 10**9)]
POST = ['0-30', '30-60', '60-120', '120-240', '240+']
STATE = ('R', 'B', 'A', 'D', 'C1')


def derived(label):
    return int.from_bytes(hashlib.sha256(label.encode()).digest()[:16], 'little')


def seed_of(w, k):
    return derived(f'TRX-001-MINI-005|world|{w}|{k}')   # same exploratory seeds as MINI-005/006


def save(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, sort_keys=True) + '\n', encoding='utf8')


def arm_name(d):
    return 'nat' if d == 'nat' else f'd{d:02d}'


def cell(tau, d):
    return f'RH{tau}@{arm_name(d)}'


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
    rng = np.random.Generator(np.random.PCG64(derived('TRX-001-MINI-007|boot|' + label)))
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

    # ---- RH grid: memory tau x feedback availability d ----
    days_all = x['day']

    def avail(d):
        return g_arr.copy() if d == 'nat' else np.minimum(g_arr, t_arr + d)

    def rh_feat(a, tau):
        RHv = np.zeros(len(y)); RHn = np.ones(len(y), dtype='<i8')
        for dd_ in np.unique(days_all):
            idx = np.nonzero(days_all == dd_)[0]
            tt, aa, rr = t_arr[idx], a[idx], resid[idx]
            done = aa[None, :] <= (tt[:, None] - 1)
            np.fill_diagonal(done, False)
            w = np.where(done, np.exp(-(tt[:, None] - aa[None, :]) / tau), 0.0)
            sw = w.sum(1); has = sw > 0
            RHv[idx[has]] = (w @ rr)[has] / sw[has]
            RHn[idx] = (~has).astype('<i8')
        return RHv, RHn

    A = {d: avail(d) for d in ARMS}
    feat_s = time.monotonic() - start - build_s
    te = fold == 0
    ye = y[te].astype(float)
    errs, models, rh_te = {}, {}, {}
    pr, info = fit_predict(STATE + ('H',), tr, te)
    errs['SBA_H'] = np.abs(ye - pr)
    info['mae'] = float(errs['SBA_H'].mean()); info['pred_sha256'] = hashlib.sha256(pr.astype('<f8').tobytes()).hexdigest()
    models['SBA_H'] = info
    for tau in TAUS:
        for d in ARMS:
            RHv, RHn = rh_feat(A[d], float(tau))
            x['RH'], x['RH_none'] = RHv, RHn
            pr, info = fit_predict(STATE + ('H', 'RH'), tr, te)
            key = cell(tau, d)
            errs[key] = np.abs(ye - pr); rh_te[key] = RHv[te]
            info['mae'] = float(errs[key].mean()); info['pred_sha256'] = hashlib.sha256(pr.astype('<f8').tobytes()).hexdigest()
            models[key] = info
    fit_s = time.monotonic() - start - build_s - feat_s

    # ---- reuse check against MINI-006 cached hashes (read-only) ----
    repro = {}
    ref = Path(os.environ.get('MINI006_RUN', '')) / f'seed_{world}{k}.json'
    if ref.is_file():
        r6 = json.loads(ref.read_text())['models']
        pairs_ = [('SBA_H', 'SBA_H'), (cell(30, 'nat'), 'SBA_H_RH30')] + [(cell(120, d), f'SBA_H_RH@{arm_name(d)}') for d in ARMS]
        for mine, theirs in pairs_:
            repro[mine] = models[mine]['pred_sha256'] == r6[theirs]['pred_sha256']
    else:
        repro['status'] = 'MINI-006 reference not found'

    # ---- scoring ----
    dd, sc, uu, tt_te, hr = x['day'][te], since[te], u_arr[te], t_arr[te], x['hour'][te]
    keys = [cell(tau, d) for tau in TAUS for d in ARMS]
    comps = []
    def comp(name, diff, boot=True):
        lo, hi = bootstrap(dd, diff, f'{world}|{k}|{name}') if boot else (None, None)
        comps.append(dict(comparison=name, delta=float(diff.mean()), ci_low=lo, ci_high=hi, label=label(lo, hi),
                          statistically_positive=(lo is not None and lo > 0), statistically_negative=(hi is not None and hi < 0)))
    for key in keys:                                    # (a) each cell vs SBA_H
        comp(f'{key}_vs_H', errs['SBA_H'] - errs[key])
    for tau in TAUS:                                    # (b) each cell vs the MINI-006 reference memory (tau 120) at the same latency
        if tau == 120: continue
        for d in ARMS:
            comp(f'{cell(tau, d)}_vs_{cell(120, d)}', errs[cell(120, d)] - errs[cell(tau, d)])
    for d in ARMS:                                      # (c) memory x latency interaction contrasts (extreme memories vs natural)
        if d == 'nat': continue
        diff = (errs[cell(240, d)] - errs[cell(15, d)]) - (errs[cell(240, 'nat')] - errs[cell(15, 'nat')])
        comp(f'INTERACTION[(15-240)@{arm_name(d)} - (15-240)@nat]', diff)
    for tau in TAUS:                                    # (d) latency effect at fixed memory: d00 vs nat
        comp(f'LATENCY_EFFECT[{tau}: d00 vs nat]', errs[cell(tau, 'nat')] - errs[cell(tau, 0)])

    def rho(a, b):
        from scipy.stats import spearmanr
        if len(a) < 10 or np.all(a == a[0]) or np.all(b == b[0]): return None
        return float(spearmanr(a, b).statistic)

    diag = {}
    if world == 'C':
        sb = {}
        for name, lo, hi in SINCE_BINS:
            m = (sc < 0) if lo is None else ((sc >= lo) & (sc < hi))
            sb[name] = dict(n=int(m.sum()), delta_vs_H={key: float((errs['SBA_H'][m] - errs[key][m]).mean()) for key in keys},
                            rho_RH_ucur={key: rho(rh_te[key][m], uu[m]) for key in keys})
        diag['since_change'] = sb
        diag['pre_change_benefit'] = {key: sb['pre']['delta_vs_H'][key] for key in keys}
        diag['pre_change_alignment_rho'] = {key: sb['pre']['rho_RH_ucur'][key] for key in keys}
        diag['inversion_magnitude_min_post_rho'] = {key: min([sb[b]['rho_RH_ucur'][key] for b in POST if sb[b]['rho_RH_ucur'][key] is not None], default=None) for key in keys}
        diag['inversion_end_bin'] = {key: next((b for b in POST if (sb[b]['rho_RH_ucur'][key] or -9) > 0), 'not within day') for key in keys}
        diag['recovery_first_post_bin_delta_ge_0'] = {key: next((b for b in POST if sb[b]['delta_vs_H'][key] >= 0), 'not within day') for key in keys}
        ch_abs = np.where(sc >= 0, tt_te - sc, -1)
        ev_keys = sorted(set(zip(dd[sc >= 0].tolist(), ch_abs[sc >= 0].tolist())))
        cum = {key: [] for key in keys}
        for dday, cabs in ev_keys:
            m = (dd == dday) & (ch_abs == cabs)
            order = np.nonzero(m)[0]
            order = order[np.lexsort((order, tt_te[order]))]
            win = order[sc[order] < 240]
            for key in keys:
                cum[key].append(float((errs[key][win] - errs['SBA_H'][win]).sum()))
        diag['events'] = dict(n_events=len(ev_keys),
                              cumulative_excess_first_240={key: dict(mean=float(np.mean(v)), median=float(np.median(v))) for key, v in cum.items()})
        ci = {}
        for d in ARMS:
            if d == 'nat': continue
            v = (np.array(cum[cell(15, d)]) - np.array(cum[cell(240, d)])) - (np.array(cum[cell(15, 'nat')]) - np.array(cum[cell(240, 'nat')]))
            ci[f'INTERACTION_cum240[(15-240)@{arm_name(d)} - (15-240)@nat]'] = dict(mean=float(v.mean()), median=float(np.median(v)))
        diag['events']['interaction_contrasts'] = ci
        # descriptive association across the 20 cells (not isolated causally)
        from scipy.stats import spearmanr
        pre = [diag['pre_change_alignment_rho'][key] for key in keys]
        inv = [diag['inversion_magnitude_min_post_rho'][key] for key in keys]
        cume = [diag['events']['cumulative_excess_first_240'][key]['mean'] for key in keys]
        order_bins = {b: i for i, b in enumerate(POST + ['not within day'])}
        recb = [order_bins[diag['recovery_first_post_bin_delta_ge_0'][key]] for key in keys]
        invb = [order_bins[diag['inversion_end_bin'][key]] for key in keys]
        diag['association_pre_alignment_across_cells'] = dict(
            spearman_pre_vs_inversion_magnitude=float(spearmanr(pre, inv).statistic),
            spearman_pre_vs_cum240=float(spearmanr(pre, cume).statistic),
            spearman_pre_vs_recovery_bin=float(spearmanr(pre, recb).statistic),
            spearman_pre_vs_inversion_end_bin=float(spearmanr(pre, invb).statistic),
            note='descriptive across 20 design cells; memory and latency jointly set both quantities')
    out = dict(world=world, k=k, seed=str(SEED), versions=versions, build_s=build_s, feature_s=feat_s, fit_s_total=fit_s,
               n_train=int(tr.sum()), n_test=int(te.sum()), stage1=stage1, models=models, comparisons=comps,
               diagnostics=diag, reuse_check_vs_mini006=repro,
               privileged_arms=[arm_name(d) for d in ARMS if PRIVILEGED[d]])
    out['score_s'] = time.monotonic() - start - build_s - feat_s - fit_s
    out['peak_rss_bytes'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    out['child_s'] = time.monotonic() - start
    save(f'seed_{world}{k}.json', out)


def run():
    import psutil, resource
    t0 = time.monotonic()
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', PYTHONHASHSEED='0')
    Path('run').mkdir()
    os.chdir('run')
    queue, running, ledger, done, hold = list(ORDER), {}, [], [], None
    while queue or running:
        now = time.monotonic() - t0
        while queue and len(running) < MAX_CONCURRENT and now < CHILD_DEADLINE:
            w, k = queue.pop(0)
            cap = min(CAP, psutil.virtual_memory().available - 500_000_000)
            p = subprocess.Popen([sys.executable, os.path.abspath(__file__), 'child', w, str(k)], env=env,
                                 preexec_fn=lambda c=cap: resource.setrlimit(resource.RLIMIT_AS, (c, c)))
            running[(w, k)] = (p, time.monotonic(), psutil.Process(p.pid), 0)
        if queue and now >= CHILD_DEADLINE and not hold:
            hold = 'aggregate budget (not started: %s)' % ', '.join(f'{w}{k}' for w, k in queue); queue = []
        for key in list(running):
            p, tic, ps, peak = running[key]
            try: peak = max(peak, ps.memory_info().rss)
            except psutil.NoSuchProcess: pass
            running[key] = (p, tic, ps, peak)
            why = 'aggregate budget' if time.monotonic() - t0 >= CHILD_DEADLINE and p.poll() is None else None
            if why: p.kill()
            if p.poll() is not None or why:
                rc = p.wait()
                rec = dict(world=key[0], k=key[1], exit=rc, wall=time.monotonic() - tic, elapsed=time.monotonic() - t0,
                           sampled_peak=peak, guard=why)
                ledger.append(rec); save('ledger.json', ledger); print(rec, flush=True)
                del running[key]
                if rc == 0 and not why: done.append(key)
                elif not hold: hold = why or f'child {key[0]}{key[1]} exit {rc}'
        time.sleep(.2)
    save('summary.json', dict(status='HOLD: ' + hold if hold else 'COMPLETE', budget_s=BUDGET,
                              aggregate_s=time.monotonic() - t0, completed=[f'{w}{k}' for w, k in sorted(done)]))
    print('done', time.monotonic() - t0)


if __name__ == '__main__':
    if len(sys.argv) == 1: run()
    elif sys.argv[1] == 'child': child(sys.argv[2], int(sys.argv[3]))
