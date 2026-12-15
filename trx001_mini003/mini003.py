"""TRX-001-MINI-003: exploratory hidden-sensitivity estimation from causal residual history (NOT verification).

Worlds A (Markov, negative control) and B (hidden daily impairment) use the MINI/MINI-002 generator
unchanged (World B parameters preserved). BOS, fold 0 (test = ISO week mod 4 == 0). Ratified EFF-C fit.
Observer features use only outcomes of turns completed (gate-out <= t-1) earlier on the SAME service day,
with residuals from a cross-fitted present-state model; the hidden factor u_day enters only the oracle.
Design fixed in PLAN.md before execution.

Usage:  python mini003.py               -> supervisor
        python mini003.py child W k      -> one world-seed
"""
import os, sys, time, json, hashlib, subprocess, platform
from pathlib import Path

BUDGET = 1200
CAP = 6_000_000_000
EXCLUDED = {(1, 1), (3, 10), (11, 3), (12, 31)}
ORDER = [(w, k) for k in (1, 2, 3) for w in ('A', 'B')]
TAU_RH = 120.0          # residual-history decay (minutes), fixed
LAMBDA = 10.0           # ridge shrinkage for the daily sensitivity estimate, fixed
THETA_FLAG = 0.25       # descriptive "sensitivity detected" threshold on theta_hat, fixed
HOUR_BINS = [(5, 7), (7, 9), (9, 12), (12, 16), (16, 24)]   # scheduled outbound local hour
LATENCY_RHO = 0.5       # latency = earliest bin with Spearman(theta_hat, u) >= 0.5
STATE = ('R', 'B', 'A', 'D', 'C1')
MODELS = {
    'SBA':        STATE,
    'SBA_H':      STATE + ('H',),
    'SBA_RH':     STATE + ('RH',),
    'SBA_H_RH':   STATE + ('H', 'RH'),
    'SBA_H_EST':  STATE + ('H', 'EST'),
    'SBA_H_ORC':  STATE + ('H', 'ORC'),
}
COMPARISONS = [
    ('H_given_state',    'SBA',       'SBA_H'),
    ('RH_given_state',   'SBA',       'SBA_RH'),
    ('RH_beyond_H',      'SBA_H',     'SBA_H_RH'),
    ('EST_beyond_H',     'SBA_H',     'SBA_H_EST'),     # primary
    ('ORC_beyond_H',     'SBA_H',     'SBA_H_ORC'),     # oracle headroom
    ('EST_to_ORC_gap',   'SBA_H_EST', 'SBA_H_ORC'),
]


def derived(label):
    return int.from_bytes(hashlib.sha256(label.encode()).digest()[:16], 'little')


def seed_of(w, k):
    return derived(f'TRX-001-MINI-003|world|{w}|{k}')


def save(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, sort_keys=True) + '\n', encoding='utf8')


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
    hidden = world == 'B'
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

    # ---- generator: identical to trx001_mini/mini.py child() for worlds A and B ----
    host, place, pairs, labels, gen = [], [], [], {}, {}
    prev = []
    for di, day in enumerate(days):
        base = minute(day, 'America/New_York')
        west = minute(day, 'America/Phoenix')
        u_day = float(impair.choice([0.5, 1.0, 1.5])) if hidden else 0.0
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
            imp = 0
            if hidden:
                kk = sum(max(0, g - a - 15) * exp(-(t - g) / 180)
                         for a, g, _ in carry + events if t - 360 <= g <= t - 61)
                imp = min(20, int(u_day * kk / 100))
                y = min(120, y + imp)
            assert 0 <= y <= 120 and r + y >= 1
            events.append((s, s + y, key))
            if (day.month, day.day) not in EXCLUDED:
                pairs.append((key, t, r, carrier, hour, day.isoweekday(), day.month,
                              day.isocalendar().week, di))
                labels[key] = (y, b)
                gen[key] = (u_day, imp, s)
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
    s_arr = np.array([gen[p[0]][2] for p in pairs], dtype='<i8')
    u_arr = np.array([gen[p[0]][0] for p in pairs], dtype='<f8')      # hidden: oracle only
    g_arr = s_arr + y                                                  # gate-out of each turn (its completion)
    fold = x['week'] % 4
    tr = fold != 0
    build_s = time.monotonic() - start
    cells = np.array([f'C{c:02}|{h:02}' for c, h in zip(x['carrier'], x['hour'])])
    dfs = dict(R=5, B=4, A=4, D=4, C1=4, H=4, RH=4, EST=4, ORC=4)

    def design(feats, fit_rows):
        """Frozen-protocol basis; knots, scaling, FE levels from fit_rows only. Returns CSR over all rows."""
        cols, keys = [], []
        def add(key, v, scale=True):
            v = np.asarray(v, dtype=float)
            if key != 'intercept':
                a = v[fit_rows]
                if a.min() == a.max(): return
                if scale: v = (v - a.mean()) / a.std(ddof=0)
            cols.append(sp.csr_matrix(v[:, None])); keys.append(key)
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
        for key, v in [('cell', cells), ('weekday', x['weekday']), ('month', x['month'])]:
            freq = Counter(v[fit_rows])
            if key == 'cell':
                # pooled to ALL|POOL if unseen/sparse in fit_rows (frozen §8.3); here cells are dense by construction
                assert min(freq.values()) >= 20 and set(v) == set(freq)
            else:
                assert len(freq) == (7 if key == 'weekday' else 12)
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

    # ---- stage 1: cross-fitted present-state predictions for every pair (no test outcome reaches a training row) ----
    stage1 = {}
    yhat = np.full(len(y), np.nan)
    for f in (1, 2, 3):
        fit_rows = tr & (fold != f)
        pr, info = fit_predict(STATE, fit_rows, fold == f)
        yhat[fold == f] = pr; stage1[f'inner_fold{f}'] = info
    pr, info = fit_predict(STATE, tr, fold == 0)
    yhat[fold == 0] = pr; stage1['outer_fold0'] = info
    resid = y - yhat
    assert np.isfinite(resid).all()

    # ---- observer features: same service day, completed turns only (gate-out <= t-1), target excluded ----
    RH = np.zeros(len(y)); RH_none = np.ones(len(y), dtype='<i8')
    theta = np.zeros(len(y)); ncomp = np.zeros(len(y), dtype='<i8')
    hx = x['H'] / 100.0
    for d in np.unique(x['day']):
        idx = np.nonzero(x['day'] == d)[0]
        tt, gg, rr, xx = t_arr[idx], g_arr[idx], resid[idx], hx[idx]
        done = gg[None, :] <= (tt[:, None] - 1)                   # [i, j]: j completed before i's cutoff
        np.fill_diagonal(done, False)                             # target never its own history (also g_i > t_i)
        w = np.where(done, np.exp(-(tt[:, None] - gg[None, :]) / TAU_RH), 0.0)
        sw = w.sum(1)
        has = sw > 0
        RH[idx[has]] = (w @ rr)[has] / sw[has]
        RH_none[idx] = (~has).astype('<i8')
        dm = done.astype(float)
        theta[idx] = (dm @ (rr * xx)) / (dm @ (xx * xx) + LAMBDA)
        ncomp[idx] = done.sum(1)
    x['RH'], x['RH_none'] = RH, RH_none
    x['EST'] = theta * hx
    x['ORC'] = u_arr * hx                                         # oracle: true hidden sensitivity x observable H
    feat_s = time.monotonic() - start - build_s

    # ---- stage 2 ----
    te = fold == 0
    ye = y[te].astype(float)
    models, errs = {}, {}
    for name, feats in MODELS.items():
        pr, info = fit_predict(feats, tr, te)
        e = np.abs(ye - pr)
        errs[name] = e
        info['mae'] = float(e.mean()); info['pred_sha256'] = hashlib.sha256(pr.astype('<f8').tobytes()).hexdigest()
        models[name] = info

    # ---- sensitivity estimation diagnostics (test pairs) ----
    th, uu, hr, dd = theta[te], u_arr[te], x['hour'][te], x['day'][te]
    diag = dict(theta_mean=float(th.mean()), theta_sd=float(th.std()),
                share_theta_gt_flag=float((th > THETA_FLAG).mean()),
                mean_completed_same_day=float(ncomp[te].mean()))
    if hidden:
        diag['spearman_pair'] = float(spearmanr(th, uu).statistic)
        last = [np.nonzero(dd == d)[0][np.argmax(t_arr[te][dd == d])] for d in np.unique(dd)]
        diag['spearman_day_end'] = float(spearmanr(th[last], uu[last]).statistic)
        diag['theta_mean_by_u'] = {str(u): float(th[uu == u].mean()) for u in (0.5, 1.0, 1.5)}
        diag['share_theta_gt_flag_by_u'] = {str(u): float((th[uu == u] > THETA_FLAG).mean()) for u in (0.5, 1.0, 1.5)}
        bins = {}
        for lo, hi in HOUR_BINS:
            m = (hr >= lo) & (hr < hi)
            bins[f'{lo:02}-{hi:02}'] = dict(n=int(m.sum()), spearman=float(spearmanr(th[m], uu[m]).statistic),
                                           mean_completed=float(ncomp[te][m].mean()))
        diag['by_hour'] = bins
        lat = [b for b, v in bins.items() if v['spearman'] >= LATENCY_RHO]
        diag['latency_first_bin_rho_ge_0.5'] = lat[0] if lat else None
    out = dict(world=world, k=k, seed=str(SEED), versions=versions, build_s=build_s, feature_s=feat_s,
               n_train=int(tr.sum()), n_test=int(te.sum()), stage1=stage1, models=models, sensitivity=diag,
               resid_test_mae_stage1=float(np.abs(resid[te]).mean()))
    out['peak_rss_bytes'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    out['child_s'] = time.monotonic() - start
    np.savez(f'err_{world}{k}.npz', day=x['day'][te], **errs)
    save(f'seed_{world}{k}.json', out)


def bootstrap(day, diff, label, reps=2000):
    import numpy as np
    days = np.unique(day)
    pos = np.searchsorted(days, day)
    sums = np.bincount(pos, weights=diff, minlength=len(days))
    cnts = np.bincount(pos, minlength=len(days)).astype(float)
    n = len(days)
    rng = np.random.Generator(np.random.PCG64(derived('TRX-001-MINI-003|boot|' + label)))
    stats = np.empty(reps)
    for r in range(reps):
        idx = np.empty(n, dtype=np.int64)
        idx[0] = rng.integers(0, n)
        for j in range(1, n):
            idx[j] = rng.integers(0, n) if rng.random() < 1 / 7 else (idx[j - 1] + 1) % n
        stats[r] = sums[idx].sum() / cnts[idx].sum()
    lo, hi = np.percentile(stats, [2.5, 97.5], method='linear')
    return float(lo), float(hi)


def label(lo, hi):
    if lo >= 0.5: return 'PRACTICAL BENEFIT'
    if lo > -0.5 and hi < 0.5: return 'PRACTICAL EQUIVALENCE'
    if hi <= -0.5: return 'PRACTICAL DETERIORATION'
    return 'INCONCLUSIVE'


def analyse(done):
    import numpy as np
    rows = []
    for w, k in done:
        info = json.loads(Path(f'seed_{w}{k}.json').read_text())
        z = np.load(f'err_{w}{k}.npz')
        for name, a, b in COMPARISONS:
            diff = z[a] - z[b]
            lo, hi = bootstrap(z['day'], diff, f'{w}|{k}|{name}')
            rows.append(dict(world=w, seed_index=k, comparison=name, delta=float(diff.mean()), ci_low=lo,
                             ci_high=hi, label=label(lo, hi), statistically_positive=lo > 0,
                             mae_first=info['models'][a]['mae'], mae_second=info['models'][b]['mae']))
    ratios = []
    for w, k in done:
        if w != 'B': continue
        get = lambda c: next(r['delta'] for r in rows if r['world'] == w and r['seed_index'] == k and r['comparison'] == c)
        ratios.append(dict(seed_index=k, est_over_oracle_headroom=get('EST_beyond_H') / get('ORC_beyond_H'),
                           rh_over_oracle_headroom=get('RH_beyond_H') / get('ORC_beyond_H')))
    false_det = [dict(seed_index=r['seed_index'], comparison=r['comparison'], statistically_positive=r['statistically_positive'],
                      label=r['label']) for r in rows if r['world'] == 'A' and r['comparison'] in ('EST_beyond_H', 'RH_beyond_H', 'RH_given_state')]
    return rows, ratios, false_det


def run():
    import psutil, resource
    t0 = time.monotonic()
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', PYTHONHASHSEED='0')
    Path('run').mkdir()
    os.chdir('run')
    ledger, done, hold = [], [], None
    for w, k in ORDER:
        tic = time.monotonic()
        cap = min(CAP, psutil.virtual_memory().available - 1_500_000_000)
        proc = subprocess.Popen([sys.executable, os.path.abspath(__file__), 'child', w, str(k)], env=env,
                                preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (cap, cap)))
        ps, peak, why = psutil.Process(proc.pid), 0, None
        while proc.poll() is None:
            try: peak = max(peak, ps.memory_info().rss)
            except psutil.NoSuchProcess: break
            if time.monotonic() - t0 >= BUDGET: why = 'aggregate budget'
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
    rows, ratios, false_det = analyse(done)
    save('summary.json', dict(status='HOLD: ' + hold if hold else 'COMPLETE', budget_s=BUDGET,
                              aggregate_s=time.monotonic() - t0, completed=[f'{w}{k}' for w, k in done],
                              results=rows, oracle_headroom_ratios=ratios, world_A_false_detection=false_det))
    print('done', time.monotonic() - t0)


if __name__ == '__main__':
    if len(sys.argv) == 1: run()
    elif sys.argv[1] == 'child': child(sys.argv[2], int(sys.argv[3]))
