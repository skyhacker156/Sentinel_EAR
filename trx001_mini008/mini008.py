"""TRX-001-MINI-008: environmental persistence x memory x feedback latency (exploratory; NOT verification).

Persistence worlds P30, P60, P120, P240, P480: World-B/C impairment mechanism with u(t) alternating 0.5 <-> 1.5
at irregular gamma(shape 4) dwell times of mean P minutes (CV 0.5; no periodic grid). Common random numbers:
one base seed per k is shared by all five P levels, so turn schedule, background, noise and the standard dwell
draws are identical across P; only the time scale of the u path differs (paired across persistence).
Generator, builder, bases, EFF-C fit and stage-1 cross-fitting are spliced verbatim from trx001_mini007/mini007.py
(diagnostic tuple only changed). Observer: RH_{tau,d} exactly as MINI-007. Cells: tau {15,60,240} x d {d00,d60,nat}.
Controls A, B and single-reversal C are reused from MINI-007 (identical computation, no recomputation).
No monitor, no parameter optimization, no winner selection, no law fitting. Design fixed in PLAN.md before execution.

Usage:  python mini008.py              -> supervisor (<=2 children concurrently) then aggregate
        python mini008.py child P k     -> one world-seed (P in 30,60,120,240,480)
        python mini008.py aggregate     -> cross-persistence contrasts + idealized benchmark
"""
import os, sys, time, json, hashlib, subprocess, platform
from pathlib import Path
from bisect import bisect_right

BUDGET = 1200
CHILD_DEADLINE = 1080
MAX_CONCURRENT = 2
CAP = 3_200_000_000
EXCLUDED = {(1, 1), (3, 10), (11, 3), (12, 31)}
PERSIST = [30, 60, 120, 240, 480]
ORDER = [(f'P{p}', k) for k in (1, 2, 3) for p in (30, 480, 120, 60, 240)]
TAUS = [15, 60, 240]
ARMS = [0, 60, 'nat']
PRIVILEGED = {0: True, 60: True, 'nat': False}
SINCE_BINS = [('pre', None, None), ('0-15', 0, 15), ('15-30', 15, 30), ('30-60', 30, 60), ('60-120', 60, 120),
              ('120-240', 120, 240), ('240+', 240, 10**9)]
CONFIRM = 30          # minutes of continuous alignment required to call recovery
STATE = ('R', 'B', 'A', 'D', 'C1')


def derived(label):
    return int.from_bytes(hashlib.sha256(label.encode()).digest()[:16], 'little')


def seed_of(world, k):
    return derived(f'TRX-001-MINI-008|world|P|{k}')    # shared across P levels (common random numbers)


def save(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, sort_keys=True) + '\n', encoding='utf8')


def arm_name(d):
    return 'nat' if d == 'nat' else f'd{d:02d}'


def cell(tau, d):
    return f'RH{tau}@{arm_name(d)}'


def u_path(world, impair):
    """Return (u_of_minute, change_minutes) for one day. Fixed RNG consumption per day."""
    if world.startswith('P'):
        P = float(world[1:])
        u0 = float(impair.choice([0.5, 1.5]))
        ph = float(impair.random())
        g = impair.standard_gamma(4.0, size=80)
        dw = [max(1, int(round(P * gi / 4.0))) for gi in g]
        changes, c, i = [], 300 + max(1, int(round(ph * dw[0]))), 1
        while c <= 1345:
            changes.append(c)
            assert i < 80
            c += dw[i]; i += 1
        def f(m, ch=changes, u0=u0):
            return u0 if bisect_right(ch, m) % 2 == 0 else 2.0 - u0
        return f, changes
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
    rng = np.random.Generator(np.random.PCG64(derived('TRX-001-MINI-008|boot|' + label)))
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
                seg0 = past[-1] if past else -1
                nxt = next((c for c in changes if c > mt), -1)
                pairs.append((key, t, r, carrier, hour, day.isoweekday(), day.month,
                              day.isocalendar().week, di))
                labels[key] = (y, b)
                gen[key] = (u_now, s, since, seg0, nxt)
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
    seg0 = np.array([gen[p[0]][3] for p in pairs], dtype='<i8')       # diagnostics only (segment start, local min)
    nxt = np.array([gen[p[0]][4] for p in pairs], dtype='<i8')        # diagnostics only (next change, local min; -1 none)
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
    # ---- RH grid: memory tau x feedback availability d (construction identical to MINI-007) ----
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
    errs, models, rh_te, rhn_te, med = {}, {}, {}, {}, {}
    pr, info = fit_predict(STATE + ('H',), tr, te)
    errs['SBA_H'] = np.abs(ye - pr)
    info['mae'] = float(errs['SBA_H'].mean()); info['pred_sha256'] = hashlib.sha256(pr.astype('<f8').tobytes()).hexdigest()
    models['SBA_H'] = info
    keys = [cell(tau, d) for tau in TAUS for d in ARMS]
    for tau in TAUS:
        for d in ARMS:
            RHv, RHn = rh_feat(A[d], float(tau))
            x['RH'], x['RH_none'] = RHv, RHn
            pr, info = fit_predict(STATE + ('H', 'RH'), tr, te)
            key = cell(tau, d)
            errs[key] = np.abs(ye - pr); rh_te[key] = RHv[te]; rhn_te[key] = RHn[te]
            med[key] = float(np.median(RHv[tr & (RHn == 0)]))      # sign centre from training folds only
            info['mae'] = float(errs[key].mean()); info['pred_sha256'] = hashlib.sha256(pr.astype('<f8').tobytes()).hexdigest()
            models[key] = info
    fit_s = time.monotonic() - start - build_s - feat_s

    # ---- scoring: pre-declared within-world comparisons ----
    dd, sc, uu, tt_te = x['day'][te], since[te], u_arr[te], t_arr[te]
    s0, nx = seg0[te], nxt[te]
    keyhash = hashlib.sha256('\n'.join(p[0] for p in pairs).encode()).hexdigest()
    comps = []
    def comp(name, diff):
        lo, hi = bootstrap(dd, diff, f'{world}|{k}|{name}')
        comps.append(dict(comparison=name, delta=float(diff.mean()), ci_low=lo, ci_high=hi, label=label(lo, hi),
                          statistically_positive=(lo is not None and lo > 0), statistically_negative=(hi is not None and hi < 0)))
    for key in keys:                                                    # (a) each cell vs SBA_H
        comp(f'{key}_vs_H', errs['SBA_H'] - errs[key])
    for tau in (15, 240):                                               # (b) memory vs tau60 at same latency
        for d in ARMS:
            comp(f'{cell(tau, d)}_vs_{cell(60, d)}', errs[cell(60, d)] - errs[cell(tau, d)])
    for d in (0, 60):                                                   # (c) memory x latency interaction
        diff = (errs[cell(240, d)] - errs[cell(15, d)]) - (errs[cell(240, 'nat')] - errs[cell(15, 'nat')])
        comp(f'INTERACTION[(15-240)@{arm_name(d)} - (15-240)@nat]', diff)
    for tau in TAUS:                                                    # (d) latency effect d00 vs nat
        comp(f'LATENCY_EFFECT[{tau}: d00 vs nat]', errs[cell(tau, 'nat')] - errs[cell(tau, 0)])

    # ---- diagnostics: inversion, harm, recovery (censoring-aware), accidental realignment ----
    from scipy.stats import spearmanr
    n_days_te = len(np.unique(dd))
    ev_pairs = sc >= 0
    ev_id = np.where(ev_pairs, dd * 10000 + s0, -1)
    events = sorted(set(ev_id[ev_pairs].tolist()))
    diag = dict(n_test_days=n_days_te, n_test_pairs=int(te.sum()), n_events=len(events),
                n_pairs_before_first_change=int((~ev_pairs).sum()),
                changes_per_day_mean=float(np.mean(n_changes)), sign_centre_train_median=med)
    order_all = np.lexsort((np.arange(len(tt_te)), tt_te))             # prediction time, ties by pair order (pair_id sort)
    per = {}
    for key in keys:
        avail_ = rhn_te[key] == 0
        sgn = (rh_te[key] - med[key]) * (uu - 1.0)
        inv = avail_ & (sgn < 0); ali = avail_ & (sgn > 0)
        exc = errs[key] - errs['SBA_H']                                  # positive = cell worse than baseline
        rec = dict(frac_inverted=float(inv.sum() / max(1, avail_.sum())), frac_rh_unavailable=float(1 - avail_.mean()),
                   rho_RH_u=float(spearmanr(rh_te[key][avail_], uu[avail_]).statistic),
                   cum_excess_per_test_day=float(exc.sum() / n_days_te),
                   cum_excess_per_test_day_before_first_change=float(exc[~ev_pairs].sum() / n_days_te))
        bins = {}
        for name, lo, hi in SINCE_BINS:
            m = (~ev_pairs) if lo is None else (ev_pairs & (sc >= lo) & (sc < hi))
            bins[name] = dict(n=int(m.sum()), excess_per_pair=float(exc[m].mean()) if m.any() else None,
                              frac_inverted=float(inv[m].sum() / max(1, (m & avail_).sum())) if m.any() else None)
        rec['since_bins'] = bins
        # per-event (non-overlapping segments: each pair belongs only to the most recent change)
        seg_exc, seg_exc30, status, rtime, ctime, entry_aligned, prev_status = [], [], [], [], [], [], []
        last_status_by_day = {}
        for e in events:
            m = ev_id == e
            o = order_all[m[order_all]]
            dday = e // 10000; c = e % 10000
            seg_exc.append(float(exc[o].sum())); seg_exc30.append(float(exc[o][sc[o] < 30].sum()))
            nx_e = int(nx[o][0])
            L = (nx_e - c) if nx_e >= 0 else int(sc[o].max()) + 1     # observable segment length (minutes since change)
            cause = 'next_change' if nx_e >= 0 else 'day_end'
            oa = o[avail_[o]]
            st, rt = None, None
            for j, i in enumerate(oa):
                si = int(sc[i])
                if si + CONFIRM > L: break
                win = oa[(sc[oa] >= si) & (sc[oa] < si + CONFIRM)]
                if ali[win].all():
                    st, rt = 'recovered', si; break
            if st is None: st = 'censored_' + cause
            status.append(st); rtime.append(rt); ctime.append(max(0, L - CONFIRM))
            entry_aligned.append(bool(ali[oa[0]]) if len(oa) else None)
            prev_status.append(last_status_by_day.get(dday))
            last_status_by_day[dday] = st
        seg_exc, seg_exc30 = np.array(seg_exc), np.array(seg_exc30)
        n_ev = len(events)
        # Kaplan-Meier on recovery time (censored at last time a recovery could still be confirmed)
        tms = np.array([rt if s_ == 'recovered' else ct for s_, rt, ct in zip(status, rtime, ctime)], dtype=float)
        evt = np.array([s_ == 'recovered' for s_ in status])
        surv, km = 1.0, {}
        for tq in np.unique(tms[evt]):
            at_risk = (tms >= tq).sum(); d_ = ((tms == tq) & evt).sum()
            surv *= 1 - d_ / at_risk; km[float(tq)] = surv
        def km_at(t_):
            v = [s for tq, s in km.items() if tq <= t_]
            return v[-1] if v else 1.0
        km_med = next((tq for tq, s in km.items() if s <= 0.5), None)
        rec['events'] = dict(
            n=n_ev, segment_excess_mean=float(seg_exc.mean()), segment_excess_median=float(np.median(seg_exc)),
            frac_segments_harmful=float((seg_exc > 0).mean()), first30_excess_mean=float(seg_exc30.mean()),
            frac_recovered=float(np.mean([s_ == 'recovered' for s_ in status])),
            frac_censored_next_change=float(np.mean([s_ == 'censored_next_change' for s_ in status])),
            frac_censored_day_end=float(np.mean([s_ == 'censored_day_end' for s_ in status])),
            frac_aligned_at_entry=float(np.mean([bool(a_) for a_ in entry_aligned if a_ is not None])),
            recovery_time_median_among_recovered=float(np.median([r for r in rtime if r is not None])) if any(r is not None for r in rtime) else None,
            km_median_recovery=km_med, km_unrecovered_at_60=km_at(60), km_unrecovered_at_120=km_at(120))
        pu = np.array([p_ is not None and p_ != 'recovered' for p_ in prev_status])
        pr_ = np.array([p_ == 'recovered' for p_ in prev_status])
        ea = np.array([bool(a_) for a_ in entry_aligned])
        npairs = np.array([int((ev_id == e).sum()) for e in events])
        def per_pair(mask):
            return float(seg_exc[mask].sum() / npairs[mask].sum()) if mask.any() else None
        rec['accidental_realignment'] = dict(
            n_prev_unrecovered=int(pu.sum()), n_prev_recovered=int(pr_.sum()),
            frac_entry_aligned_given_prev_unrecovered=float(ea[pu].mean()) if pu.any() else None,
            frac_entry_aligned_given_prev_recovered=float(ea[pr_].mean()) if pr_.any() else None,
            excess_per_pair_prev_unrecovered_entry_aligned=per_pair(pu & ea),
            excess_per_pair_prev_unrecovered_entry_inverted=per_pair(pu & ~ea),
            excess_per_pair_prev_recovered=per_pair(pr_),
            note='descriptive; binary alternation makes a stale pre-change state align with the next regime')
        per[key] = rec
    diag['cells'] = per
    np.savez(f'errs_{world}_{k}.npz', day=dd, keyhash=np.array(keyhash), **{kk: v for kk, v in errs.items()})
    out = dict(world=world, k=k, seed=str(SEED), versions=versions, build_s=build_s, feature_s=feat_s, fit_s_total=fit_s,
               n_train=int(tr.sum()), n_test=int(te.sum()), stage1=stage1, models=models, comparisons=comps,
               diagnostics=diag, pair_key_sha256=keyhash,
               errs_npz_sha256=hashlib.sha256(Path(f'errs_{world}_{k}.npz').read_bytes()).hexdigest(),
               privileged_arms=[arm_name(d) for d in ARMS if PRIVILEGED[d]])
    out['score_s'] = time.monotonic() - start - build_s - feat_s - fit_s
    out['peak_rss_bytes'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    out['child_s'] = time.monotonic() - start
    save(f'seed_{world}{k}.json', out)


def aggregate():
    import numpy as np
    from scipy.stats import spearmanr
    from scipy.signal import lfilter
    t0 = time.monotonic()
    out = dict(note='cross-persistence contrasts are paired by common random numbers (identical pair keys and days per k)')
    seeds = {}
    for p in PERSIST:
        for k in (1, 2, 3):
            f = Path(f'seed_P{p}{k}.json')
            if f.is_file(): seeds[(p, k)] = json.loads(f.read_text())
    keys = [cell(tau, d) for tau in TAUS for d in ARMS]
    # (e) monotonicity of world-level delta across persistence, descriptive Spearman per seed
    mono = {}
    for key in keys:
        for k in (1, 2, 3):
            vals = [(p, next(c['delta'] for c in seeds[(p, k)]['comparisons'] if c['comparison'] == f'{key}_vs_H'))
                    for p in PERSIST if (p, k) in seeds]
            if len(vals) >= 3:
                mono[f'{key}|k{k}'] = dict(n_levels=len(vals), spearman_P_vs_delta=float(spearmanr(*zip(*vals)).statistic))
    out['monotonicity_descriptive'] = mono
    # (f) pre-declared paired cross-persistence contrasts (P480 vs P30)
    cross = []
    for k in (1, 2, 3):
        if (30, k) not in seeds or (480, k) not in seeds: continue
        z30, z480 = np.load(f'errs_P30_{k}.npz'), np.load(f'errs_P480_{k}.npz')
        assert str(z30['keyhash']) == str(z480['keyhash']) and np.array_equal(z30['day'], z480['day'])
        dd = z30['day']
        D = lambda z, key: z['SBA_H'] - z[key]
        def add(name, diff):
            lo, hi = bootstrap(dd, diff, f'X|{k}|{name}')
            cross.append(dict(k=k, comparison=name, delta=float(diff.mean()), ci_low=lo, ci_high=hi, label=label(lo, hi),
                              statistically_positive=lo > 0, statistically_negative=hi < 0))
        for key in keys:
            add(f'PERSIST[{key}: P480 - P30]', D(z480, key) - D(z30, key))
        mp = lambda z: D(z, cell(15, 'nat')) - D(z, cell(240, 'nat'))
        add('MP_nat[(15-240)@nat: P30 - P480]', mp(z30) - mp(z480))
        for d in (0, 60):
            ic = lambda z: (D(z, cell(15, d)) - D(z, cell(240, d))) - (D(z, cell(15, 'nat')) - D(z, cell(240, 'nat')))
            add(f'MLP[IC_{arm_name(d)}: P30 - P480]', ic(z30) - ic(z480))
    out['cross_persistence'] = cross
    # controls reused from MINI-007 (identical computation on MINI-005/006/007 seeds)
    ctrl = {}
    for w in 'ABC':
        for k in (1, 2, 3):
            f = Path(os.environ.get('MINI007_RUN', '')) / f'seed_{w}{k}.json'
            if not f.is_file(): ctrl[f'{w}{k}'] = 'not found'; continue
            j = json.loads(f.read_text())
            ctrl[f'{w}{k}'] = dict(file_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
                                   cells={key: {kk: c[kk] for kk in ('delta', 'ci_low', 'ci_high', 'label')}
                                          for key in keys for c in j['comparisons'] if c['comparison'] == f'{key}_vs_H'})
    out['controls_from_mini007'] = ctrl
    # idealized exponential-memory benchmark (descriptive reference only; no fitting, no comparison statistic)
    ideal = {}
    rng = np.random.Generator(np.random.PCG64(derived('TRX-001-MINI-008|ideal')))
    for p in PERSIST:
        dw = np.maximum(1, np.round(p * rng.standard_gamma(4.0, size=int(3_000_000 / p) + 10) / 4)).astype(int)
        u = np.repeat(np.where(np.arange(len(dw)) % 2 == 0, 1.0, -1.0), dw)[:3_000_000]
        for tau in TAUS:
            a = 1 - np.exp(-1 / tau)
            xf = lfilter([a], [1, -(1 - a)], u)
            for dname, dl in (('d00', 0), ('d60', 60), ('nat~90', 90)):
                xs, us = xf[5000:len(u) - dl], u[5000 + dl:]
                ideal[f'P{p}|RH{tau}|{dname}'] = dict(
                    corr=float(np.corrcoef(xs, us)[0, 1]), frac_sign_mismatch=float(np.mean(np.sign(xs) != us)),
                    corr_exponential_dwell_closed_form=float(np.exp(-2 * dl / p) / (1 + 2 * tau / p)))
    out['idealized_benchmark'] = dict(values=ideal, note='perfect-signal exponential filter of a delayed +/-1 alternating '
                                      'path with gamma(4) dwells mean P; nat~90 uses the MINI-006 natural-delay equivalence '
                                      'as a nominal value; descriptive reference only')
    out['aggregate_s'] = time.monotonic() - t0
    save('aggregate.json', out)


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
            why = 'aggregate budget' if time.monotonic() - t0 >= BUDGET - 30 and p.poll() is None else None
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
    agg = 'not run'
    left = BUDGET - (time.monotonic() - t0)
    if left > 5:
        try:
            r = subprocess.run([sys.executable, os.path.abspath(__file__), 'aggregate'], env=env, timeout=left - 2)
            agg = 'ok' if r.returncode == 0 else f'exit {r.returncode}'
        except subprocess.TimeoutExpired:
            agg = 'budget exhausted'
    if agg != 'ok' and not hold: hold = f'aggregate {agg}'
    save('summary.json', dict(status='HOLD: ' + hold if hold else 'COMPLETE', budget_s=BUDGET, aggregate=agg,
                              aggregate_s=time.monotonic() - t0, completed=[f'{w}{k}' for w, k in sorted(done)]))
    print('done', time.monotonic() - t0)


if __name__ == '__main__':
    if len(sys.argv) == 1: run()
    elif sys.argv[1] == 'child': child('P' + sys.argv[2].lstrip('P'), int(sys.argv[3]))
    elif sys.argv[1] == 'aggregate': aggregate()
