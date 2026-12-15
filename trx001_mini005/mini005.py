"""TRX-001-MINI-005: observer reliability monitoring with baseline fallback (exploratory; NOT verification).

Worlds A-E, generator, u paths, RH, EST, oracle, stage-1 cross-fitting and EFF-C fit are copied verbatim from
trx001_mini/../trx001_mini004/mini004.py (only the seed label differs; RH30 added beside RH).
New: shorter-memory comparator RH30 (tau 30) and ONE pre-declared causal reliability monitor that switches
between an adaptive model and the SBA_H baseline using paired errors of same-day test turns already completed
(gate-out <= t-1), from the cached out-of-sample stage-2 predictions. No access to u, change times or future.
Design fixed in PLAN.md before execution.

Usage:  python mini005.py              -> supervisor
        python mini005.py child W k     -> one world-seed
"""
import os, sys, time, json, hashlib, subprocess, platform
from pathlib import Path

BUDGET = 1200
CHILD_DEADLINE = 1170
CAP = 6_000_000_000
EXCLUDED = {(1, 1), (3, 10), (11, 3), (12, 31)}
WORLDS = ('A', 'B', 'C', 'D', 'E')
ORDER = [(w, k) for k in (1, 2, 3) for w in WORLDS]
TAU_RH, LAMBDA, THETA_FLAG, LATENCY_RHO = 120.0, 10.0, 0.25, 0.5
TAU_RH30 = 30.0          # shorter-memory comparator (fixed)
TAU_MON = 60.0           # monitor: exponential weight on completed paired loss differences (fixed)
NEFF_MIN = 5.0           # monitor: minimum effective sample size; below it -> baseline (fixed)
HOUR_BINS = [(5, 7), (7, 9), (9, 12), (12, 16), (16, 24)]
SINCE_BINS = [('pre', None, None), ('0-30', 0, 30), ('30-60', 30, 60), ('60-120', 60, 120),
              ('120-240', 120, 240), ('240+', 240, 10**9)]
STATE = ('R', 'B', 'A', 'D', 'C1')
MODELS = {'SBA': STATE, 'SBA_H': STATE + ('H',), 'SBA_H_RH': STATE + ('H', 'RH'),
          'SBA_H_RH30': STATE + ('H', 'RH30'), 'SBA_H_EST': STATE + ('H', 'EST'), 'SBA_H_ORC': STATE + ('H', 'ORC')}
# Error streams scored on fold 0. MON_EST / MON_RH are derived (no fit).
VS_H = ['SBA_H_RH', 'SBA_H_EST', 'SBA_H_RH30', 'MON_EST', 'MON_RH', 'SBA_H_ORC']
COMPARISONS = [(f'{m}_vs_H', 'SBA_H', m) for m in VS_H] + [
    ('MON_EST_vs_EST', 'SBA_H_EST', 'MON_EST'), ('MON_RH_vs_RH', 'SBA_H_RH', 'MON_RH'),
    ('MON_EST_vs_RH30', 'SBA_H_RH30', 'MON_EST'), ('MON_RH_vs_RH30', 'SBA_H_RH30', 'MON_RH')]


def derived(label):
    return int.from_bytes(hashlib.sha256(label.encode()).digest()[:16], 'little')


def seed_of(w, k):
    return derived(f'TRX-001-MINI-005|world|{w}|{k}')


def save(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, sort_keys=True) + '\n', encoding='utf8')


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
    rng = np.random.Generator(np.random.PCG64(derived('TRX-001-MINI-005|boot|' + label)))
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

    # ---- observer features (identical to MINI-003) ----
    RH = np.zeros(len(y)); RH_none = np.ones(len(y), dtype='<i8')
    RH30 = np.zeros(len(y)); RH30_none = np.ones(len(y), dtype='<i8')
    theta = np.zeros(len(y)); ncomp = np.zeros(len(y), dtype='<i8')
    hx = x['H'] / 100.0
    for d in np.unique(x['day']):
        idx = np.nonzero(x['day'] == d)[0]
        tt, gg, rr, xx = t_arr[idx], g_arr[idx], resid[idx], hx[idx]
        done = gg[None, :] <= (tt[:, None] - 1)
        np.fill_diagonal(done, False)
        w = np.where(done, np.exp(-(tt[:, None] - gg[None, :]) / TAU_RH), 0.0)
        sw = w.sum(1)
        has = sw > 0
        RH[idx[has]] = (w @ rr)[has] / sw[has]
        w30 = np.where(done, np.exp(-(tt[:, None] - gg[None, :]) / TAU_RH30), 0.0)
        sw30 = w30.sum(1)
        has30 = sw30 > 0
        RH30[idx[has30]] = (w30 @ rr)[has30] / sw30[has30]
        RH30_none[idx] = (~has30).astype('<i8')
        RH_none[idx] = (~has).astype('<i8')
        dm = done.astype(float)
        theta[idx] = (dm @ (rr * xx)) / (dm @ (xx * xx) + LAMBDA)
        ncomp[idx] = done.sum(1)
    x['RH'], x['RH_none'] = RH, RH_none
    x['RH30'], x['RH30_none'] = RH30, RH30_none
    x['EST'] = theta * hx
    x['ORC'] = u_arr * hx                       # true CURRENT sensitivity x observable H (oracle only)
    feat_s = time.monotonic() - start - build_s

    te = fold == 0
    ye = y[te].astype(float)
    models, errs, preds = {}, {}, {}
    for name, feats in MODELS.items():
        pr, info = fit_predict(feats, tr, te)
        e = np.abs(ye - pr)
        errs[name] = e; preds[name] = pr
        info['mae'] = float(e.mean()); info['pred_sha256'] = hashlib.sha256(pr.astype('<f8').tobytes()).hexdigest()
        models[name] = info
    fit_s = time.monotonic() - start - build_s - feat_s

    # ---- causal reliability monitor (cached predictions; same-day completed test turns only) ----
    tt_te, gg_te, dd = t_arr[te], g_arr[te], x['day'][te]
    def monitor(adapt):
        dif = errs[adapt] - errs['SBA_H']          # paired completed loss difference (>0: adaptive worse)
        fb = np.ones(len(dif), dtype=bool)         # default: baseline when evidence insufficient
        dbar = np.full(len(dif), np.nan); neff = np.zeros(len(dif))
        for d in np.unique(dd):
            idx = np.nonzero(dd == d)[0]
            tt, gg, df = tt_te[idx], gg_te[idx], dif[idx]
            done = gg[None, :] <= (tt[:, None] - 1)
            np.fill_diagonal(done, False)
            w = np.where(done, np.exp(-(tt[:, None] - gg[None, :]) / TAU_MON), 0.0)
            sw, sw2 = w.sum(1), (w * w).sum(1)
            ne = np.where(sw2 > 0, sw * sw / np.where(sw2 > 0, sw2, 1), 0.0)
            db = np.where(sw > 0, (w @ df) / np.where(sw > 0, sw, 1), np.nan)
            ok = ne >= NEFF_MIN
            fb[idx] = ~ok | (db > 0)
            dbar[idx] = db; neff[idx] = ne
        e = np.where(fb, errs['SBA_H'], errs[adapt])
        p = np.where(fb, preds['SBA_H'], preds[adapt])
        return e, p, fb, dbar, neff
    mon = {}
    for tag, adapt in (('MON_EST', 'SBA_H_EST'), ('MON_RH', 'SBA_H_RH')):
        e, p, fb, dbar, ne = monitor(adapt)
        errs[tag] = e; preds[tag] = p
        mon[tag] = dict(fb=fb, adapt=adapt)
        models[tag] = dict(mae=float(e.mean()), fallback_rate=float(fb.mean()),
                           insufficient_evidence_rate=float((ne < NEFF_MIN).mean()),
                           pred_sha256=hashlib.sha256(p.astype('<f8').tobytes()).hexdigest())
    mon_s = time.monotonic() - start - build_s - feat_s - fit_s

    # ---- scoring ----
    comps = []
    for cname, a, b in COMPARISONS:
        diff = errs[a] - errs[b]
        lo, hi = bootstrap(dd, diff, f'{world}|{k}|{cname}')
        comps.append(dict(comparison=cname, delta=float(diff.mean()), ci_low=lo, ci_high=hi, label=label(lo, hi),
                          statistically_positive=(lo is not None and lo > 0), statistically_negative=(hi is not None and hi < 0)))
    th, uu, hr, sc = theta[te], u_arr[te], x['hour'][te], since[te]
    diag = dict(theta_sd=float(th.std()), mean_changes_per_day=float(np.mean(n_changes)))
    for tag in mon:
        fb, adapt = mon[tag]['fb'], mon[tag]['adapt']
        # foregone benefit: average loss from fallback where the adaptive model was in fact better (+ = benefit lost)
        diag[tag] = dict(fallback_rate=float(fb.mean()),
                         foregone_benefit=float(np.mean(np.where(fb, errs['SBA_H'] - errs[adapt], 0.0).clip(min=0))),
                         net_effect_of_fallback=float(np.mean(np.where(fb, errs['SBA_H'] - errs[adapt], 0.0))),
                         fallback_rate_by_hour={f'{lo:02}-{hi:02}': float(fb[(hr >= lo) & (hr < hi)].mean()) for lo, hi in HOUR_BINS})
    hour = {}
    for lo, hi in HOUR_BINS:
        m = (hr >= lo) & (hr < hi)
        hour[f'{lo:02}-{hi:02}'] = {mm: float((errs['SBA_H'][m] - errs[mm][m]).mean()) for mm in VS_H}
    diag['by_hour_delta_vs_H'] = hour
    if world in ('C', 'D'):
        sb = {}
        for name, lo, hi in SINCE_BINS:
            m = (sc < 0) if lo is None else ((sc >= lo) & (sc < hi))
            blk = dict(n=int(m.sum()), fallback_rate={t: float(mon[t]['fb'][m].mean()) for t in mon} if m.any() else None, deltas={})
            if m.any():
                for mm in VS_H:
                    diff = errs['SBA_H'][m] - errs[mm][m]
                    if mm in ('SBA_H_RH', 'SBA_H_EST', 'SBA_H_RH30', 'MON_EST', 'MON_RH'):
                        lo_, hi_ = bootstrap(dd[m], diff, f'{world}|{k}|since{name}|{mm}')
                    else:
                        lo_, hi_ = None, None
                    blk['deltas'][mm] = dict(delta=float(diff.mean()), ci_low=lo_, ci_high=hi_)
            sb[name] = blk
        diag['since_change'] = sb
        post = [n for n, lo, hi in SINCE_BINS if lo is not None]
        diag['recovery_first_post_bin_delta_ge_0'] = {mm: next((n for n in post if sb[n]['n'] and sb[n]['deltas'][mm]['delta'] >= 0), None)
                                                     for mm in VS_H}
        # event-level: change events on test days (event = day + change minute, recovered from t - since)
        ch_abs = np.where(sc >= 0, tt_te - sc, -1)
        ev_keys = sorted(set(zip(dd[sc >= 0].tolist(), ch_abs[sc >= 0].tolist())))
        cum = {mm: [] for mm in VS_H}
        lat = {t: [] for t in mon}; back = {t: [] for t in mon}; detected = {t: 0 for t in mon}
        for dday, cabs in ev_keys:
            m = (dd == dday) & (ch_abs == cabs)
            order = np.nonzero(m)[0][np.argsort(tt_te[m], kind='stable')]
            win = order[sc[order] < 240]
            for mm in VS_H:
                cum[mm].append(float((errs[mm][win] - errs['SBA_H'][win]).sum()))
            for t in mon:
                fbo = mon[t]['fb'][order]
                on = np.nonzero(fbo)[0]
                if len(on):
                    first = on[0]; lat[t].append(int(sc[order][first]))
                    if sc[order][first] < 240: detected[t] += 1
                    off = np.nonzero(~fbo[first:])[0]
                    back[t].append(int(sc[order][first + off[0]]) if len(off) else None)
        diag['events'] = dict(
            n_events=len(ev_keys),
            cumulative_excess_error_first_240min_per_event={mm: dict(mean=float(np.mean(v)), median=float(np.median(v))) for mm, v in cum.items()},
            fallback_latency_min={t: dict(n_with_fallback=len(v), median=(float(np.median(v)) if v else None),
                                          share_events_detected_within_240=detected[t] / max(1, len(ev_keys))) for t, v in lat.items()},
            switch_back_min_since_change={t: dict(n=len([b for b in v if b is not None]),
                                                  median=(float(np.median([b for b in v if b is not None])) if any(b is not None for b in v) else None),
                                                  never_switched_back=sum(b is None for b in v)) for t, v in back.items()})
    harm = []
    for c in comps:
        if c['statistically_negative'] and c['comparison'] != 'SBA_H_ORC_vs_H':
            harm.append(f"world-level {c['comparison']}")
    for b, blk in diag.get('since_change', {}).items():
        for mm, v in blk.get('deltas', {}).items():
            if v['ci_high'] is not None and v['ci_high'] < 0:
                harm.append(f'since_change:{b}:{mm}')
    diag['harm_flags'] = harm
    out = dict(world=world, k=k, seed=str(SEED), versions=versions, build_s=build_s, feature_s=feat_s, fit_s_total=fit_s,
               monitor_s=mon_s, n_train=int(tr.sum()), n_test=int(te.sum()), stage1=stage1, models=models,
               comparisons=comps, diagnostics=diag)
    out['score_s'] = time.monotonic() - start - build_s - feat_s - fit_s - mon_s
    out['peak_rss_bytes'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    out['child_s'] = time.monotonic() - start
    np.savez(f'err_{world}{k}.npz', day=dd, since=sc, u=uu, fb_est=mon['MON_EST']['fb'], fb_rh=mon['MON_RH']['fb'], **errs)
    save(f'seed_{world}{k}.json', out)


def run():
    import psutil, resource
    t0 = time.monotonic()
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', PYTHONHASHSEED='0')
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
