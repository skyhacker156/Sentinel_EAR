"""TRX-001-MINI: exploratory instrument diagnostic (NOT verification).

Three synthetic worlds x three dedicated development seeds, BOS host, fold 0 only,
M3/M4 comparisons, ratified EFF-C solver (bounded dual LAD, HiGHS IPM, default crossover).
Generator = EFF-B1 bench.py (sha256 176a9872...) world code, with the World B hidden
impairment added. All parameters are fixed in PLAN.md before any scoring.

Usage (clean directory, threads pinned):  python mini.py            -> supervisor
                                          python mini.py child W k  -> one world-seed
"""
import os, sys, time, json, hashlib, subprocess, platform
from pathlib import Path

BUDGET = 1200                      # hard aggregate wall budget, seconds
CAP = 6_000_000_000                # address-space ceiling per child (bytes)
WORLDS = ('A', 'B', 'C')
ORDER = [(w, k) for k in (1, 2, 3) for w in WORLDS]   # interleaved: A1 B1 C1 A2 ...
DELTA = 0.5
EXCLUDED = {(1, 1), (3, 10), (11, 3), (12, 31)}


def derived(label):
    return int.from_bytes(hashlib.sha256(label.encode()).digest()[:16], 'little')


def seed_of(world, k):
    return derived(f'TRX-001-MINI|world|{world}|{k}')


def save(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, sort_keys=True) + '\n', encoding='utf8')


# ---------------------------------------------------------------- child ----
def child(world, k):
    import numpy as np, scipy, resource
    from scipy import sparse as sp
    from scipy.optimize import linprog
    from scipy.optimize._highspy import _core
    from zoneinfo import ZoneInfo
    from datetime import datetime, timedelta
    from collections import Counter
    from math import exp
    from statistics import median
    from bisect import bisect_left
    highs = '.'.join(str(getattr(_core, 'HIGHS_VERSION_' + x)) for x in ('MAJOR', 'MINOR', 'PATCH'))
    versions = dict(python=platform.python_version(), numpy=np.__version__,
                    scipy=scipy.__version__, highs=highs)
    assert (np.__version__, scipy.__version__, highs) == ('2.3.5', '1.17.0', '1.8.0')
    SEED = seed_of(world, k)
    hidden = world == 'B'
    start = time.monotonic()
    days = [datetime(2024, 1, 1) + timedelta(days=i) for i in range(366)]

    def minute(day, zone):
        return int(day.replace(tzinfo=ZoneInfo(zone)).timestamp() // 60)

    # spawn(4): children 0..2 are identical to bench.py's spawn(3) children.
    bos, phx, noise, impair = [np.random.Generator(np.random.PCG64(x))
                               for x in np.random.SeedSequence(SEED).spawn(4)]

    def background(rng):                      # unchanged from bench.py
        down = False
        for m in range(240, 1410, 5):
            if rng.random() < (.12 if down else .035):
                down = not down
            yield m, int(rng.integers(42, 95) if down else rng.integers(0, 12))

    host, place, pairs, labels, impair_log = [], [], [], {}, {}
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
                # Hidden impairment from completed host departures in the H window,
                # slower decay (180) than H (120), scaled by a hidden daily factor.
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
                impair_log[key] = imp
        host.extend(events)
        prev = events

    def accessor(events):                     # unchanged from bench.py
        events.sort(key=lambda z: (z[0], z[2] or ''))
        times = [e[0] for e in events]
        def view(t, exclude):
            left, right = (bisect_left(times, t + i) for i in (-480, 60))
            return [(s, g if g < t else None) for s, g, kk in events[left:right] if kk != exclude]
        return view
    local, remote = accessor(host), accessor(place)

    def flow(t, view):                        # unchanged from bench.py
        recent = [g - s for s, g in view if g is not None and g >= t - 60]
        h = sum(max(0, g - s - 15) * exp((g - t) / 120) for s, g in view
                if g is not None and t - 360 <= g < t - 60)
        return (median(recent) if len(recent) >= 3 else 0, int(len(recent) < 3), h)

    def build(pair, view, other):             # unchanged from bench.py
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
    imp = np.array([impair_log[p[0]] for p in pairs], dtype='<i8')
    assert np.array_equal(x['B'], [labels[p[0]][1] for p in pairs])
    tr = x['week'] % 4 != 0
    build_s = time.monotonic() - start

    specs = {'M3': ('R', 'B', 'A', 'D', 'C1'), 'M4': ('R', 'B', 'A', 'D', 'C1', 'H'),
             'M3noBA': ('R', 'D', 'C1'), 'M4noBA': ('R', 'D', 'C1', 'H')}
    models = ('M3', 'M4', 'M3noBA', 'M4noBA') if world == 'C' else ('M3', 'M4')
    dfs = dict(R=5, B=4, A=4, D=4, C1=4, H=4)
    out = dict(world=world, k=k, seed=str(SEED), versions=versions, build_s=build_s,
               n_train=int(tr.sum()), n_test=int((~tr).sum()), models={},
               impairment=dict(mean_test=float(imp[~tr].mean()), sd_test=float(imp[~tr].std()),
                               share_positive_test=float((imp[~tr] > 0).mean())))
    yt, ye = y[tr].astype(float), y[~tr].astype(float)
    errs = {}
    for model in models:
        tic = time.monotonic()
        cols, keys, knots_out = [], [], {}
        def add(key, v, scale=True):
            v = np.asarray(v, dtype=float)
            if key != 'intercept':
                a = v[tr]
                if a.min() == a.max(): return
                if scale: v = (v - a.mean()) / a.std(ddof=0)
            cols.append(sp.csr_matrix(v[:, None])); keys.append(key)
        add('intercept', np.ones(len(y)), False)
        for name in specs[model]:
            v = x[name].astype(float)
            use = tr & (x['thin'] == 0) if name == 'C1' else tr
            if not use.any(): continue
            df = dfs[name]
            kn = np.unique(np.quantile(v[use], .05 + .90 * np.arange(df + 1) / df, method='linear'))
            knots_out[name] = kn.tolist()
            add(name, v)
            if len(kn) >= 3:
                a, b2 = kn[-2:]
                for j, kv in enumerate(kn[:-2]):
                    add(name + ':' + str(j), (np.maximum(v - kv, 0)**3 - np.maximum(v - a, 0)**3 * (b2 - kv) / (b2 - a)
                                            + np.maximum(v - b2, 0)**3 * (a - kv) / (b2 - a)) / (b2 - kn[0])**2)
            if name == 'C1': add('thin', x['thin'], False)
        cells = np.array([f'C{c:02}|{h:02}' for c, h in zip(x['carrier'], x['hour'])])
        for key, v in [('cell', cells), ('weekday', x['weekday']), ('month', x['month'])]:
            freq = Counter(v[tr])
            if key == 'cell': assert min(freq.values()) >= 20 and set(v) == set(freq)
            else: assert len(freq) == (7 if key == 'weekday' else 12)
            ref = min(freq, key=lambda q: (-freq[q], q))
            for q in sorted(freq):
                if q != ref: add(key + str(q), v == q, False)
        design = sp.hstack(cols, format='csr')
        X, T = design[tr], design[~tr]
        n, p = X.shape
        design_s = time.monotonic() - tic
        tic = time.monotonic()
        res = linprog(-yt, A_eq=X.T.tocsr(), b_eq=np.zeros(p), bounds=(-1, 1), method='highs-ipm')
        fit_s = time.monotonic() - tic
        assert res.status == 0, res.message
        beta = -res.eqlin.marginals
        pred = (T @ beta).astype('<f8')
        e = np.abs(ye - pred)
        errs[model] = e
        out['models'][model] = dict(p=p, design_s=design_s, fit_s=fit_s, nit=int(res.nit),
                                    status=int(res.status), lp_objective=float(-res.fun),
                                    objective=float(np.abs(yt - X @ beta).sum()),
                                    mae=float(e.mean()), knots=knots_out,
                                    pred_sha256=hashlib.sha256(pred.tobytes()).hexdigest())
    out['peak_rss_bytes'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    out['child_s'] = time.monotonic() - start
    np.savez(f'err_{world}{k}.npz', day=x['day'][~tr], **errs)
    save(f'world_{world}{k}.json', out)


# ------------------------------------------------------------ analysis ----
def bootstrap(day, diff, label, reps=2000):
    """Exploratory stationary day-block bootstrap (mean block 7) over fold-0 test days."""
    import numpy as np
    days = np.unique(day)
    pos = np.searchsorted(days, day)
    sums = np.bincount(pos, weights=diff, minlength=len(days))
    cnts = np.bincount(pos, minlength=len(days)).astype(float)
    n = len(days)
    rng = np.random.Generator(np.random.PCG64(derived('TRX-001-MINI|boot|' + label)))
    stats = np.empty(reps)
    for r in range(reps):
        idx = np.empty(n, dtype=np.int64)
        idx[0] = rng.integers(0, n)
        for j in range(1, n):
            idx[j] = rng.integers(0, n) if rng.random() < 1 / 7 else (idx[j - 1] + 1) % n
        stats[r] = sums[idx].sum() / cnts[idx].sum()
    lo, hi = np.percentile(stats, [2.5, 97.5], method='linear')
    return float(lo), float(hi), int(n)


def classify(lo, hi):
    if lo >= DELTA: return 'PRACTICAL BENEFIT'
    if lo > -DELTA and hi < DELTA: return 'PRACTICAL EQUIVALENCE'
    if hi <= -DELTA: return 'PRACTICAL DETERIORATION'
    return 'INCONCLUSIVE'


def analyse(done):
    import numpy as np
    rows = []
    for w, k in done:
        info = json.loads(Path(f'world_{w}{k}.json').read_text())
        z = np.load(f'err_{w}{k}.npz')
        comps = [('H_full', 'M3', 'M4')] + ([('H_noBA', 'M3noBA', 'M4noBA')] if w == 'C' else [])
        for name, small, large in comps:
            diff = z[small] - z[large]
            lo, hi, nd = bootstrap(z['day'], diff, f'{w}|{k}|{name}')
            rows.append(dict(world=w, seed_index=k, comparison=name,
                             delta_H=float(diff.mean()), ci_low=lo, ci_high=hi,
                             label=classify(lo, hi), test_days=nd,
                             mae_small=info['models'][small]['mae'],
                             mae_large=info['models'][large]['mae']))
    return rows


def verdicts(rows):
    get = lambda w, c: [r for r in rows if r['world'] == w and r['comparison'] == c]
    A, B, Cn, Cf = get('A', 'H_full'), get('B', 'H_full'), get('C', 'H_noBA'), get('C', 'H_full')
    out = {}
    if len(A) == 3 and len(B) == 3:
        if all(r['label'] == 'PRACTICAL EQUIVALENCE' for r in A) and all(r['label'] == 'PRACTICAL BENEFIT' for r in B):
            out['Q2_distinguish'] = 'DISTINGUISHED'
        elif min(r['delta_H'] for r in B) > max(r['delta_H'] for r in A):
            out['Q2_distinguish'] = 'PARTIAL'
        else:
            out['Q2_distinguish'] = 'NOT DISTINGUISHED'
    if len(Cn) == 3 and len(Cf) == 3:
        out['Q3_omitted_state'] = ('ARTEFACT REPRODUCED'
            if all(r['label'] == 'PRACTICAL BENEFIT' for r in Cn) and all(r['label'] == 'PRACTICAL EQUIVALENCE' for r in Cf)
            else 'NOT REPRODUCED')
    stab = {}
    for (w, c), grp in {('A', 'H_full'): A, ('B', 'H_full'): B, ('C', 'H_full'): Cf, ('C', 'H_noBA'): Cn}.items():
        if grp:
            d = [r['delta_H'] for r in grp]
            stab[f'{w}|{c}'] = dict(n=len(d), min=min(d), max=max(d), range=max(d) - min(d),
                                    same_sign=all(v > 0 for v in d) or all(v < 0 for v in d),
                                    labels=[r['label'] for r in grp])
    out['Q4_stability'] = stab
    return out


# ---------------------------------------------------------- supervisor ----
def run():
    import psutil, resource
    t0 = time.monotonic()
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1',
               MKL_NUM_THREADS='1', PYTHONHASHSEED='0')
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
        rec = dict(world=w, k=k, exit=rc, wall=time.monotonic() - tic,
                   elapsed=time.monotonic() - t0, sampled_peak=peak, guard=why)
        ledger.append(rec); save('ledger.json', ledger); print(rec, flush=True)
        if rc or why:
            hold = why or f'child exit {rc}'
            break
        done.append((w, k))
    rows = analyse(done)
    summary = dict(status='HOLD: ' + hold if hold else 'COMPLETE', budget_s=BUDGET,
                   aggregate_s=time.monotonic() - t0, completed=[f'{w}{k}' for w, k in done],
                   delta=DELTA, results=rows, verdicts=verdicts(rows))
    save('summary.json', summary)
    print(json.dumps(summary['verdicts'], indent=1))


if __name__ == '__main__':
    if len(sys.argv) == 1: run()
    elif sys.argv[1] == 'child': child(sys.argv[2], int(sys.argv[3]))
