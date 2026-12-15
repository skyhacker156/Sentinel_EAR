"""TRX-001-MINI-002: exploratory information decomposition for World B (NOT verification).

World B generator copied unchanged from trx001_mini/mini.py (sha256 0426ef0f...) except that the
generator's own K (matched-history sum), u_day (hidden daily factor) and I (planted impairment)
are logged per pair. BOS, fold 0, ratified EFF-C fit (bounded dual LAD, highs-ipm, default
crossover). Three fresh isolated development seeds. Design fixed in PLAN.md before execution.

Usage:  python mini002.py            -> supervisor
        python mini002.py child k     -> one seed
"""
import os, sys, time, json, hashlib, subprocess, platform
from pathlib import Path

BUDGET = 1200
CAP = 6_000_000_000
EXCLUDED = {(1, 1), (3, 10), (11, 3), (12, 31)}
NOISE_FLOOR = 56 / 15   # E|eps| for eps uniform on {-7..7}: analytic irreducible MAE (ignoring the 120 cap)

# Model ladder. Spline df: R 5; B, A, D, C1, H, G, UK, I 4. FE (carrier x hour, weekday, month) in all but ORACLE_FORM.
MODELS = {
    'S':       ('R', 'D', 'C1'),
    'S_H':     ('R', 'D', 'C1', 'H'),
    'S_G':     ('R', 'D', 'C1', 'G'),
    'S_I':     ('R', 'D', 'C1', 'I'),
    'SBA':     ('R', 'B', 'A', 'D', 'C1'),
    'SBA_H':   ('R', 'B', 'A', 'D', 'C1', 'H'),
    'SBA_G':   ('R', 'B', 'A', 'D', 'C1', 'G'),
    'SBA_HG':  ('R', 'B', 'A', 'D', 'C1', 'H', 'G'),
    'SBA_UK':  ('R', 'B', 'A', 'D', 'C1', 'UK'),
    'SBA_I':   ('R', 'B', 'A', 'D', 'C1', 'I'),
    'SBA_GI':  ('R', 'B', 'A', 'D', 'C1', 'G', 'I'),
    'ORACLE_FORM': None,   # intercept + min(85,3B) + floor((46-R)/4) + I, no splines, no FE
}
# Paired comparisons: (name, smaller/reference model, larger/alternative model). Delta = MAE(first) - MAE(second).
COMPARISONS = [
    ('existing_H_given_state',      'SBA',    'SBA_H'),
    ('matched_G_given_state',       'SBA',    'SBA_G'),
    ('oracle_I_given_state',        'SBA',    'SBA_I'),
    ('mismatch_H_to_G',             'SBA_H',  'SBA_G'),
    ('G_beyond_H',                  'SBA_H',  'SBA_HG'),
    ('daily_factor_G_to_UK',        'SBA_G',  'SBA_UK'),
    ('floor_cap_UK_to_I',           'SBA_UK', 'SBA_I'),
    ('G_beyond_I',                  'SBA_I',  'SBA_GI'),
    ('misspec_I_to_oracle_form',    'SBA_I',  'ORACLE_FORM'),
    ('existing_H_no_state',         'S',      'S_H'),
    ('matched_G_no_state',          'S',      'S_G'),
    ('oracle_I_no_state',           'S',      'S_I'),
    ('state_BA_given_S',            'S',      'SBA'),
    ('state_BA_given_S_and_I',      'S_I',    'SBA_I'),
]


def derived(label):
    return int.from_bytes(hashlib.sha256(label.encode()).digest()[:16], 'little')


def seed_of(k):
    return derived(f'TRX-001-MINI-002|world|B|{k}')


def save(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, sort_keys=True) + '\n', encoding='utf8')


def child(k):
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
    versions = dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__, highs=highs)
    assert (np.__version__, scipy.__version__, highs) == ('2.3.5', '1.17.0', '1.8.0')
    SEED = seed_of(k)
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

    host, place, pairs, labels, gen = [], [], [], {}, {}
    prev = []
    for di, day in enumerate(days):
        base = minute(day, 'America/New_York')
        west = minute(day, 'America/Phoenix')
        u_day = float(impair.choice([0.5, 1.0, 1.5]))           # World B: hidden = True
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
                gen[key] = (kk, u_day * kk / 100, imp)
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
    x['G'] = np.array([gen[p[0]][0] for p in pairs], dtype='<f8')      # matched decay 180, same window
    x['UK'] = np.array([gen[p[0]][1] for p in pairs], dtype='<f8')     # u_day * K / 100 (oracle, pre floor/cap)
    x['I'] = np.array([gen[p[0]][2] for p in pairs], dtype='<f8')      # planted impairment (oracle)
    tr = x['week'] % 4 != 0
    build_s = time.monotonic() - start
    yt, ye = y[tr].astype(float), y[~tr].astype(float)
    dfs = dict(R=5, B=4, A=4, D=4, C1=4, H=4, G=4, UK=4, I=4)
    cells = np.array([f'C{c:02}|{h:02}' for c, h in zip(x['carrier'], x['hour'])])
    out = dict(k=k, seed=str(SEED), versions=versions, build_s=build_s, n_train=int(tr.sum()),
               n_test=int((~tr).sum()), models={},
               generator=dict(I_mean_test=float(x['I'][~tr].mean()), I_sd_test=float(x['I'][~tr].std()),
                              I_share_pos_test=float((x['I'][~tr] > 0).mean()),
                              corr_test=dict(H_G=float(np.corrcoef(x['H'][~tr], x['G'][~tr])[0, 1]),
                                             G_I=float(np.corrcoef(x['G'][~tr], x['I'][~tr])[0, 1]),
                                             B_I=float(np.corrcoef(x['B'][~tr], x['I'][~tr])[0, 1]),
                                             H_I=float(np.corrcoef(x['H'][~tr], x['I'][~tr])[0, 1]))),
               noise_floor_analytic=NOISE_FLOOR)
    errs = {}
    for model, feats in MODELS.items():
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
        if feats is None:
            add('min85_3B', np.minimum(85, 3 * x['B']))
            add('floor_46mR_4', (46 - x['R']) // 4)
            add('I', x['I'])
        else:
            for name in feats:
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
                                    lp_objective=float(-res.fun), objective=float(np.abs(yt - X @ beta).sum()),
                                    mae=float(e.mean()), knots=knots_out,
                                    pred_sha256=hashlib.sha256(pred.tobytes()).hexdigest(),
                                    oracle_form_beta=([float(b) for b in beta] if feats is None else None))
    out['peak_rss_bytes'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    out['child_s'] = time.monotonic() - start
    np.savez(f'err_B{k}.npz', day=x['day'][~tr], **errs)
    save(f'seed_B{k}.json', out)


def bootstrap(day, diff, label, reps=2000):
    import numpy as np
    days = np.unique(day)
    pos = np.searchsorted(days, day)
    sums = np.bincount(pos, weights=diff, minlength=len(days))
    cnts = np.bincount(pos, minlength=len(days)).astype(float)
    n = len(days)
    rng = np.random.Generator(np.random.PCG64(derived('TRX-001-MINI-002|boot|' + label)))
    stats = np.empty(reps)
    for r in range(reps):
        idx = np.empty(n, dtype=np.int64)
        idx[0] = rng.integers(0, n)
        for j in range(1, n):
            idx[j] = rng.integers(0, n) if rng.random() < 1 / 7 else (idx[j - 1] + 1) % n
        stats[r] = sums[idx].sum() / cnts[idx].sum()
    lo, hi = np.percentile(stats, [2.5, 97.5], method='linear')
    return float(lo), float(hi), int(n)


def analyse(done):
    import numpy as np
    rows = []
    for k in done:
        info = json.loads(Path(f'seed_B{k}.json').read_text())
        z = np.load(f'err_B{k}.npz')
        for name, a, b in COMPARISONS:
            diff = z[a] - z[b]
            lo, hi, nd = bootstrap(z['day'], diff, f'{k}|{name}')
            rows.append(dict(seed_index=k, comparison=name, first=a, second=b, delta=float(diff.mean()),
                             ci_low=lo, ci_high=hi, test_days=nd,
                             mae_first=info['models'][a]['mae'], mae_second=info['models'][b]['mae']))
    agg = {}
    for name, a, b in COMPARISONS:
        d = [r['delta'] for r in rows if r['comparison'] == name]
        if d:
            agg[name] = dict(n=len(d), mean=sum(d) / len(d), min=min(d), max=max(d),
                             same_sign=all(v > 0 for v in d) or all(v < 0 for v in d))
    return rows, agg


def run():
    import psutil, resource
    t0 = time.monotonic()
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', PYTHONHASHSEED='0')
    Path('run').mkdir()
    os.chdir('run')
    ledger, done, hold = [], [], None
    for k in (1, 2, 3):
        tic = time.monotonic()
        cap = min(CAP, psutil.virtual_memory().available - 1_500_000_000)
        proc = subprocess.Popen([sys.executable, os.path.abspath(__file__), 'child', str(k)], env=env,
                                preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (cap, cap)))
        ps, peak, why = psutil.Process(proc.pid), 0, None
        while proc.poll() is None:
            try: peak = max(peak, ps.memory_info().rss)
            except psutil.NoSuchProcess: break
            if time.monotonic() - t0 >= BUDGET: why = 'aggregate budget'
            if why: proc.kill(); break
            time.sleep(.1)
        rc = proc.wait()
        rec = dict(k=k, exit=rc, wall=time.monotonic() - tic, elapsed=time.monotonic() - t0,
                   sampled_peak=peak, guard=why)
        ledger.append(rec); save('ledger.json', ledger); print(rec, flush=True)
        if rc or why:
            hold = why or f'child exit {rc}'
            break
        done.append(k)
    rows, agg = analyse(done)
    save('summary.json', dict(status='HOLD: ' + hold if hold else 'COMPLETE', budget_s=BUDGET,
                              aggregate_s=time.monotonic() - t0, completed=[f'B{k}' for k in done],
                              noise_floor_analytic=NOISE_FLOOR, results=rows, aggregate=agg))
    print(json.dumps(agg, indent=1))


if __name__ == '__main__':
    if len(sys.argv) == 1: run()
    elif sys.argv[1] == 'child': child(int(sys.argv[2]))
