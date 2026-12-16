"""TRX-001-MINI-009-I: persistence-transfer experiment (implementation candidate; NOT executed on experimental seeds).

Design: trx001_mini009/PLAN.md @ 51c8c48e1ad769687d00de15226289dd0782c463 (verified 20e9ba1a378c46bcb09dec778d72de2104da2ca9).
Train the complete pipeline (stage-1 outer model, SBA_H, RH15@nat) at P120, freeze it as bytes, and score it on P480 (primary),
P60 and P240 destination fold-0 rows with no destination fitting. Matched destination pipelines are separate references.

Inherited verbatim from the pinned trx001_mini008/mini008.py (sha256 checked, source text extracted at run time, not copied):
  generator block, design/fit_predict, stage-1 cross-fitting, RH construction (reference path only), u_path, derived, label, bootstrap.
Native code (this file): fit_transform/apply split with serialised frozen transforms, transfer scoring, controls, statistics.

Commands (nothing here runs an experiment unless `run` is given the pin of this very file):
  python mini009.py plan                       print schedule and pins, no computation
  python mini009.py run --authorize SHA256     supervisor (serial worlds, 1,200 s cap).  REFUSES without the matching pin.
  python mini009.py child P k [--anchor SHA]   one world-seed (needs MINI009_EXPERIMENT=1 from the supervisor; destinations need the anchor)
  python mini009.py aggregate                  verifies all 12 records against anchors.json, then verdicts (else HOLD, verdicts withheld)
  python mini009.py score-clean FROZEN NPZ OUT --expect SHA [--shift]   clean-process scorer (digest comes from the supervisor anchor)
"""
import os, sys, time, json, hashlib, subprocess, platform, importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
M8_PATH = HERE.parent / 'trx001_mini008' / 'mini008.py'
M8_SHA256 = '72e15914fa2d082202ce5c6db6775997336a2fc14ed08043f9c45c5305a3c002'
PLAN_COMMIT = '51c8c48e1ad769687d00de15226289dd0782c463'
PINS = ('2.3.5', '1.17.0', '1.8.0', '7.2.2')            # numpy, scipy, HiGHS, psutil
PY_PIN = '3.12.16'                                       # intended CPython: the MINI-008 lock, and the runtime of the Codex verification
BUDGET, CHILD_DEADLINE, KILL_AT = 1200, 1080, 1170
CAP = 3_200_000_000
SOLVER_GAP_TOL = 1e-9                                    # clarification C-1 (MINI-008 max relative objective gap was 1.7e-15)
STATE = ('R', 'B', 'A', 'D', 'C1')
DFS = dict(R=5, B=4, A=4, D=4, C1=4, H=4, RH=4, RH30=4, EST=4, ORC=4)
TAU = 15.0
SOURCE_P = 120
DEST_P = [480, 60, 240]                                  # 480 primary; 60, 240 descriptive secondaries
ORDER = [(p, k) for k in (1, 2, 3) for p in (120, 480, 60, 240)]
EXP_LABEL = 'TRX-001-MINI-009|world|P|{k}'               # literal "P" shared across worlds (common random numbers)
BOOT_LABEL = 'TRX-001-MINI-009|boot|{k}'
FIX_PREFIX = 'TRX-001-MINI-009-FIXTURE|'


def deadline_remaining():
    """Seconds left before the supervisor's computation cutoff (absolute wall-clock epoch in MINI009_DEADLINE); None if unset."""
    d = os.environ.get('MINI009_DEADLINE')
    return None if d is None else float(d) - time.time()


class Stop(Exception):
    """A frozen STOP condition. The run halts with HOLD and partial records are preserved."""


# ----------------------------------------------------------------------------------------------------------------------
# pinned MINI-008 inheritance
# ----------------------------------------------------------------------------------------------------------------------
_M8 = {}


def mini008():
    if 'mod' not in _M8:
        data = M8_PATH.read_bytes()
        if hashlib.sha256(data).hexdigest() != M8_SHA256:
            raise Stop('mini008.py differs from the pinned file')
        spec = importlib.util.spec_from_file_location('mini008_pinned', M8_PATH)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _M8['mod'] = mod
        _M8['lines'] = data.decode('utf8').splitlines()
    return _M8['mod']


def _block(first, stop_before=None, last=None):
    mini008()
    lines = _M8['lines']
    i = [n for n, s in enumerate(lines) if s.startswith(first)]
    assert len(i) == 1, (first, i)
    if last is not None:
        j = [n for n, s in enumerate(lines) if s.startswith(last)]
        assert len(j) == 1, (last, j)
        j = j[0] + 1
    else:
        j = [n for n, s in enumerate(lines) if s.startswith(stop_before)]
        assert len(j) == 1, (stop_before, j)
        j = j[0]
    return lines[i[0]:j]


def _compile_gen():
    body = '\n'.join(_block('    days = [datetime(2024', last='    g_arr = s_arr + y'))
    ret = ("\n    return dict(pairs=pairs, labels=labels, gen=gen, x=x, y=y, t_arr=t_arr, u_arr=u_arr, s_arr=s_arr, "
           "since=since, seg0=seg0, nxt=nxt, g_arr=g_arr)\n")
    src = ('def _gen(world, SEED, hidden, np, ZoneInfo, datetime, timedelta, exp, median, bisect_left, u_path, EXCLUDED):\n'
           + body + ret)
    ns = {}
    exec(compile(src, 'mini008_generator_block', 'exec'), ns)
    return ns['_gen']


def _compile_ref():
    body = '\n'.join(_block('    cells = np.array([', stop_before='    A = {d: avail(d)'))
    ret = ("\n    return dict(cells=cells, dfs=dfs, design=design, fit_predict=fit_predict, stage1=stage1, yhat=yhat, "
           "resid=resid, rh_feat=rh_feat, avail=avail)\n")
    src = ('def _ref(x, y, fold, tr, t_arr, g_arr, STATE, np, sp, Counter, linprog, time):\n' + body + ret)
    ns = {}
    exec(compile(src, 'mini008_reference_block', 'exec'), ns)
    return ns['_ref']


# ----------------------------------------------------------------------------------------------------------------------
# environment
# ----------------------------------------------------------------------------------------------------------------------
def versions():
    import numpy as np, scipy
    from scipy.optimize._highspy import _core
    highs = '.'.join(str(getattr(_core, 'HIGHS_VERSION_' + x)) for x in ('MAJOR', 'MINOR', 'PATCH'))
    try:
        import psutil; ps = psutil.__version__
    except ImportError:
        ps = None
    return dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__, highs=highs, psutil=ps)


def require_pins(v=None):
    """Packages AND the CPython runtime must equal the pins (C1: Python was previously unchecked)."""
    v = v or versions()
    if (v['numpy'], v['scipy'], v['highs'], v['psutil']) != PINS or v['python'] != PY_PIN:
        raise Stop(f'environment differs from pins {PINS} / python {PY_PIN}: {v}')
    return v


def derived(label):
    return mini008().derived(label)


def exp_seed(k):
    return derived(EXP_LABEL.format(k=k))


def fixture_seed(tag):
    return derived(FIX_PREFIX + tag)


def check_seed_isolation():
    """Experimental seeds k=1..3 are distinct from each other, from MINI-008's CRN seeds and from every fixture seed used by tests."""
    exp = [exp_seed(k) for k in (1, 2, 3)]
    old = [derived(f'TRX-001-MINI-008|world|P|{k}') for k in (1, 2, 3)]
    fix = [fixture_seed(t) for t in ('fxa', 'fxb', 'fxc', 'fxd', 'fxe', 'fxf')]
    assert len(set(exp)) == 3 and not set(exp) & set(old) and not set(exp) & set(fix) and not set(old) & set(fix)
    return True


# ----------------------------------------------------------------------------------------------------------------------
# worlds
# ----------------------------------------------------------------------------------------------------------------------
X_NAMES = 'R B A D C1 thin H C1_PHX thin_PHX H_PHX carrier hour weekday month week day'.split()
FLOAT_FEATURES = ('C1', 'H', 'C1_PHX', 'H_PHX')


class World:
    """Post-construction feature matrix and labels for one persistence world (the object the leakage challenge perturbs)."""

    def __init__(self, P, tag, keys, x, y, t, g, u):
        import numpy as np
        self.P, self.tag, self.keys = P, tag, list(keys)
        self.x, self.y, self.t, self.g, self.u = x, np.asarray(y), np.asarray(t), np.asarray(g), np.asarray(u, dtype=float)
        self.fold = x['week'] % 4
        self.tr, self.te = self.fold != 0, self.fold == 0
        self.cells = np.array([f'C{c:02}|{h:02}' for c, h in zip(x['carrier'], x['hour'])])
        self.day = x['day']
        self.keyhash = hashlib.sha256('\n'.join(self.keys).encode()).hexdigest()
        self.te_keyhash = hashlib.sha256('\n'.join(k for k, m in zip(self.keys, self.te) if m).encode()).hexdigest()
        assert len(set(self.keys)) == len(self.keys)

    def inputs(self, rows):
        h = hashlib.sha256()
        for name in sorted(self.x):
            h.update(name.encode()); h.update(self.x[name][rows].tobytes())
        for name in ('y', 't', 'g'):
            h.update(name.encode()); h.update(getattr(self, name)[rows].tobytes())
        h.update('\n'.join(k for k, m in zip(self.keys, rows) if m).encode())
        return h.hexdigest()


def build_world_from_seed(P, SEED, tag):
    """Real MINI-008 generator (extracted text) on an arbitrary base seed. Experimental seeds only via exp_world()."""
    import numpy as np
    from zoneinfo import ZoneInfo
    from datetime import datetime, timedelta
    from math import exp
    from statistics import median
    from bisect import bisect_left
    m8 = mini008()
    r = _compile_gen()(f'P{P}', SEED, True, np, ZoneInfo, datetime, timedelta, exp, median, bisect_left, m8.u_path, m8.EXCLUDED)
    keys = [p[0] for p in r['pairs']]
    return World(P, tag, keys, r['x'], r['y'], r['t_arr'], r['g_arr'], r['u_arr'])


def exp_world(P, k):
    if os.environ.get('MINI009_EXPERIMENT') != '1':
        raise Stop('experimental seeds are consumed only by an authorized supervisor run')
    check_seed_isolation()
    return build_world_from_seed(P, exp_seed(k), f'P{P}|k{k}')


def fixture_world(P, tag, n_days=366, per_day=32, stride=1):
    """Small synthetic control fixture with the same schema and mechanism family (not an experimental seed).
    Common random numbers across P for a given tag: schedule, noise and the standard dwell draws are shared."""
    import numpy as np
    from datetime import datetime, timedelta
    from math import exp
    from statistics import median
    m8 = mini008()
    if not tag.startswith('fx'):
        raise Stop('fixture tags must start with fx')
    seeds = np.random.SeedSequence(fixture_seed(tag)).spawn(3)
    sched, noise, impair = [np.random.Generator(np.random.PCG64(s)) for s in seeds]
    rows = []
    for di in range(n_days):
        day = datetime(2024, 1, 1) + timedelta(days=stride * di)
        base = stride * di * 1440
        ufun, changes = m8.u_path(f'P{P}', impair)
        turns = []
        for j in range(per_day):
            nominal = 300 + (j * 1040) // per_day
            m = nominal + int(sched.integers(0, 4))
            r = int(sched.integers(2, 46))
            turns.append((base + m - r, j, base + m, r, nominal // 60, int(noise.integers(-7, 8))))
        events = []
        for t, j, s, r, hour, nz in sorted(turns):
            b = sum(a < t <= g for a, g in events)
            kk = sum(max(0, g - a - 15) * exp(-(t - g) / 180) for a, g in events if t - 360 <= g <= t - 61)
            imp = min(20, int(ufun(t - base) * kk / 12))
            y = min(120, 7 + min(85, 3 * b) + (46 - r) // 4 + nz + imp)
            ages = [t - a for a, g in events if g >= t and 1 <= t - a <= 120]
            recent = [g - a for a, g in events if g < t and g >= t - 60]
            h = sum(max(0, g - a - 15) * exp((g - t) / 120) for a, g in events if g < t and t - 360 <= g < t - 60)
            c1 = median(recent) if len(recent) >= 3 else 0
            u_now = ufun(t - base)
            key = f'FX|{tag}|{day.date()}|C{j % 4:02}|{j:03}|{hour:02}'
            rows.append(dict(key=key, t=t, s=s, y=y, R=r, B=len(ages), A=sum(ages), D=sum(t <= a < t + 60 for a, g in events) + int(0 <= r <= 59),
                             C1=float(c1), thin=int(len(recent) < 3), H=float(h), carrier=j % 4, hour=hour, weekday=day.isoweekday(),
                             month=day.month, week=day.isocalendar().week, day=di, u=u_now))
            events.append((s, s + y))
    rows.sort(key=lambda r: r['key'])
    x = {}
    for n in ('R', 'B', 'A', 'D', 'thin', 'carrier', 'hour', 'weekday', 'month', 'week', 'day'):
        x[n] = np.array([r[n] for r in rows], dtype='<i8')
    for n in ('C1', 'H'):
        x[n] = np.array([r[n] for r in rows], dtype='<f8')
    y = np.array([r['y'] for r in rows], dtype='<i8')
    t = np.array([r['t'] for r in rows], dtype='<i8')
    g = np.array([r['s'] + r['y'] for r in rows], dtype='<i8')
    return World(P, f'{tag}|P{P}', [r['key'] for r in rows], x, y, t, g, [r['u'] for r in rows])


# ----------------------------------------------------------------------------------------------------------------------
# native transform / fit / apply  (R1)
# ----------------------------------------------------------------------------------------------------------------------
def _hx(v):
    return float(v).hex()


def _unhx(s):
    import numpy as np
    return np.float64(float.fromhex(s))


def _src(world, rows=None, extra=None):
    """Feature source for a set of rows: x features plus cell labels (plus RH, RH_none when supplied)."""
    s = dict(world.x)
    s['cell'] = world.cells
    if extra:
        s.update(extra)
    if rows is not None:
        s = {k: v[rows] for k, v in s.items()}
    return s


def _spline_value(t, v):
    import numpy as np
    kv, a, b2, k0 = (_unhx(t[n]) for n in ('kv', 'a', 'b2', 'k0'))
    return (np.maximum(v - kv, 0)**3 - np.maximum(v - a, 0)**3 * (b2 - kv) / (b2 - a)
            + np.maximum(v - b2, 0)**3 * (a - kv) / (b2 - a)) / (b2 - k0)**2


def _raw_value(t, src, n):
    import numpy as np
    kind = t['kind']
    if kind == 'intercept':
        return np.ones(n)
    if kind == 'cat':
        return np.asarray(src[t['source']] == t['level'], dtype=float)
    v = np.asarray(src[t['feature']], dtype=float)
    return _spline_value(t, v) if kind == 'spline' else v


def term_column(t, src, n):
    v = _raw_value(t, src, n)
    if t['scale']:
        v = (v - _unhx(t['mean'])) / _unhx(t['sd'])
    return v


def _nrows(src):
    return len(next(iter(src.values())))


def fit_transform(src, y, feats, fit_rows):
    """Learn every transform from `fit_rows` only. Mirrors MINI-008 design() term by term (verified bytewise against it)."""
    import numpy as np
    from collections import Counter
    n = _nrows(src)
    terms, cats = [], {}

    def add(key, kind, v, scale, **extra):
        v = np.asarray(v, dtype=float)
        t = dict(key=key, kind=kind, scale=bool(scale), included=True, **extra)
        if key != 'intercept':
            a = v[fit_rows]
            if a.min() == a.max():
                t['included'] = False
            elif scale:
                t['mean'], t['sd'] = _hx(a.mean()), _hx(a.std(ddof=0))
        terms.append(t)

    add('intercept', 'intercept', np.ones(n), False)
    for name in feats:
        v = np.asarray(src[name], dtype=float)
        use = fit_rows & (src['thin'] == 0) if name == 'C1' else fit_rows
        if not use.any():
            continue
        df = DFS[name]
        kn = np.unique(np.quantile(v[use], .05 + .90 * np.arange(df + 1) / df, method='linear'))
        add(name, 'lin', v, True, feature=name)
        if len(kn) >= 3:
            a, b2 = kn[-2:]
            for j, kv in enumerate(kn[:-2]):
                t = dict(kind='spline', feature=name, kv=_hx(kv), a=_hx(a), b2=_hx(b2), k0=_hx(kn[0]))
                add(name + ':' + str(j), 'spline', _spline_value(t, v), True, **{k: t[k] for k in ('feature', 'kv', 'a', 'b2', 'k0')})
        if name == 'C1':
            add('thin', 'raw', src['thin'], False, feature='thin')
        if name == 'RH':
            add('RH_none', 'raw', src['RH_none'], False, feature='RH_none')
        if name == 'RH30':
            add('RH30_none', 'raw', src['RH30_none'], False, feature='RH30_none')
    for key in ('cell', 'weekday', 'month'):
        v = src[key]
        freq = Counter(v[fit_rows])
        if key == 'cell':
            assert min(freq.values()) >= 20 and set(v) == set(freq)
        else:
            assert len(freq) == (7 if key == 'weekday' else 12)
        ref = min(freq, key=lambda q: (-freq[q], q))
        levels = [q.item() if hasattr(q, 'item') else q for q in sorted(freq)]
        cats[key] = dict(levels=levels, ref=ref.item() if hasattr(ref, 'item') else ref)
        for q in sorted(freq):
            if q != ref:
                lv = q.item() if hasattr(q, 'item') else q
                add(key + str(q), 'cat', v == q, False, source=key, level=lv)
    kinds = {}
    for name in set(t.get('feature') for t in terms if t.get('feature')):
        kinds[name] = np.asarray(src[name]).dtype.kind
    return dict(feats=list(feats), terms=terms, cats=cats, kinds=kinds,
                columns=[t['key'] for t in terms if t['included']])


def design_matrix(tr, src):
    import numpy as np
    from scipy import sparse as sp
    n = _nrows(src)
    cols = [sp.csr_matrix(term_column(t, src, n)[:, None]) for t in tr['terms'] if t['included']]
    return sp.hstack(cols, format='csr')


def check_apply(tr, src):
    """Schema and category checks for applying frozen transforms to new rows. Any failure is a STOP."""
    import numpy as np
    for t in tr['terms']:
        if not t['included']:
            continue
        if t.get('feature') and t['feature'] not in src:
            raise Stop(f"schema mismatch: missing feature {t['feature']}")
    for name, kind in tr['kinds'].items():
        if name not in src:
            raise Stop(f'schema mismatch: missing {name}')
        if np.asarray(src[name]).dtype.kind != kind:
            raise Stop(f'schema mismatch: dtype kind of {name}')
        if kind == 'f' and not np.isfinite(src[name]).all():
            raise Stop(f'nonfinite input in {name}')
    for key, c in tr['cats'].items():
        if key not in src:
            raise Stop(f'schema mismatch: missing {key}')
        seen = set((q.item() if hasattr(q, 'item') else q) for q in np.unique(src[key]))
        if not seen <= set(c['levels']):
            raise Stop(f'unseen category in {key}: {sorted(seen - set(c["levels"]))[:5]}')


def fit_lad(X, y, fit_rows):
    import numpy as np
    from scipy.optimize import linprog
    p = X.shape[1]
    tic = time.monotonic()
    res = linprog(-y[fit_rows].astype(float), A_eq=X.T.tocsr(), b_eq=np.zeros(p), bounds=(-1, 1), method='highs-ipm')
    fs = time.monotonic() - tic
    if res.status != 0:
        raise Stop(f'solver failure: {res.message}')
    beta = -res.eqlin.marginals
    obj = float(np.abs(y[fit_rows] - X @ beta).sum())
    gap = abs(obj + res.fun) / obj
    if not np.isfinite(beta).all() or gap > SOLVER_GAP_TOL:
        raise Stop(f'solver check failed: gap {gap}')
    return beta, dict(fit_s=fs, nit=int(res.nit), p=int(p), rel_obj_gap=gap)


def fit_model(src, y, feats, fit_rows):
    tr = fit_transform(src, y, feats, fit_rows)
    X = design_matrix(tr, {k: v[fit_rows] for k, v in src.items()})
    beta, info = fit_lad(X, y, fit_rows)
    assert len(beta) == len(tr['columns'])
    return dict(tr=tr, beta=[_hx(b) for b in beta], info=info)


def predict(model, src, rows=None):
    import numpy as np
    s = src if rows is None else {k: v[rows] for k, v in src.items()}
    check_apply(model['tr'], s)
    T = design_matrix(model['tr'], s)
    beta = np.array([float.fromhex(b) for b in model['beta']])
    if T.shape[1] != len(beta):
        raise Stop('schema mismatch: column count')
    return T @ beta


def pred_hash(a):
    import numpy as np
    return hashlib.sha256(np.asarray(a, dtype='<f8').tobytes()).hexdigest()


def rh_feat(t_arr, a, days_all, resid, tau):
    """RH construction, identical text to the MINI-008 closure (day-reset, j != i, a_j <= t_i - 1)."""
    import numpy as np
    RHv = np.zeros(len(resid)); RHn = np.ones(len(resid), dtype='<i8')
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


# ----------------------------------------------------------------------------------------------------------------------
# matched pipeline fit, frozen artefact, transfer scoring
# ----------------------------------------------------------------------------------------------------------------------
def fit_pipeline(w):
    """Matched pipeline on world w: 4 stage-1 fits, SBA_H, RH15@nat (6 fits). Returns fitted objects and own fold-0 predictions."""
    import numpy as np
    src = _src(w)
    yhat = np.full(len(w.y), np.nan)
    stage1, inner_hash = {}, {}
    for f in (1, 2, 3):
        m = fit_model(src, w.y, STATE, w.tr & (w.fold != f))
        yhat[w.fold == f] = predict(m, src, w.fold == f)
        stage1[f'inner_fold{f}'] = m['info']; inner_hash[f] = pred_hash(yhat[w.fold == f])
    s1 = fit_model(src, w.y, STATE, w.tr)
    yhat[w.te] = predict(s1, src, w.te)
    stage1['outer_fold0'] = s1['info']; inner_hash[0] = pred_hash(yhat[w.te])
    resid = w.y - yhat
    if not np.isfinite(resid).all():
        raise Stop('nonfinite stage-1 residual')
    RHv, RHn = rh_feat(w.t, w.g, w.day, resid, TAU)
    sba = fit_model(src, w.y, STATE + ('H',), w.tr)
    srcR = _src(w, extra=dict(RH=RHv, RH_none=RHn))
    rh = fit_model(srcR, w.y, STATE + ('H', 'RH'), w.tr)
    ye = w.y[w.te].astype(float)
    p_sba, p_rh = predict(sba, src, w.te), predict(rh, srcR, w.te)
    avail_tr = w.tr & (RHn == 0)
    centre = float(np.median(RHv[avail_tr]))
    return dict(s1=s1, sba=sba, rh=rh, yhat=yhat, resid=resid, RHv=RHv, RHn=RHn, p_sba=p_sba, p_rh=p_rh, ye=ye,
                sign_centre=centre, stage1=stage1, inner_hash=inner_hash,
                train_rh=dict(mean=float(RHv[avail_tr].mean()), sd=float(RHv[avail_tr].std(ddof=0)), n=int(avail_tr.sum())))


def freeze(fit, source_meta):
    bare = lambda m: dict(tr=m['tr'], beta=m['beta'])        # solver timings are not part of the frozen bytes
    obj = dict(format='TRX-001-MINI-009-FROZEN-1', plan_commit=PLAN_COMMIT, source=source_meta,
               stage1_outer=bare(fit['s1']), sba_h=bare(fit['sba']), rh15nat=bare(fit['rh']), sign_centre=_hx(fit['sign_centre']),
               train_rh={k: (_hx(v) if isinstance(v, float) else v) for k, v in fit['train_rh'].items()},
               tau=TAU, state=list(STATE))
    b = json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()
    return b, hashlib.sha256(b).hexdigest()


def load_frozen(b, expected_sha):
    if hashlib.sha256(b).hexdigest() != expected_sha:
        raise Stop('frozen artefact hash drift')
    return json.loads(b.decode())


def score_frozen(b, expected_sha, dest_src, dest_y, dest_t, dest_g, dest_day):
    """Apply the frozen P120 pipeline to destination fold-0 rows. dest_* arrays are fold-0 rows ONLY.
    Nothing is fitted, recalibrated or re-standardised; destination residuals come from the frozen outer stage-1."""
    import numpy as np
    fz = load_frozen(b, expected_sha)
    yhat = predict(fz['stage1_outer'], dest_src)
    resid = dest_y - yhat
    if not np.isfinite(resid).all():
        raise Stop('nonfinite destination residual')
    RHv, RHn = rh_feat(dest_t, dest_g, dest_day, resid, fz['tau'])
    srcR = dict(dest_src); srcR['RH'], srcR['RH_none'] = RHv, RHn
    p_sba = predict(fz['sba_h'], dest_src)
    p_rh = predict(fz['rh15nat'], srcR)
    for a in (yhat, p_sba, p_rh, RHv):
        if not np.isfinite(a).all():
            raise Stop('nonfinite prediction')
    if hashlib.sha256(json.dumps(fz, sort_keys=True, separators=(',', ':')).encode()).hexdigest() != expected_sha:
        raise Stop('frozen artefact mutated during scoring')
    return dict(yhat=yhat, p_sba=p_sba, p_rh=p_rh, RHv=RHv, RHn=RHn, centre=float.fromhex(fz['sign_centre']), fz=fz)


def score_world_frozen(b, sha, w):
    """Slice destination to fold-0 rows first, then score. Used in-process and by the clean-process scorer."""
    te = w.te
    src = _src(w, te)
    return score_frozen(b, sha, src, w.y[te].astype(float), w.t[te], w.g[te], w.day[te])


# ----------------------------------------------------------------------------------------------------------------------
# controls
# ----------------------------------------------------------------------------------------------------------------------
def shift_training(w):
    """A1: deterministic perturbation of destination TRAINING rows at the post-construction feature-matrix and label level.
    Continuous features: v*1.5+17; integer count features: +9; labels: +13. Keys, folds, categoricals, times and all fold-0 rows
    are untouched, so any change in a frozen prediction can only come from destination training data."""
    import numpy as np
    x = {k: v.copy() for k, v in w.x.items()}
    trn = w.tr
    for name in FLOAT_FEATURES:
        if name in x:
            x[name][trn] = x[name][trn] * 1.5 + 17.0
    for name in ('R', 'B', 'A', 'D'):
        x[name][trn] = x[name][trn] + 9
    y = w.y.copy(); y[trn] = y[trn] + 13
    out = World(w.P, w.tag + '|shifted', w.keys, x, y, w.t, w.g, w.u)
    return out


def prediction_hashes(r):
    return dict(yhat=pred_hash(r['yhat']), p_sba=pred_hash(r['p_sba']), p_rh=pred_hash(r['p_rh']), rh=pred_hash(r['RHv']))


def save_world_npz(w, path):
    import numpy as np
    np.savez(path, keys=np.array(w.keys), y=w.y, t=w.t, g=w.g, u=w.u, P=w.P, tag=w.tag,
             **{'x_' + k: v for k, v in w.x.items()})


def load_world_npz(path):
    import numpy as np
    z = np.load(path)
    x = {k[2:]: z[k] for k in z.files if k.startswith('x_')}
    return World(int(z['P']), str(z['tag']), [str(k) for k in z['keys']], x, z['y'], z['t'], z['g'], z['u'])


def clean_score(frozen_path, npz_path, expected_sha, shift=False):
    """Executed in a fresh interpreter (python -I): no cached fits or arrays from the parent process.
    `expected_sha` comes from the supervisor anchor, never from the bytes under test (B1)."""
    b = Path(frozen_path).read_bytes()
    w = load_world_npz(npz_path)
    if shift:
        w = shift_training(w)
    r = score_world_frozen(b, expected_sha, w)               # load_frozen verifies sha256(b) == expected_sha first
    return dict(train_inputs_sha256=w.inputs(w.tr), te_inputs_sha256=w.inputs(w.te), frozen_sha256=hashlib.sha256(b).hexdigest(),
                expected_sha256=expected_sha, **prediction_hashes(r))


def leakage_challenge(frozen_path, w, workdir, expected_sha):
    """R2(a): destination training rows are perturbed after construction; frozen fold-0 predictions must not move."""
    workdir = Path(workdir); workdir.mkdir(parents=True, exist_ok=True)
    p0 = workdir / 'dest_orig.npz'
    save_world_npz(w, p0)
    ws = shift_training(w)
    # positive control (isolated diagnostic): a training-derived statistic really changes under the perturbation
    import numpy as np
    pos = {}
    for name in ('C1', 'H', 'R'):
        a, b2 = w.x[name][w.tr].astype(float), ws.x[name][ws.tr].astype(float)
        pos[name] = (float(a.mean()), float(b2.mean()))
    changed = [n for n, (a, b2) in pos.items() if a != b2]
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', PYTHONHASHSEED='0')
    outs = []
    for shift in (False, True):
        out = workdir / ('score_shift.json' if shift else 'score_orig.json')
        cmd = [sys.executable, '-I', str(Path(__file__).resolve()), 'score-clean', str(frozen_path), str(p0), str(out),
               '--expect', expected_sha]
        if shift:
            cmd.append('--shift')
        left = deadline_remaining()
        if left is not None and left <= 1:
            raise Stop('computation deadline reached before the clean scorer could start')
        try:
            r = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=600 if left is None else min(600, left))
        except subprocess.TimeoutExpired:
            raise Stop('clean scorer exceeded the computation deadline')
        if r.returncode != 0:
            raise Stop('clean scorer failed: ' + r.stderr[-400:])
        outs.append(json.loads(out.read_text()))
    a, b2 = outs
    res = dict(train_inputs_changed=a['train_inputs_sha256'] != b2['train_inputs_sha256'],
               te_inputs_unchanged=a['te_inputs_sha256'] == b2['te_inputs_sha256'],
               positive_control_statistics_changed=changed, positive_control=pos,
               predictions_identical={k: a[k] == b2[k] for k in ('yhat', 'p_sba', 'p_rh', 'rh')},
               frozen_sha256=a['frozen_sha256'], expected_sha256=expected_sha, orig=a, shifted=b2)
    res['digest_equal'] = a['frozen_sha256'] == expected_sha == b2['frozen_sha256']
    res['passed'] = (res['digest_equal'] and res['train_inputs_changed'] and res['te_inputs_unchanged'] and len(changed) >= 1
                     and all(res['predictions_identical'].values()))
    return res


def run_reference(w):
    """R2(b): original MINI-008 design()/fit_predict()/stage-1 loop/RH closure, extracted verbatim, on the same arrays and folds."""
    import numpy as np
    from scipy import sparse as sp
    from scipy.optimize import linprog
    from collections import Counter
    x = dict(w.x)
    ref = _compile_ref()(x, w.y, w.fold, w.tr, w.t, w.g, STATE, np, sp, Counter, linprog, time)
    assert ref['dfs'] == DFS
    RHv, RHn = ref['rh_feat'](ref['avail']('nat'), TAU)
    x['RH'], x['RH_none'] = RHv, RHn
    p_sba, _ = ref['fit_predict'](STATE + ('H',), w.tr, w.te)
    p_rh, _ = ref['fit_predict'](STATE + ('H', 'RH'), w.tr, w.te)
    return dict(yhat=ref['yhat'], resid=ref['resid'], RHv=RHv, RHn=RHn, p_sba=p_sba, p_rh=p_rh, stage1=ref['stage1'])


def fidelity_check(w, fit):
    ref = run_reference(w)
    import numpy as np
    eq = lambda a, b: np.asarray(a, dtype='<f8').tobytes() == np.asarray(b, dtype='<f8').tobytes()
    res = dict(yhat_all_folds=eq(ref['yhat'], fit['yhat']), RH=eq(ref['RHv'], fit['RHv']), RH_none=bool((ref['RHn'] == fit['RHn']).all()),
               p_sba=eq(ref['p_sba'], fit['p_sba']), p_rh=eq(ref['p_rh'], fit['p_rh']),
               inner_hashes_native=fit['inner_hash'], pred_sha256=dict(p_sba=pred_hash(fit['p_sba']), p_rh=pred_hash(fit['p_rh'])))
    res['passed'] = all(res[k] for k in ('yhat_all_folds', 'RH', 'RH_none', 'p_sba', 'p_rh'))
    return res


def identity_check(w, fit, b, sha):
    """P120: native scoring path vs the transfer path reloaded from frozen bytes: identical predictions and errors."""
    import numpy as np
    r = score_world_frozen(b, sha, w)
    ye = w.y[w.te].astype(float)
    ok = dict(yhat=pred_hash(r['yhat']) == pred_hash(fit['yhat'][w.te]), p_sba=pred_hash(r['p_sba']) == pred_hash(fit['p_sba']),
              p_rh=pred_hash(r['p_rh']) == pred_hash(fit['p_rh']),
              errors=bool(np.array_equal(np.abs(ye - r['p_sba']), np.abs(ye - fit['p_sba']))
                          and np.array_equal(np.abs(ye - r['p_rh']), np.abs(ye - fit['p_rh']))))
    ok['passed'] = all(ok.values())
    return ok


# ----------------------------------------------------------------------------------------------------------------------
# statistics
# ----------------------------------------------------------------------------------------------------------------------
class BootDraws:
    """Stationary day-block bootstrap (mean block 7, 2,000 replicates) with ONE index draw per (k): shared by every contrast
    and every destination (all worlds share ordered test days). Same algorithm as the MINI-008 bootstrap."""

    def __init__(self, day, label, reps=2000):
        import numpy as np
        self.days = np.unique(day)
        self.pos = np.searchsorted(self.days, day)
        self.day_sha = hashlib.sha256(np.asarray(day, dtype='<i8').tobytes()).hexdigest()
        n = len(self.days)
        self.n = n
        rng = np.random.Generator(np.random.PCG64(derived(label)))
        idx = np.empty((reps, n), dtype=np.int64)
        idx[:, 0] = rng.integers(0, n, size=reps)
        for j in range(1, n):
            restart = rng.random(reps) < 1 / 7
            idx[:, j] = np.where(restart, rng.integers(0, n, size=reps), (idx[:, j - 1] + 1) % n)
        self.idx = idx
        self.cnt = np.bincount(self.pos, minlength=n).astype(float)
        self.den = self.cnt[idx].sum(1)

    def ci(self, diff):
        import numpy as np
        sums = np.bincount(self.pos, weights=diff, minlength=self.n)
        stats = sums[self.idx].sum(1) / self.den
        lo, hi = np.percentile(stats, [2.5, 97.5], method='linear')
        return float(lo), float(hi)


def direction(lo, hi):
    return 'benefit' if lo > 0 else 'harm' if hi < 0 else 'unresolved'


def unanimous(labels, n=3):
    """Common conclusion only if all n seeds agree; fewer completed seeds or any disagreement is MIXED."""
    return labels[0] if len(labels) == n and len(set(labels)) == 1 else 'MIXED'


def prediction_verdict(intervals, n=3):
    """intervals: per-seed (lo, hi) already oriented so that positive supports the prediction."""
    if any(hi < 0 for lo, hi in intervals):
        return 'NOT SUPPORTED'
    if len(intervals) == n and all(lo > 0 for lo, hi in intervals):
        return 'SUPPORTED'
    return 'MIXED/UNRESOLVED'


def source_pattern(b120_intervals, b120_points, rhos, n=3):
    if len(b120_intervals) == n and all(lo > 0 for lo, hi in b120_intervals) and all(r < 0 for r in rhos):
        return 'CONFIRMED'
    if len(b120_points) == n and all(p > 0 for p in b120_points) and all(r < 0 for r in rhos):
        return 'WEAK'
    return 'UNCONFIRMED'


def contrasts(errs):
    H_F, R_F, H_M, R_M = (errs[k] for k in ('H_F', 'R_F', 'H_M', 'R_M'))
    B = H_F - R_F
    return dict(B=B, matched_benefit=H_M - R_M, retraining_advantage=R_F - R_M, baseline_shift=H_F - H_M,
                loss_of_observer_benefit=(H_M - R_M) - B)


def analyze_seed(k, per, boot):
    """per: {P: dict(H_F,R_F,H_M,R_M arrays, day, keyhash, te_keyhash)} for P in 120,480,60,240. All rows are paired across worlds."""
    base = per[SOURCE_P]
    for P, d in per.items():
        if d['te_keyhash'] != base['te_keyhash'] or d['day_sha'] != boot.day_sha:
            raise Stop(f'mismatched test keys or days for P{P}')
    out = dict(k=k, destinations={})
    B120 = contrasts(base)['B']
    for P, d in sorted(per.items()):
        c = contrasts(d)
        rec = dict(MAE={n: float(d[n].mean()) for n in ('H_F', 'R_F', 'H_M', 'R_M')}, contrasts={})
        for name, v in c.items():
            lo, hi = boot.ci(v)
            rec['contrasts'][name] = dict(delta=float(v.mean()), ci_low=lo, ci_high=hi, direction=direction(lo, hi),
                                          practical=mini008().label(lo, hi))
        lo, hi = boot.ci(c['B'] - B120)
        rec['contrasts']['B_minus_B120'] = dict(delta=float((c['B'] - B120).mean()), ci_low=lo, ci_high=hi,
                                                direction=direction(lo, hi), practical=mini008().label(lo, hi))
        out['destinations'][P] = rec
    return out


def decisions(seed_results, rho_p120):
    """Cross-seed verdicts per the C1 amendment (all seeds must be present for SUPPORTED)."""
    ks = sorted(seed_results)

    def col(P, name):
        return [(seed_results[k]['destinations'][P]['contrasts'][name]['ci_low'],
                 seed_results[k]['destinations'][P]['contrasts'][name]['ci_high']) for k in ks if P in seed_results[k]['destinations']]

    neg = lambda ivs: [(-hi, -lo) for lo, hi in ivs]
    out = {}
    out['primary_harm_P480 (-B)'] = prediction_verdict(neg(col(480, 'B')))
    out['matching_observer_benefit_P480 (loss_of_observer_benefit)'] = prediction_verdict(col(480, 'loss_of_observer_benefit'))
    for P in (60, 240):
        out[f'descriptive_P{P} (B120 - B)'] = prediction_verdict(neg(col(P, 'B_minus_B120')))
    for P in (120, 480, 60, 240):
        dirs = [seed_results[k]['destinations'][P]['contrasts']['B']['direction'] for k in ks if P in seed_results[k]['destinations']]
        prac = [seed_results[k]['destinations'][P]['contrasts']['B']['practical'] for k in ks if P in seed_results[k]['destinations']]
        out[f'B_direction_P{P}'] = unanimous(dirs) if dirs else 'NONE'
        out[f'B_practical_P{P}'] = unanimous(prac) if prac else 'NONE'
    pts = [seed_results[k]['destinations'][120]['contrasts']['B']['delta'] for k in ks if 120 in seed_results[k]['destinations']]
    out['source_pattern_P120'] = source_pattern(col(120, 'B'), pts, rho_p120)
    return out


def diagnostics(RHv, RHn, u, centre):
    from scipy.stats import spearmanr
    import numpy as np
    avail = RHn == 0
    sgn = (RHv - centre) * (u - 1.0)
    inv = avail & (sgn < 0)
    return dict(frac_inverted=float(inv.sum() / max(1, avail.sum())), frac_rh_unavailable=float(1 - avail.mean()),
                rho_RH_u=float(spearmanr(RHv[avail], u[avail]).statistic), rh_mean=float(RHv[avail].mean()),
                rh_sd_pop=float(RHv[avail].std(ddof=0)), n_available=int(avail.sum()))


def frozen_rh_coefficients(fz):
    m = fz['rh15nat']
    cols = m['tr']['columns']
    coef = {c: b for c, b in zip(cols, m['beta']) if c.startswith('RH')}
    return dict(coefficients={c: float.fromhex(b) for c, b in coef.items()},
                excluded=[t['key'] for t in m['tr']['terms'] if not t['included']])


# ----------------------------------------------------------------------------------------------------------------------
# per-world processing (shared by child and fixture tests)
# ----------------------------------------------------------------------------------------------------------------------
def process_world(w, P, k, workdir, anchor_sha=None, do_fidelity=None, do_challenge=None):
    """Matched fit, transfer scoring, mandatory controls for one (P, k). P120 must be processed first (freezes the source)."""
    import numpy as np
    workdir = Path(workdir); workdir.mkdir(parents=True, exist_ok=True)
    tic = time.monotonic()
    fp = workdir / f'frozen_P120_k{k}.json'
    if P != SOURCE_P:                                      # source must exist, match the supervisor anchor and share keys BEFORE any destination work
        if anchor_sha is None:
            raise Stop('destination requires the supervisor-held P120 digest (anchor)')
        if not fp.is_file():
            raise Stop('P120 must be fitted and frozen first for this k')
        if hashlib.sha256(fp.read_bytes()).hexdigest() != anchor_sha:
            raise Stop('frozen P120 file differs from the supervisor anchor digest')
        src_meta = json.loads(fp.read_bytes().decode())['source']
        if src_meta['te_keyhash'] != w.te_keyhash or src_meta['keyhash'] != w.keyhash:
            raise Stop(f'mismatched pair keys between P120 and P{P}')
    fit = fit_pipeline(w)
    rec = dict(P=P, k=k, tag=w.tag, keyhash=w.keyhash, te_keyhash=w.te_keyhash, n_train=int(w.tr.sum()), n_test=int(w.te.sum()),
               stage1=fit['stage1'], inner_hash=fit['inner_hash'], matched_pred_sha256=dict(p_sba=pred_hash(fit['p_sba']), p_rh=pred_hash(fit['p_rh'])),
               versions=versions())
    if P == SOURCE_P:
        b, sha = freeze(fit, dict(P=P, k=k, tag=w.tag, keyhash=w.keyhash, te_keyhash=w.te_keyhash))
        fp.write_bytes(b); rec['frozen_sha256'] = sha
        if hashlib.sha256(fp.read_bytes()).hexdigest() != sha:
            raise Stop('frozen P120 file does not read back to its digest')
        rec['identity_control'] = identity_check(w, fit, b, sha)
    else:
        b = fp.read_bytes(); sha = anchor_sha
        rec['anchor_sha256'] = anchor_sha; rec['frozen_digest_verified'] = hashlib.sha256(b).hexdigest() == anchor_sha
    r = score_world_frozen(b, sha, w)
    ye = fit['ye']
    errs = dict(H_F=np.abs(ye - r['p_sba']), R_F=np.abs(ye - r['p_rh']), H_M=np.abs(ye - fit['p_sba']), R_M=np.abs(ye - fit['p_rh']))
    for n, v in errs.items():
        if not np.isfinite(v).all() or len(v) != int(w.te.sum()):
            raise Stop(f'nonfinite or missing errors {n}')
    fz = json.loads(b.decode())
    centre = float.fromhex(fz['sign_centre'])
    ute = w.u[w.te]
    rec['frozen_pred_sha256'] = dict(p_sba=pred_hash(r['p_sba']), p_rh=pred_hash(r['p_rh']))
    rec['diagnostics'] = dict(
        frozen=diagnostics(r['RHv'], r['RHn'], ute, centre),
        matched=diagnostics(fit['RHv'][w.te], fit['RHn'][w.te], ute, fit['sign_centre']),
        source_train_RH=fz['train_rh'], matched_train_RH=fit['train_rh'],
        frozen_RH_model=frozen_rh_coefficients(fz), sign_centre_frozen_P120_train_median=centre)
    do_fidelity = P in (SOURCE_P, 480) if do_fidelity is None else do_fidelity
    do_challenge = P == 480 if do_challenge is None else do_challenge
    if do_fidelity:
        rec['fidelity_vs_mini008'] = fidelity_check(w, fit)
        if not rec['fidelity_vs_mini008']['passed']:
            raise Stop('refactor fidelity check failed')
    if do_challenge:
        rec['leakage_challenge'] = leakage_challenge(fp, w, workdir / f'challenge_P{P}_k{k}', sha)
        if not rec['leakage_challenge']['passed']:
            raise Stop('leakage challenge failed')
    if P == SOURCE_P and not rec['identity_control']['passed']:
        raise Stop('P120 native/transfer identity failed')
    rec['wall_s'] = time.monotonic() - tic
    arrays = dict(errs, day=w.day[w.te], u=ute)
    return rec, arrays


# ----------------------------------------------------------------------------------------------------------------------
# experiment orchestration (supervisor / child / aggregate) -- not executed in this implementation phase
# ----------------------------------------------------------------------------------------------------------------------
def child(P, k, provider=None, workdir='.', pins=True, anchor=None):
    """One world-seed. `provider(P, k)` defaults to the experimental generator (gated); tests inject fixture worlds."""
    import numpy as np, resource
    if pins:
        require_pins()
    start = time.monotonic()
    w = (provider or exp_world)(P, k)
    build_s = time.monotonic() - start
    wd = Path(workdir); wd.mkdir(parents=True, exist_ok=True)
    rec, arr = process_world(w, P, k, wd, anchor_sha=anchor)
    rec['build_s'] = build_s
    rec['peak_rss_bytes'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    z = wd / f'errs_P{P}_k{k}.npz'
    np.savez(z, te_keyhash=np.array(w.te_keyhash), keyhash=np.array(w.keyhash), **arr)
    rec['errs_npz_sha256'] = hashlib.sha256(z.read_bytes()).hexdigest()
    (wd / f'world_P{P}_k{k}.json').write_text(json.dumps(rec, indent=2, sort_keys=True) + '\n')


def verify_evidence(wd, anchors, enforce_pins=True):
    """B2: every one of the 12 world records must exist and verify before any verdict. Returns (problems, per_seed_data)."""
    import numpy as np
    wd = Path(wd)
    problems, data = [], {}
    for k in (1, 2, 3):
        anchor = (anchors or {}).get(str(k))
        if not anchor:
            problems.append(f'k{k}: no supervisor anchor digest')
        per, recs = {}, {}
        for P in (120, 480, 60, 240):
            tag = f'P{P}k{k}'
            f, z = wd / f'world_P{P}_k{k}.json', wd / f'errs_P{P}_k{k}.npz'
            if not f.is_file() or not z.is_file():
                problems.append(f'{tag}: missing record or error arrays'); continue
            try:
                rec = json.loads(f.read_text())
                if hashlib.sha256(z.read_bytes()).hexdigest() != rec.get('errs_npz_sha256'):
                    problems.append(f'{tag}: error-array checksum mismatch'); continue
                a = np.load(z)
                arr = {n: a[n] for n in ('H_F', 'R_F', 'H_M', 'R_M', 'day')}
                kh, tk = str(a['keyhash']), str(a['te_keyhash'])
            except Exception as e:
                problems.append(f'{tag}: unreadable evidence ({e!r})'); continue
            bad = []
            if rec.get('P') != P or rec.get('k') != k:
                bad.append('identity fields')
            if (rec.get('keyhash'), rec.get('te_keyhash')) != (kh, tk):
                bad.append('key hashes differ between record and arrays')
            n = rec.get('n_test')
            if any(len(v) != n for v in arr.values()):
                bad.append('array length')
            if not all(np.isfinite(arr[n_]).all() for n_ in ('H_F', 'R_F', 'H_M', 'R_M')):
                bad.append('nonfinite errors')
            if enforce_pins:
                v = rec.get('versions') or {}
                try:
                    require_pins(v)
                except Stop:
                    bad.append('environment pins')
            if anchor:
                if P == SOURCE_P and rec.get('frozen_sha256') != anchor:
                    bad.append('source digest differs from supervisor anchor')
                if P != SOURCE_P and not (rec.get('anchor_sha256') == anchor and rec.get('frozen_digest_verified') is True):
                    bad.append('destination did not verify the anchor digest')
            if P == SOURCE_P:
                if not (rec.get('identity_control') or {}).get('passed'):
                    bad.append('identity control')
                if not (np.array_equal(arr['H_F'], arr['H_M']) and np.array_equal(arr['R_F'], arr['R_M'])):
                    bad.append('P120 frozen != matched')
            if P in (SOURCE_P, 480) and not (rec.get('fidelity_vs_mini008') or {}).get('passed'):
                bad.append('fidelity control')
            if P == 480:
                c = rec.get('leakage_challenge') or {}
                if not (c.get('passed') and c.get('digest_equal') and c.get('expected_sha256') == anchor):
                    bad.append('leakage challenge')
            if bad:
                problems.append(f'{tag}: ' + '; '.join(bad)); continue
            per[P] = dict(arr, te_keyhash=tk, keyhash=kh,
                          day_sha=hashlib.sha256(np.asarray(arr['day'], dtype='<i8').tobytes()).hexdigest(), diag=rec['diagnostics'])
            recs[P] = rec
        if len(per) == 4:
            for P in (480, 60, 240):
                if per[P]['keyhash'] != per[120]['keyhash'] or per[P]['te_keyhash'] != per[120]['te_keyhash'] \
                        or not np.array_equal(per[P]['day'], per[120]['day']):
                    problems.append(f'P{P}k{k}: pair keys or ordered days differ from P120')
        if len(per) == 4 and not any(p.startswith(f'P') and p.split(':')[0].endswith(f'k{k}') for p in problems):
            data[k] = per
    return problems, data


def aggregate(workdir='.', anchors=None, enforce_pins=True):
    """Verdicts only when all 12 records verify (B2). Otherwise HOLD: partial diagnostics for verified seeds, verdicts withheld."""
    wd = Path(workdir)
    if anchors is None:
        f = wd / 'anchors.json'
        anchors = json.loads(f.read_text()) if f.is_file() else {}
    problems, data = verify_evidence(wd, anchors, enforce_pins)
    seed_results, rhos = {}, []
    for k, per in sorted(data.items()):
        boot = BootDraws(per[SOURCE_P]['day'], BOOT_LABEL.format(k=k))
        res = analyze_seed(k, per, boot)
        res['diagnostics'] = {P: d['diag'] for P, d in per.items()}
        seed_results[k] = res
        rhos.append(per[SOURCE_P]['diag']['frozen']['rho_RH_u'])
    complete = not problems and len(seed_results) == 3
    out = dict(status='COMPLETE' if complete else 'HOLD', problems=problems, verified_seeds=sorted(seed_results),
               decisions=decisions(seed_results, rhos) if complete else 'WITHHELD: incomplete or unverified evidence',
               note='verdicts require all 12 verified records and controls; no safety inference from equivalence')
    key = 'seed_results' if complete else 'partial_seed_results_NOT_FOR_VERDICTS'
    out[key] = {str(k): v for k, v in seed_results.items()}
    (wd / 'aggregate.json').write_text(json.dumps(out, indent=2, sort_keys=True) + '\n')
    return out


def plan():
    print(json.dumps(dict(plan_commit=PLAN_COMMIT, order=[f'P{p}|k{k}' for p, k in ORDER], pins=PINS, python=PY_PIN, budget_s=BUDGET,
                          child_deadline_s=CHILD_DEADLINE, kill_at_s=KILL_AT, fits_per_world=6,
                          planned_fits=12 * 6 + 6 * 6, concurrency=1, solver_threads=1,
                          mini008_sha256=M8_SHA256, self_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()), indent=2))


def _kill_group(p):
    import signal
    try:
        os.killpg(p.pid, signal.SIGKILL)       # the child leads its own session, so this reaches every descendant
    except (ProcessLookupError, PermissionError):
        pass
    try:
        p.wait(timeout=5)
    except Exception:
        pass


def supervise(order, child_argv, aggregate_argv, cwd, limits=(BUDGET, CHILD_DEADLINE, KILL_AT), mem_cap=None, env=None, poll=.05,
              anchor_of=None, clock=time.monotonic):
    """Serial supervisor. Every child and the aggregator run in their own session; at `kill_at` the whole group is killed (children,
    clean scorers and anything else they spawned). Aggregation is bounded by the same cutoff; the last (budget - kill_at) seconds
    only persist the summary. No retries or replacements. Returns the summary dict (also written to summary.json)."""
    import resource
    budget, child_deadline, kill_at = limits
    cwd = Path(cwd); cwd.mkdir(parents=True, exist_ok=True)
    t0 = clock(); t0_wall = time.time()
    env = dict(os.environ if env is None else env, MINI009_DEADLINE=str(t0_wall + kill_at))

    def launch(argv):
        def pre():
            os.setsid()
            if mem_cap:
                resource.setrlimit(resource.RLIMIT_AS, (mem_cap, mem_cap))
        return subprocess.Popen(argv, env=env, cwd=cwd, preexec_fn=pre)

    def wait(p):
        while p.poll() is None:
            if clock() - t0 >= kill_at:
                _kill_group(p); return 'computation cutoff'
            time.sleep(poll)
        _kill_group(p)                          # sweep stragglers left by a child that exited
        return None

    ledger, done, hold, anchors = [], [], None, {}
    for P, k in order:
        if clock() - t0 >= child_deadline:
            hold = f'child deadline (not started from P{P}k{k})'; break
        argv = child_argv(P, k, anchors.get(str(k)))
        tic = clock(); p = launch(argv); why = wait(p); rc = p.returncode
        ledger.append(dict(P=P, k=k, exit=rc, wall=clock() - tic, elapsed=clock() - t0, guard=why))
        (cwd / 'ledger.json').write_text(json.dumps(ledger, indent=2) + '\n')
        if rc == 0 and not why:
            done.append((P, k))
            if P == SOURCE_P:                   # B1: anchor captured ONCE from the successful source record
                anchors[str(k)] = anchor_of(cwd, k) if anchor_of else None
                (cwd / 'anchors.json').write_text(json.dumps(anchors, indent=2, sort_keys=True) + '\n')
        else:
            hold = why or f'child P{P}k{k} exit {rc}'; break
    agg = 'not run'
    if clock() - t0 >= kill_at:
        agg = 'not started: computation cutoff reached'
    else:
        p = launch(aggregate_argv); why = wait(p)
        agg = 'ok' if (p.returncode == 0 and not why) else (why or f'exit {p.returncode}')
        if agg == 'ok':
            try:
                agg = 'ok' if json.loads((cwd / 'aggregate.json').read_text())['status'] == 'COMPLETE' else 'HOLD (evidence incomplete or unverified)'
            except Exception as e:
                agg = f'unreadable aggregate ({e!r})'
    if hold is None and agg != 'ok':
        hold = f'aggregate: {agg}'
    summary = dict(status='HOLD: ' + hold if hold else 'COMPLETE', completed=[f'P{p}k{k}' for p, k in done], aggregate=agg,
                   elapsed_s=clock() - t0, budget_s=budget)
    (cwd / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    return summary


def _anchor_of(cwd, k):
    return json.loads((Path(cwd) / f'world_P{SOURCE_P}_k{k}.json').read_text())['frozen_sha256']


def run(authorize):
    import psutil
    me = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    if authorize != me:
        raise SystemExit('REFUSED: --authorize must equal the sha256 of this file (separate founder authorization and a pinned review are required)')
    require_pins(); check_seed_isolation()
    Path('run').mkdir()
    self_path = str(Path(__file__).resolve())
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', PYTHONHASHSEED='0', MINI009_EXPERIMENT='1')
    cap = min(CAP, psutil.virtual_memory().available - 500_000_000)
    child_argv = lambda P, k, anchor: [sys.executable, self_path, 'child', str(P), str(k)] + (['--anchor', anchor] if anchor else [])
    s = supervise(ORDER, child_argv, [sys.executable, self_path, 'aggregate'], 'run', mem_cap=cap, env=env, anchor_of=_anchor_of)
    print(s)


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'plan':
        plan()
    elif a[0] == 'run':
        run(a[a.index('--authorize') + 1] if '--authorize' in a else '')
    elif a[0] == 'child':
        child(int(a[1].lstrip('P')), int(a[2]), anchor=a[a.index('--anchor') + 1] if '--anchor' in a else None)
    elif a[0] == 'aggregate':
        aggregate('.')
    elif a[0] == 'score-clean':
        if '--expect' not in a:
            raise SystemExit('score-clean requires --expect SHA256 (supervisor anchor)')
        Path(a[3]).write_text(json.dumps(clean_score(a[1], a[2], a[a.index('--expect') + 1], shift='--shift' in a), sort_keys=True) + '\n')
    else:
        raise SystemExit(__doc__)
