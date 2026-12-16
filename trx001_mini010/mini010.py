"""TRX-001-MINI-010-I: mechanism-decomposition experiment (implementation candidate; NOT executed on experimental seeds).

Design: trx001_mini010/PLAN.md (= trx001_mini010_p_c1/PLAN.md @ 194c17066cc6991d4f6f69a8fccfecdf4d0a5121 with two documentary corrections).
Inherited code (pinned by SHA-256 at import): trx001_mini009/mini009.py (the driver executed for MINI-009), which itself pins mini008.py.
Native code (this file): arms A-E (B, C, D deployable; Z permutation null; s*, ladder, Q retrospective), controls C1-C9,
oriented-interval predictions, the decision protocol (precedence, mechanism classes), phased supervisor/child/aggregate orchestration.

Commands (nothing here runs an experiment unless `run` is given the pin of this very file AND a matching fixture report exists):
  python mini010.py plan                         print schedule, pins and estimates, no computation
  python mini010.py run --authorize SHA256 --report-sha256 SHA256   supervisor (serial phases, 1,200 s cap). REFUSES without the driver pin, the reviewed fixture-report digest and a COMPLETE validated report (C9)
  python mini010.py child1 k                     phase 1 for seed k (needs MINI010_EXPERIMENT=1 from the supervisor): build, fit, freeze, anchor manifest
  python mini010.py child2 k --anchor SHA        phase 2: transfer scoring, arms, controls (needs the supervisor-held manifest digest)
  python mini010.py aggregate                    verifies all evidence against anchors.json, then classification (else HOLD)
  python mini010.py score-clean10 ...            clean-process scorer for the deployable arms (used by control C6)
"""
import os, sys, time, json, hashlib, subprocess, importlib.util, ast, inspect, contextlib, textwrap, gc
from pathlib import Path

HERE = Path(__file__).resolve().parent
M9_PATH = HERE.parent / 'trx001_mini009' / 'mini009.py'
M9_SHA256 = 'e47e53d04d3139c45dc1f113f87cedd69f676d616228e4a301b7425e240a2da2'
PLAN_COMMIT = '194c17066cc6991d4f6f69a8fccfecdf4d0a5121'


def _load_m9():
    data = M9_PATH.read_bytes()
    if hashlib.sha256(data).hexdigest() != M9_SHA256:
        raise RuntimeError('mini009.py differs from the pinned file')
    spec = importlib.util.spec_from_file_location('mini009_pinned', M9_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


M = _load_m9()
Stop = M.Stop

PINS, PY_PIN = M.PINS, M.PY_PIN
BUDGET, CHILD_DEADLINE, KILL_AT, CAP = M.BUDGET, M.CHILD_DEADLINE, M.KILL_AT, M.CAP
SEEDS = (1, 2, 3)
WORLD_LABEL = 'TRX-001-MINI-010|world|P|{k}'            # literal "P" shared across worlds (common random numbers)
BOOT_LABEL = 'TRX-001-MINI-010|boot|{k}'
PERM_LABEL = 'TRX-001-MINI-010|perm|{k}|{d}'
FIXTURE_TAGS = ('fx10a', 'fx10b', 'fx10c')              # MINI-009 fixture generator with MINI-010-reserved tags
DELTA, DELTA2 = 0.5, 0.10                                # primary margin (decisive for practical labels), exploratory secondary margin
N_PERM, Q_POINTS, LADDER = 5, 1001, tuple(x / 2 for x in range(-4, 5))
PHASE1, PHASE2 = 120, 480                                # supervisor tags: P field = phase code (120: build/fit/freeze, 480: score/arms/controls)
ORDER = [(p, k) for k in SEEDS for p in (PHASE1, PHASE2)]
REPORT_NAME = 'FIXTURE_REPORT.json'
PRED_NAMES = ('P0', 'PT', 'P1', 'P2', 'P3', 'P4a', 'P4b', 'P4c', 'P5', 'P5p', 'PS', 'PM')
CONTROLS = ('C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8', 'C9')


# ----------------------------------------------------------------------------------------------------------------------
# seeds and worlds
# ----------------------------------------------------------------------------------------------------------------------
def exp_seed(k):
    return M.derived(WORLD_LABEL.format(k=k))


def check_seed_isolation():
    """MINI-010 experimental seeds are distinct from each other, from MINI-008 CRN seeds, MINI-009 experimental seeds, every MINI-009
    fixture seed, the MINI-010 fixture seeds and the bootstrap/permutation streams."""
    exp = [exp_seed(k) for k in SEEDS]
    others = [M.derived(f'TRX-001-MINI-008|world|P|{k}') for k in SEEDS] + [M.exp_seed(k) for k in SEEDS]
    others += [M.fixture_seed(t) for t in ('fxa', 'fxb', 'fxc', 'fxd', 'fxe', 'fxf') + FIXTURE_TAGS]
    others += [M.derived(BOOT_LABEL.format(k=k)) for k in SEEDS] + [M.derived(M.BOOT_LABEL.format(k=k)) for k in SEEDS]
    others += [M.derived(PERM_LABEL.format(k=k, d=d)) for k in SEEDS for d in ('fwd', 'fwdsrc', 'rev', 'revsrc')]
    assert len(set(exp)) == len(exp) and not set(exp) & set(others) and len(set(others)) == len(others)
    return True


def exp_world(P, k):
    if os.environ.get('MINI010_EXPERIMENT') != '1':
        raise Stop('experimental seeds are consumed only by an authorized supervisor run')
    check_seed_isolation()
    return M.build_world_from_seed(P, exp_seed(k), f'P{P}|k{k}')


def fixture_world(P, tag):
    if not tag.startswith('fx10'):
        raise Stop('MINI-010 fixture tags must start with fx10')
    return M.fixture_world(P, tag)


def check_deadline():
    left = M.deadline_remaining()
    if left is not None and left <= 1:
        raise Stop('computation deadline reached')


# ----------------------------------------------------------------------------------------------------------------------
# frozen RH block, centred response, arms
# ----------------------------------------------------------------------------------------------------------------------
def rh_block(fz):
    """The four frozen RH terms (linear + splines), the pivot RH* (stored sign_centre) and their coefficients. RH_none is separate."""
    m = fz['rh15nat']
    beta = {c: float.fromhex(b) for c, b in zip(m['tr']['columns'], m['beta'])}
    terms = [t for t in m['tr']['terms'] if t.get('included') and t.get('feature') == 'RH' and t['kind'] in ('lin', 'spline')]
    if not terms:
        raise Stop('frozen artefact has no included RH terms')
    import numpy as np
    return dict(terms=terms, beta=np.array([beta[t['key']] for t in terms]), pivot=float.fromhex(fz['sign_centre']),
                none_beta=beta.get('RH_none', 0.0))


def rh_basis(block, RH):
    """Centred basis: column_c(RH) - column_c(RH*), frozen scaling and knots."""
    import numpy as np
    RH = np.asarray(RH, dtype=float)
    n = len(RH)
    pv = {'RH': np.array([block['pivot']])}
    cols = [M.term_column(t, {'RH': RH}, n) - M.term_column(t, pv, 1)[0] for t in block['terms']]
    return np.column_stack(cols)


def ghat(block, RH):
    return rh_basis(block, RH) @ block['beta']


def frozen_pieces(b, sha, w, rows):
    """Frozen scoring of `rows` (fold 0, or the training rows for arm D) with no fitting. Returns the MINI-009 pieces plus the
    response-removed prediction p0, the centred response ghat, and the availability mask."""
    import numpy as np
    fz = M.load_frozen(b, sha)
    src = M._src(w, rows)
    r = M.score_frozen(b, sha, src, w.y[rows].astype(float), w.t[rows], w.g[rows], w.day[rows])
    avail = r['RHn'] == 0
    n = len(avail)
    block = rh_block(fz)
    srcP = dict(src)
    srcP['RH'] = np.full(n, block['pivot']); srcP['RH_none'] = np.zeros(n, dtype='<i8')
    p_piv = M.predict(fz['rh15nat'], srcP)
    p0 = np.where(avail, p_piv, r['p_rh'])
    gh = np.where(avail, ghat(block, r['RHv']), 0.0)
    ident = float(np.max(np.abs((r['p_rh'] - p0 - gh)[avail]))) if avail.any() else 0.0
    return dict(r, p0=p0, gh=gh, avail=avail, block=block, block_identity_max_abs=ident, y=w.y[rows].astype(float),
                cells=w.cells[rows], day=w.day[rows], u=w.u[rows])


def fit_D(block, y, p0, RH, avail):
    """Arm D: LAD refit of the centred RH basis on destination TRAINING rows only (available rows, target y - p0, no intercept)."""
    import numpy as np
    from scipy import sparse as sp
    yy = (y - p0)[avail]
    X = sp.csr_matrix(rh_basis(block, RH[avail]))
    beta, info = M.fit_lad(X, yy, np.ones(len(yy), dtype=bool))
    return beta, info


def permute_cells(RH, avail, cells, label, reps=N_PERM):
    """Null control Z: RH values permuted within carrier x hour cells among available rows (marginal preserved exactly)."""
    import numpy as np
    rng = np.random.Generator(np.random.PCG64(M.derived(label)))
    groups = [np.nonzero((cells == c) & avail)[0] for c in np.unique(cells)]
    out = []
    for _ in range(reps):
        v = RH.copy()
        for idx in groups:
            v[idx] = RH[idx][rng.permutation(len(idx))]
        out.append(v)
    return out


def perm_valid(RH, avail, cells, perms):
    import numpy as np
    for v in perms:
        if not np.array_equal(v[~avail], RH[~avail]):
            return False
        for c in np.unique(cells):
            m = (cells == c) & avail
            if not np.array_equal(np.sort(v[m]), np.sort(RH[m])):
                return False
    return any(not np.array_equal(v, RH) for v in perms)


def deployable_arms(y, p_a, p0, gh, avail, block, betaD, RH):
    """A, B, C, D predictions. NO retrospective input of any kind (control C8 checks this by data flow, AST and perturbation)."""
    import numpy as np
    A = p_a
    B = np.where(avail, p0, A)
    C = np.where(avail, p0 - gh, A)
    D = np.where(avail, p0 + rh_basis(block, RH) @ betaD, A) if betaD is not None else None
    return dict(A=A, B=B, C=C, D=D)


def null_arm(y, p0, avail, block, RH, cells, label):
    """Z: mean over permutations of the absolute error; also returns validity."""
    import numpy as np
    perms = permute_cells(RH, avail, cells, label)
    errs = [np.abs(y - np.where(avail, p0 + ghat(block, v), p0 + 0.0)) for v in perms]
    # unavailable rows stay exactly as frozen: p0 equals the frozen prediction there
    return np.mean(errs, axis=0), perm_valid(RH, avail, cells, perms)


class Retro:
    """RETROSPECTIVE diagnostics (s*, the MAE(s) ladder, Q). They read test labels or the test RH marginal and are never inputs to
    a DEPLOYABLE or NULL arm. All members are static so that control C8 can replace them wholesale."""

    @staticmethod
    def sstar(r, gh, avail):
        """Exact LAD slope of r on gh (one regressor, no intercept) = weighted median of r/gh with weights |gh|."""
        import numpy as np
        m = avail & (np.abs(gh) > 0)
        ratio, w = r[m] / gh[m], np.abs(gh[m])
        o = np.argsort(ratio, kind='stable'); cs = np.cumsum(w[o])
        return float(ratio[o][np.searchsorted(cs, 0.5 * cs[-1])])

    @staticmethod
    def sstar_ci(boot, r, gh, avail):
        import numpy as np
        m = avail & (np.abs(gh) > 0)
        ratio, w0, pos = r[m] / gh[m], np.abs(gh[m]), boot.pos[m]
        o = np.argsort(ratio, kind='stable'); rs, ws, ps = ratio[o], w0[o], pos[o]
        vals = np.empty(len(boot.idx))
        for i in range(len(boot.idx)):
            cnt = np.bincount(boot.idx[i], minlength=boot.n)
            cs = np.cumsum(cnt[ps] * ws)
            vals[i] = rs[min(np.searchsorted(cs, 0.5 * cs[-1]), len(rs) - 1)]
        lo, hi = np.percentile(vals, [2.5, 97.5], method='linear')
        return float(lo), float(hi)

    @staticmethod
    def ladder(y, p_a, p0, gh, avail):
        import numpy as np
        return {str(s): float(np.mean(np.abs(y - np.where(avail, p0 + s * gh, p_a)))) for s in LADDER}

    @staticmethod
    def qgrid(rh_src_train_avail):
        import numpy as np
        probs = np.linspace(0, 1, Q_POINTS)
        return np.quantile(np.asarray(rh_src_train_avail, dtype=float), probs, method='linear')

    @staticmethod
    def qmap(x, grid):
        import numpy as np
        from scipy.stats import rankdata
        probs = np.linspace(0, 1, Q_POINTS)
        F = (rankdata(x, method='average') - 0.5) / len(x)
        return np.interp(F, probs, grid)

    @staticmethod
    def q_pred(p_a, p0, avail, block, RH, grid):
        import numpy as np
        v = RH.copy()
        v[avail] = Retro.qmap(RH[avail], grid)
        return np.where(avail, p0 + ghat(block, v), p_a)

    @staticmethod
    def spearman(a, b):
        from scipy.stats import spearmanr
        return float(spearmanr(a, b).statistic)

    @staticmethod
    def information_gate(rh_test_avail, grid, src_sd, src_mean):
        """P7: descriptive three-class gate (no interval). Distances against the source-training RH quantile grid."""
        import numpy as np
        probs = np.linspace(0, 1, Q_POINTS)
        dq = np.quantile(rh_test_avail, probs, method='linear')
        sd = float(np.std(rh_test_avail, ddof=0)); mean = float(np.mean(rh_test_avail))
        ratio, shift = sd / src_sd, (mean - src_mean) / src_sd
        w1 = float(np.mean(np.abs(dq - grid)) / src_sd)
        xs = np.sort(rh_test_avail)
        ks = float(np.max(np.abs(np.searchsorted(xs, grid, side='right') / len(xs) - probs)))
        if 0.90 <= ratio <= 1.10 and abs(shift) < 0.10 and w1 < 0.10:
            cls = 'INFORMATION-UNCHANGED'
        elif ratio < 0.75 or ratio > 1.33 or abs(shift) >= 0.25 or w1 >= 0.25:
            cls = 'INFORMATION-SHIFTED'
        else:
            cls = 'BORDERLINE'
        return dict(sd_ratio=ratio, mean_shift_sd=shift, w1_over_sd=w1, ks=ks, cls=cls)


RETRO_NAMES = ('Retro', 'sstar', 'sstar_ci', 'ladder', 'qgrid', 'qmap', 'q_pred', 'information_gate')


def isolation_ast_check():
    """C8 static half: the arm functions reference no retrospective name."""
    bad = {}
    for fn in (deployable_arms, null_arm, fit_D, permute_cells, perm_valid, frozen_pieces):
        tree = ast.parse(textwrap.dedent(inspect.getsource(fn)))
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        hit = sorted(names & set(RETRO_NAMES))
        if hit:
            bad[fn.__name__] = hit
    return bad


@contextlib.contextmanager
def retro_perturbed():
    """C8 dynamic half: replace every retrospective diagnostic by a function that returns garbage (or raises)."""
    saved = {n: Retro.__dict__[n] for n in RETRO_NAMES[1:]}
    def boom(*a, **k):
        raise AssertionError('a deployable or null arm touched a retrospective diagnostic')
    try:
        for n in saved:
            setattr(Retro, n, staticmethod(boom))
        yield
    finally:
        for n, f in saved.items():
            setattr(Retro, n, f)


# ----------------------------------------------------------------------------------------------------------------------
# one scoring direction
# ----------------------------------------------------------------------------------------------------------------------
def arm_hashes(arms, zerr):
    import numpy as np
    h = {k: M.pred_hash(v) for k, v in arms.items() if v is not None and k != 'D'}
    h['Zerr'] = M.pred_hash(zerr)
    return h


def scoring_from_components(c, matched, qgrid_arr, perm_label, betaD, D_info, src_stats):
    """Deployable arms, null control, then (separately) retrospective diagnostics from frozen-scoring components `c`
    (y, p_rh, p_sba, p0, gh, avail, RHv, day, u, cells, block, block_identity_max_abs). Shared by the real path and by the planted
    fixtures, so fixtures exercise exactly the production arm and diagnostic code. `matched` = dict(p_sba, p_rh) at the destination
    (references H_M, R_M); src_stats = (sd, mean) of the source-training RH."""
    import numpy as np
    y, avail = c['y'], c['avail']
    arms = deployable_arms(y, c['p_rh'], c['p0'], c['gh'], avail, c['block'], betaD, c['RHv'])
    zerr, zvalid = null_arm(y, c['p0'], avail, c['block'], c['RHv'], c['cells'], perm_label)
    out = dict(y=y, p_a=c['p_rh'], p0=c['p0'], gh=c['gh'], avail=avail, RH=c['RHv'], day=c['day'], u=c['u'],
               errA=np.abs(y - arms['A']), errB=np.abs(y - arms['B']), errC=np.abs(y - arms['C']), errZ=zerr,
               errD=np.abs(y - arms['D']) if arms['D'] is not None else np.abs(y - arms['A']),
               has_D=arms['D'] is not None,
               errHF=np.abs(y - c['p_sba']), errHM=np.abs(y - matched['p_sba']), errRM=np.abs(y - matched['p_rh']),
               block_identity_max_abs=c['block_identity_max_abs'], perm_valid=bool(zvalid), arm_hashes=arm_hashes(arms, zerr),
               block_beta=[float(x) for x in c['block']['beta']], pivot=c['block']['pivot'])
    # --- retrospective diagnostics (computed after, and without feeding, the arms above) ---
    if qgrid_arr is not None:
        pq = Retro.q_pred(c['p_rh'], c['p0'], avail, c['block'], c['RHv'], qgrid_arr)
        out['errQ'] = np.abs(y - pq)
        out['info_gate'] = Retro.information_gate(c['RHv'][avail], qgrid_arr, src_stats[0], src_stats[1])
    else:
        out['errQ'] = out['errA'].copy(); out['info_gate'] = None
    out['rho_RH_u'] = Retro.spearman(c['RHv'][avail], c['u'][avail])
    out['rho_RH_resid'] = Retro.spearman(c['RHv'][avail], (y - c['p0'])[avail])
    out['sstar'] = Retro.sstar(y - c['p0'], c['gh'], avail)
    out['ladder'] = Retro.ladder(y, c['p_rh'], c['p0'], c['gh'], avail)
    out['D_info'] = D_info
    return out


def score_direction(b, sha, w, matched, qgrid_arr, perm_label, betaD=None, D_info=None):
    """Frozen artefact `b` on world `w` fold 0 (no fitting): frozen scoring, then scoring_from_components."""
    fp = frozen_pieces(b, sha, w, w.te)
    fz = M.load_frozen(b, sha)
    return scoring_from_components(fp, matched, qgrid_arr, perm_label, betaD, D_info,
                                   (float.fromhex(fz['train_rh']['sd']), float.fromhex(fz['train_rh']['mean'])))


# ----------------------------------------------------------------------------------------------------------------------
# statistics: oriented intervals, contrasts, per-seed analysis
# ----------------------------------------------------------------------------------------------------------------------
def practical(lo, hi, delta):
    if lo >= delta:
        return 'PRACTICAL BENEFIT'
    if lo > -delta and hi < delta:
        return 'PRACTICAL EQUIVALENCE'
    if hi <= -delta:
        return 'PRACTICAL DETERIORATION'
    return 'INCONCLUSIVE'


def _c(boot, diff):
    lo, hi = boot.ci(diff)
    return dict(delta=float(diff.mean()), ci_low=lo, ci_high=hi, direction=M.direction(lo, hi),
                practical=practical(lo, hi, DELTA), exploratory=dict(margin=DELTA2, practical=practical(lo, hi, DELTA2)))


def forward_contrasts(sc, boot):
    eA, eHF, eHM, eRM = sc['errA'], sc['errHF'], sc['errHM'], sc['errRM']
    gainB, gainC, gainD, gainQ = eA - sc['errB'], eA - sc['errC'], eA - sc['errD'], eA - sc['errQ']
    harm, total, rem = eA - eHF, eA - eRM, sc['errD'] - eRM
    return dict(
        Harm=harm, Total=total, Gain_B=gainB, Gain_C=gainC, Gain_D=gainD, Gain_Q=gainQ, Gain_Z=eA - sc['errZ'], Rem=rem,
        baseline_shift=eHF - eHM, joint_fit_coupling=sc['errB'] - eHF,
        P4a=gainD - rem, P4b=3 * gainD - rem, P4c=rem - 3 * gainD, P5=0.5 * harm - gainQ, P5p=gainQ - 0.5 * harm, PM=gainB - gainC)


def analyze_seed(k, sc, boot, boot_primary=None, primary_mask=None):
    """sc: dict of scorings S1 (forward), S2 (forward source), S3 (reverse), S4 (reverse source). `primary_mask` reduces S1 contrasts
    and s* only (fixture F7; production always None)."""
    import numpy as np
    s1, s2, s3, s4 = (sc[n] for n in ('S1', 'S2', 'S3', 'S4'))
    res = dict(k=k, primary_mask_used=primary_mask is not None)
    bp = boot_primary or boot
    sel = (lambda a: a[primary_mask]) if primary_mask is not None else (lambda a: a)
    fc = forward_contrasts({n: sel(v) if isinstance(v, np.ndarray) and v.shape == s1['errA'].shape else v for n, v in s1.items()}, bp)
    res['forward'] = {n: _c(bp, v) for n, v in fc.items()}
    res['forward']['MAE'] = {n: float(sel(s1[n]).mean()) for n in ('errA', 'errB', 'errC', 'errD', 'errZ', 'errQ', 'errHF', 'errHM', 'errRM')}
    r1m, ghm, avm = sel(s1['y'] - s1['p0']), sel(s1['gh']), sel(s1['avail'])
    lo, hi = Retro.sstar_ci(bp, r1m, ghm, avm)
    res['forward']['sstar'] = dict(est=Retro.sstar(r1m, ghm, avm), ci_low=lo, ci_high=hi)
    res['forward']['ladder'] = s1['ladder']
    res['forward']['info_gate'] = s1['info_gate']
    res['forward']['rho_RH_u'], res['forward']['rho_RH_resid'] = s1['rho_RH_u'], s1['rho_RH_resid']
    # informational: relationship shift (P6), consistency (P8)
    res['P6_dAZ'] = _c(boot, (s1['errA'] - s1['errZ']) - (s2['errA'] - s2['errZ']))
    res['P6_dZB'] = _c(boot, (s1['errZ'] - s1['errB']) - (s2['errZ'] - s2['errB']))
    res['P8_rem_minus_drift'] = _c(boot, (s1['errD'] - s1['errRM']) - (s1['errHF'] - s1['errHM']))
    # C5 controls on the source world (S2)
    gc2 = s2['errA'] - s2['errC']
    lo2, hi2 = Retro.sstar_ci(boot, s2['y'] - s2['p0'], s2['gh'], s2['avail'])
    res['source_world'] = dict(Gain_C=_c(boot, gc2), sstar=dict(est=s2['sstar'], ci_low=lo2, ci_high=hi2))
    # source confirmation (inherited definition): forward B = H_F - R_F on S2; reverse B = H_F - R_F on S4 (matched at P480)
    bf, br = s2['errHF'] - s2['errA'], s4['errHF'] - s4['errA']
    res['source_fwd'] = dict(B=_c(boot, bf), rho=s2['rho_RH_u'])
    res['source_rev'] = dict(B=_c(boot, br), rho=s4['rho_RH_u'])
    # reverse (informational P9)
    harm_rev = s3['errA'] - s3['errHF']
    lo3, hi3 = Retro.sstar_ci(boot, s3['y'] - s3['p0'], s3['gh'], s3['avail'])
    res['reverse'] = dict(Harm=_c(boot, harm_rev), sstar=dict(est=s3['sstar'], ci_low=lo3, ci_high=hi3),
                          Gain_C=_c(boot, s3['errA'] - s3['errC']), info_gate=s3['info_gate'])
    return res


# ----------------------------------------------------------------------------------------------------------------------
# predictions (inherited verdict rule), source confirmation, decision protocol
# ----------------------------------------------------------------------------------------------------------------------
def _iv(res, name):
    c = res['forward'][name]
    return (c['ci_low'], c['ci_high'])


def prediction_outcomes(seed_results, n=3):
    """Every outcome is the INHERITED M.prediction_verdict on oriented intervals (positive supports the prediction)."""
    ks = sorted(seed_results)
    R = [seed_results[k] for k in ks]
    col = lambda name: [_iv(r, name) for r in R]
    ss = [(r['forward']['sstar']['ci_low'], r['forward']['sstar']['ci_high']) for r in R]
    pv = lambda ivs: M.prediction_verdict(ivs, n)
    out = {}
    out['P0'] = pv(col('Harm'))
    out['PT'] = pv(col('Total'))
    out['P1'] = pv([(-hi, -lo) for lo, hi in ss])
    out['P2'] = pv(col('Gain_C'))
    out['P3'] = pv(col('Gain_B'))
    for nm in ('P4a', 'P4b', 'P4c'):
        out[nm] = pv(col(nm)) if out['PT'] == 'SUPPORTED' else 'MIXED/UNRESOLVED'
    out['P5'] = pv(col('P5'))
    out['P5p'] = pv(col('P5p'))
    a, b = pv(ss), pv([(1 - hi, 1 - lo) for lo, hi in ss])
    out['PS'] = 'SUPPORTED' if a == b == 'SUPPORTED' else 'NOT SUPPORTED' if 'NOT SUPPORTED' in (a, b) else 'MIXED/UNRESOLVED'
    out['PM'] = pv(col('PM'))
    return out


def source_labels(seed_results, n=3):
    """Inherited M.source_pattern: forward needs B lower bound > 0 and raw Spearman < 0 in all seeds; reverse is the mirror (> 0)."""
    ks = sorted(seed_results)
    f = [(seed_results[k]['source_fwd']['B']['ci_low'], seed_results[k]['source_fwd']['B']['ci_high']) for k in ks]
    fp = [seed_results[k]['source_fwd']['B']['delta'] for k in ks]
    fr = [seed_results[k]['source_fwd']['rho'] for k in ks]
    r = [(seed_results[k]['source_rev']['B']['ci_low'], seed_results[k]['source_rev']['B']['ci_high']) for k in ks]
    rp = [seed_results[k]['source_rev']['B']['delta'] for k in ks]
    rr = [-seed_results[k]['source_rev']['rho'] for k in ks]           # mirror: positive Spearman at P480 plays the role of negative at P120
    return dict(forward=M.source_pattern(f, fp, fr, n), reverse=M.source_pattern(r, rp, rr, n))


def c5_control(seed_results):
    """C5 FAILS only on a clear contradiction in any seed: C beats A at the source world, or the realised scale is clearly negative."""
    bad = []
    for k, r in sorted(seed_results.items()):
        sw = r['source_world']
        if sw['Gain_C']['ci_low'] > 0:
            bad.append(f'k{k}: reversal clearly beats the learned response at the source world')
        if sw['sstar']['ci_high'] < 0:
            bad.append(f'k{k}: realised scale clearly negative at the source world')
    return dict(passed=not bad, problems=bad)


KEY_PREDS = ('P1', 'P2', 'P3', 'P4a', 'P4b', 'P4c', 'P5', 'P5p', 'PS', 'PM')
CLASSES = {
    'SIGN-MISMATCH DOMINANT': (('P1', 'P2', 'P3', 'P4a', 'P5'), ('D', 'R')),
    'SIGN-MISMATCH, SHARE UNRESOLVED': (('P1', 'P2', 'P3', 'P4b', 'P5'), ('D', 'R')),
    'SIGN-MISMATCH CONTRIBUTORY': (('P1', 'P2', 'P3', 'P4b', 'P5'), ('D', 'R')),
    'MAGNITUDE (SHRINKAGE)': (('PS', 'P3', 'PM', 'P5'), ('D', 'R')),
    'OTHER-PIPELINE DOMINANT': (('P4c', 'P5'), ('D', 'R')),
    'MARGINAL-SHIFT DOMINANT': (('P5p',), ('R',)),
}
LAYER = dict(P0='D', PT='D', P1='R', P2='D', P3='D', P4a='D', P4b='D', P4c='D', P5='R', P5p='R', PS='R', PM='D')


def _class_holds(name, o):
    S = 'SUPPORTED'
    if name == 'SIGN-MISMATCH DOMINANT':
        return all(o[p] == S for p in CLASSES[name][0])
    if name == 'SIGN-MISMATCH, SHARE UNRESOLVED':
        return all(o[p] == S for p in CLASSES[name][0]) and o['P4a'] == 'MIXED/UNRESOLVED'
    if name == 'SIGN-MISMATCH CONTRIBUTORY':
        return all(o[p] == S for p in CLASSES[name][0]) and o['P4a'] == 'NOT SUPPORTED'
    return all(o[p] == S for p in CLASSES[name][0])


def classify(outcomes, controls, source, c1_ok=True):
    """Decision protocol (PLAN 7.2 / 7.3). Pure function of prediction outcomes, control results and source labels.
    outcomes: {P0..PM -> SUPPORTED | NOT SUPPORTED | MIXED/UNRESOLVED}; controls: {C2..C9 -> bool (True = PASS)};
    source: {'forward': CONFIRMED|WEAK|UNCONFIRMED, 'reverse': ...}."""
    # 1. evidence integrity
    if not c1_ok:
        return dict(label='EVIDENCE-HOLD', detail='control C1 failed: no verdict issued')
    # 2. mandatory controls (C4 is handled in step 3)
    failed = sorted(c for c in CONTROLS if c not in ('C1', 'C4') and not controls.get(c, False))     # a missing control counts as FAILED
    if failed:
        return dict(label='CONTROL-FAILED', failed_controls=failed, detail='no mechanism classification issued; predictions are unclassified')
    # 3. source confirmation (strict, inherited)
    if source['forward'] != 'CONFIRMED' or source['reverse'] != 'CONFIRMED':
        weak = all(v in ('CONFIRMED', 'WEAK') for v in source.values())
        return dict(label='SOURCE-WEAK' if weak else 'SOURCE-UNCONFIRMED', source=dict(source),
                    detail='no mechanism classification issued; predictions are unclassified')
    # 4. premise
    if outcomes['P0'] != 'SUPPORTED':
        return dict(label='PREMISE-NOT-REPLICATED', premise=outcomes['P0'], detail='transfer harm not replicated; predictions are unclassified')
    # 5. mechanism classes
    S = [n for n in CLASSES if _class_holds(n, outcomes)]
    if len(S) == 1:
        layers = CLASSES[S[0]][1]
        return dict(label=S[0], classes=S, retrospective_only=layers == ('R',))
    if len(S) > 1:
        return dict(label='COMPOSITE', classes=S)
    rejected = sorted(p for p in KEY_PREDS if outcomes[p] == 'NOT SUPPORTED')
    # LAYER-DISAGREEMENT (PLAN 7.3): the D-layer predictions of some class are all SUPPORTED but its R-layer predictions are not, or the reverse.
    for n, (preds, _) in CLASSES.items():
        d = [outcomes[p] == 'SUPPORTED' for p in preds if LAYER[p] == 'D']
        r = [outcomes[p] == 'SUPPORTED' for p in preds if LAYER[p] == 'R']
        if d and r and ((all(d) and not all(r)) or (all(r) and not all(d))):
            return dict(label='UNRESOLVED-MECHANISM', subtype='LAYER-DISAGREEMENT', rejected=rejected, family=n)
    if rejected:
        return dict(label='UNRESOLVED-MECHANISM', subtype='REJECTIONS-PRESENT', rejected=rejected)
    return dict(label='UNRESOLVED-MECHANISM', subtype='UNDERPOWERED', rejected=[])


def evaluate(seed_results, controls, c1_ok=True):
    """Full run-level evaluation from analysed seeds."""
    out = prediction_outcomes(seed_results, n=len(SEEDS))
    src = source_labels(seed_results, n=len(SEEDS))
    ctl = dict(controls)
    ctl['C5'] = c5_control(seed_results)['passed'] and ctl.get('C5', True)
    return dict(predictions=out, source=src, classification=classify(out, ctl, src, c1_ok), controls=ctl)


# ----------------------------------------------------------------------------------------------------------------------
# phase 1: build, fit, freeze, manifest (anchor)
# ----------------------------------------------------------------------------------------------------------------------
def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _fit_gaps(fit):
    gaps = [v['rel_obj_gap'] for v in fit['stage1'].values()]
    for m in ('sba', 'rh'):
        gaps.append(fit[m]['info']['rel_obj_gap'])
    return max(gaps)


def child1(k, provider=None, workdir='.', pins=True, do_fidelity=True):
    import numpy as np, resource
    if pins:
        M.require_pins()
    wd = Path(workdir); wd.mkdir(parents=True, exist_ok=True)
    prov = provider or exp_world
    tic = time.monotonic()
    w1, w4 = prov(120, k), prov(480, k)
    build_s = time.monotonic() - tic
    check_deadline()
    if (w1.keyhash, w1.te_keyhash) != (w4.keyhash, w4.te_keyhash) or not np.array_equal(w1.day, w4.day):
        raise Stop('C7: pair keys or ordered days differ between the P120 and P480 worlds')
    files, rec = {}, dict(k=k, versions=M.versions(), build_s=build_s, keyhash=w1.keyhash, te_keyhash=w1.te_keyhash)
    for P, w in ((120, w1), (480, w4)):
        gc.collect()                                                                       # the previous world's fit objects are released before the next fit (memory peak ~ one pipeline)
        fit = M.fit_pipeline(w)
        check_deadline()
        meta = dict(P=P, k=k, tag=w.tag, keyhash=w.keyhash, te_keyhash=w.te_keyhash)
        b, sha = M.freeze(fit, meta)
        fp = wd / f'frozen_P{P}_k{k}.json'; fp.write_bytes(b)
        if _sha(fp) != sha:
            raise Stop('frozen file does not read back to its digest')
        idn = M.identity_check(w, fit, b, sha)
        grid = Retro.qgrid(fit['RHv'][w.tr & (fit['RHn'] == 0)])
        qp = wd / f'qgrid_P{P}_k{k}.json'
        qp.write_text(json.dumps(dict(probs=Q_POINTS, grid=[float(x).hex() for x in grid], n=int(((w.tr) & (fit['RHn'] == 0)).sum())), sort_keys=True))
        wp = wd / f'world_P{P}_k{k}.npz'; M.save_world_npz(w, wp)
        fz = wd / f'fit_P{P}_k{k}.npz'
        np.savez(fz, p_sba=fit['p_sba'], p_rh=fit['p_rh'], ye=fit['ye'])
        files[f'frozen_P{P}'], files[f'qgrid_P{P}'], files[f'world_P{P}'], files[f'fit_P{P}'] = fp.name, qp.name, wp.name, fz.name
        rec[f'P{P}'] = dict(frozen_sha256=sha, identity_control=idn, stage1=fit['stage1'], max_rel_obj_gap=_fit_gaps(fit),
                            matched_pred_sha256=dict(p_sba=M.pred_hash(fit['p_sba']), p_rh=M.pred_hash(fit['p_rh'])),
                            n_train=int(w.tr.sum()), n_test=int(w.te.sum()), train_rh=fit['train_rh'])
        if not idn['passed']:
            raise Stop(f'C2: native/transfer identity failed at P{P}')
        if P == 120 and do_fidelity:
            rec['P120']['fidelity_vs_mini008'] = M.fidelity_check(w, fit)
            if not rec['P120']['fidelity_vs_mini008']['passed']:
                raise Stop('refactor fidelity check failed')
        del fit, grid, qp, wp, fz
    rec['files'] = {n: dict(name=f, sha256=_sha(wd / f)) for n, f in files.items()}
    rec['peak_rss_bytes'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    rec['wall_s'] = time.monotonic() - tic
    (wd / f'phase1_k{k}.json').write_text(json.dumps(rec, indent=2, sort_keys=True) + '\n')


def phase1_anchor(wd, k):
    return _sha(Path(wd) / f'phase1_k{k}.json')


def _anchor_of(cwd, k):
    return phase1_anchor(cwd, k)


# ----------------------------------------------------------------------------------------------------------------------
# phase 2: transfer scoring, arms, controls
# ----------------------------------------------------------------------------------------------------------------------
def clean_arms(frozen_path, npz_path, expected_sha, qgrid_path, perm_label, shift=False):
    """Executed in a fresh `python -I` interpreter. Deployable arms A, B, C, the null error Z and the retrospective Q for the destination
    fold 0, with the frozen digest supplied by the supervisor chain (never by the bytes under test)."""
    b = Path(frozen_path).read_bytes()
    w = M.load_world_npz(npz_path)
    if shift:
        w = M.shift_training(w)
    q = json.loads(Path(qgrid_path).read_text())
    import numpy as np
    grid = np.array([float.fromhex(x) for x in q['grid']])
    fp = frozen_pieces(b, expected_sha, w, w.te)
    arms = deployable_arms(fp['y'], fp['p_rh'], fp['p0'], fp['gh'], fp['avail'], fp['block'], None, fp['RHv'])
    zerr, _ = null_arm(fp['y'], fp['p0'], fp['avail'], fp['block'], fp['RHv'], fp['cells'], perm_label)
    out = arm_hashes(arms, zerr)
    out['Q'] = M.pred_hash(Retro.q_pred(fp['p_rh'], fp['p0'], fp['avail'], fp['block'], fp['RHv'], grid))
    out['train_inputs_sha256'] = w.inputs(w.tr); out['te_inputs_sha256'] = w.inputs(w.te)
    return out


def arms_challenge(frozen_path, w, qgrid_path, expected_sha, perm_label, workdir):
    """C6 (arms): destination training rows are perturbed (MINI-009 A1 shift); A, B, C, Z and Q must not move."""
    workdir = Path(workdir); workdir.mkdir(parents=True, exist_ok=True)
    p0 = workdir / 'dest_orig.npz'; M.save_world_npz(w, p0)
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', PYTHONHASHSEED='0')
    outs = []
    for shift in (False, True):
        out = workdir / ('arms_shift.json' if shift else 'arms_orig.json')
        cmd = [sys.executable, '-I', str(Path(__file__).resolve()), 'score-clean10', str(frozen_path), str(p0), str(qgrid_path), str(out),
               '--expect', expected_sha, '--perm', perm_label] + (['--shift'] if shift else [])
        left = M.deadline_remaining()
        if left is not None and left <= 1:
            raise Stop('computation deadline reached before the clean arms scorer could start')
        try:
            r = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=600 if left is None else min(600, left))
        except subprocess.TimeoutExpired:
            raise Stop('clean arms scorer exceeded the computation deadline')
        if r.returncode != 0:
            raise Stop('clean arms scorer failed: ' + r.stderr[-400:])
        outs.append(json.loads(out.read_text()))
    a, b = outs
    same = {n: a[n] == b[n] for n in ('A', 'B', 'C', 'Zerr', 'Q')}
    return dict(train_inputs_changed=a['train_inputs_sha256'] != b['train_inputs_sha256'],
                te_inputs_unchanged=a['te_inputs_sha256'] == b['te_inputs_sha256'], identical=same,
                passed=bool(a['train_inputs_sha256'] != b['train_inputs_sha256'] and a['te_inputs_sha256'] == b['te_inputs_sha256'] and all(same.values())))


def _world_with(w, y=None, shift_train=False):
    import numpy as np
    if shift_train:
        return M.shift_training(w)
    return M.World(w.P, w.tag + '|labels', w.keys, w.x, y, w.t, w.g, w.u)


def d_challenge(b, sha, w):
    """C6 (arm D): coefficients depend on destination training rows only. (a) test labels perturbed: byte-identical coefficients;
    (b) training rows perturbed: coefficients change (positive control that D is live to its data)."""
    import numpy as np
    def coef(world):
        tp = frozen_pieces(b, sha, world, world.tr)
        beta, info = fit_D(tp['block'], tp['y'], tp['p0'], tp['RHv'], tp['avail'])
        return [float(x).hex() for x in beta]
    base = coef(w)
    y2 = w.y.copy(); y2[w.te] = y2[w.te] + 13
    test_perturbed = coef(_world_with(w, y2))
    train_perturbed = coef(_world_with(w, shift_train=True))
    return dict(coefficients=base, test_labels_perturbed_identical=base == test_perturbed, train_perturbed_changes=base != train_perturbed,
                passed=bool(base == test_perturbed and base != train_perturbed))


def isolation_challenge(args_builder):
    """C8: arms A-D and Z are recomputed with every retrospective diagnostic replaced by a function that raises; byte-identical."""
    ref = args_builder()
    with retro_perturbed():
        again = args_builder()
    return dict(static_hits=isolation_ast_check(), identical=ref == again, passed=bool(not isolation_ast_check() and ref == again))


def child2(k, anchor, provider=None, workdir='.', pins=True, do_challenges=True):
    import numpy as np, resource
    if pins:
        M.require_pins()
    wd = Path(workdir)
    tic = time.monotonic()
    mp = wd / f'phase1_k{k}.json'
    if anchor is None:
        raise Stop('phase 2 requires the supervisor-held manifest digest (anchor)')
    if _sha(mp) != anchor:
        raise Stop('phase-1 manifest differs from the supervisor anchor digest')
    man = json.loads(mp.read_text())
    for n, f in man['files'].items():
        if _sha(wd / f['name']) != f['sha256']:
            raise Stop(f'artefact {n} differs from the anchored manifest')
    sha120, sha480 = man['P120']['frozen_sha256'], man['P480']['frozen_sha256']
    b120, b480 = (wd / man['files']['frozen_P120']['name']).read_bytes(), (wd / man['files']['frozen_P480']['name']).read_bytes()
    if hashlib.sha256(b120).hexdigest() != sha120 or hashlib.sha256(b480).hexdigest() != sha480:
        raise Stop('frozen artefact digest differs from the anchored manifest')
    w1 = M.load_world_npz(wd / man['files']['world_P120']['name'])
    w4 = M.load_world_npz(wd / man['files']['world_P480']['name'])
    if (w1.keyhash, w1.te_keyhash) != (w4.keyhash, w4.te_keyhash) or not np.array_equal(w1.day, w4.day):
        raise Stop('C7: pair keys or ordered days differ')
    f1, f4 = np.load(wd / man['files']['fit_P120']['name']), np.load(wd / man['files']['fit_P480']['name'])
    m1, m4 = dict(p_sba=f1['p_sba'], p_rh=f1['p_rh']), dict(p_sba=f4['p_sba'], p_rh=f4['p_rh'])
    q = lambda P: np.array([float.fromhex(x) for x in json.loads((wd / man['files'][f'qgrid_P{P}']['name']).read_text())['grid']])
    q120, q480 = q(120), q(480)
    lab = lambda d: PERM_LABEL.format(k=k, d=d)
    rec = dict(k=k, anchor_sha256=anchor, phase1_verified=True, versions=M.versions(), keyhash=w1.keyhash, te_keyhash=w1.te_keyhash,
               n_test=int(w1.te.sum()))
    # arm D coefficients (destination training rows only), forward and reverse
    DB = {}
    for name, b, sha, w in (('fwd', b120, sha120, w4), ('rev', b480, sha480, w1)):
        tp = frozen_pieces(b, sha, w, w.tr)
        beta, info = fit_D(tp['block'], tp['y'], tp['p0'], tp['RHv'], tp['avail'])
        DB[name] = (beta, info)
        check_deadline()
    sc = dict(
        S1=score_direction(b120, sha120, w4, m4, q120, lab('fwd'), DB['fwd'][0], DB['fwd'][1]),
        S2=score_direction(b120, sha120, w1, m1, q120, lab('fwdsrc')),
        S3=score_direction(b480, sha480, w1, m1, q480, lab('rev'), DB['rev'][0], DB['rev'][1]),
        S4=score_direction(b480, sha480, w4, m4, q480, lab('revsrc')))
    check_deadline()
    # C2: matched predictions equal frozen ones on the own world (identity), checked on the arrays
    own = bool(np.array_equal(sc['S2']['errHF'], sc['S2']['errHM']) and np.array_equal(sc['S2']['errA'], sc['S2']['errRM'])
               and np.array_equal(sc['S4']['errHF'], sc['S4']['errHM']) and np.array_equal(sc['S4']['errA'], sc['S4']['errRM']))
    rec['own_world_identity'] = own
    rec['block_identity_max_abs'] = max(s['block_identity_max_abs'] for s in sc.values())
    rec['perm_valid'] = all(s['perm_valid'] for s in sc.values())
    rec['D'] = {n: dict(coefficients=[float(x).hex() for x in DB[n][0]], solver=DB[n][1]) for n in DB}
    rec['arm_hashes'] = {n: s['arm_hashes'] for n, s in sc.items()}
    if do_challenges:
        rec['leakage_forward'] = M.leakage_challenge(wd / man['files']['frozen_P120']['name'], w4, wd / f'chal_fwd_k{k}', sha120)
        rec['leakage_reverse'] = M.leakage_challenge(wd / man['files']['frozen_P480']['name'], w1, wd / f'chal_rev_k{k}', sha480)
        rec['arms_forward'] = arms_challenge(wd / man['files']['frozen_P120']['name'], w4, wd / man['files']['qgrid_P120']['name'], sha120, lab('fwd'), wd / f'archal_fwd_k{k}')
        rec['arms_reverse'] = arms_challenge(wd / man['files']['frozen_P480']['name'], w1, wd / man['files']['qgrid_P480']['name'], sha480, lab('rev'), wd / f'archal_rev_k{k}')
        rec['d_forward'] = d_challenge(b120, sha120, w4)
        rec['d_reverse'] = d_challenge(b480, sha480, w1)
        def build():
            fp = frozen_pieces(b120, sha120, w4, w4.te)
            arms = deployable_arms(fp['y'], fp['p_rh'], fp['p0'], fp['gh'], fp['avail'], fp['block'], DB['fwd'][0], fp['RHv'])
            zerr, _ = null_arm(fp['y'], fp['p0'], fp['avail'], fp['block'], fp['RHv'], fp['cells'], lab('fwd'))
            return arm_hashes(arms, zerr) | dict(D=M.pred_hash(arms['D']))
        rec['isolation'] = isolation_challenge(build)
        check_deadline()
    # evidence arrays
    arrays = {}
    for n, s in sc.items():
        for key in ('y', 'p0', 'gh', 'avail', 'RH', 'day', 'u', 'errA', 'errB', 'errC', 'errD', 'errZ', 'errQ', 'errHF', 'errHM', 'errRM'):
            arrays[f'{n}_{key}'] = s[key]
    z = wd / f'evidence_k{k}.npz'
    np.savez(z, **arrays)
    rec['evidence_npz_sha256'] = _sha(z)
    rec['scalars'] = {n: dict(sstar=s['sstar'], ladder=s['ladder'], info_gate=s['info_gate'], rho_RH_u=s['rho_RH_u'], rho_RH_resid=s['rho_RH_resid'],
                              has_D=s['has_D'], pivot=s['pivot'], block_beta=s['block_beta']) for n, s in sc.items()}
    rec['peak_rss_bytes'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    rec['wall_s'] = time.monotonic() - tic
    (wd / f'rec_k{k}.json').write_text(json.dumps(rec, indent=2, sort_keys=True) + '\n')


# ----------------------------------------------------------------------------------------------------------------------
# evidence verification (C1), aggregation, classification
# ----------------------------------------------------------------------------------------------------------------------
REPORT_SCHEMA = 'TRX-001-MINI-010-FIXTURE-REPORT-2'
PARAM_DIGESTS = {                                                  # pre-evaluation digests, bound in code (not taken from the report)
    'FIXTURE_PARAMS.json': '1c6aada1a538e66612c8de3056a4fa0e8083e2b8eca21ff5e9e861495992a07a',                      # committed 38e7df0 before any fixture outcome
    'FIXTURE_PARAMS_ADDENDUM.json': '4e208c7c179dbafb72d121e34e1d7d67bde2452c07a73695e31de91c0e06aa42',             # committed 3ee6d04 before F3b was evaluated
    'FIXTURE_PARAMS_C1.json': 'fd62b90e2248e42eaac5d04d5ea01f7f1b3d50a322e68e29b0dacb3d5eb8aa63',                   # F8, published before F8 was evaluated
}
MINI008_SHA256 = '72e15914fa2d082202ce5c6db6775997336a2fc14ed08043f9c45c5305a3c002'
REQUIRED_FIXTURES = ('F1', 'F2', 'F3', 'F3b', 'F4', 'F5', 'F6', 'F7', 'F8')
APPROVED_LABELS = {                                                # observed label required for each fixture entry that carries a classification
    'F1': {'PREMISE-NOT-REPLICATED'}, 'F2': {'SIGN-MISMATCH DOMINANT'},
    'F3': {'PREMISE-NOT-REPLICATED'},                              # HISTORICAL SHORTFALL, preserved: the plan expected MAGNITUDE (SHRINKAGE); never satisfies that requirement
    'F3b': {'MAGNITUDE (SHRINKAGE)'},                              # supplemental
    'F4': {'PREMISE-NOT-REPLICATED'},
    'F7': {'PREMISE-NOT-REPLICATED', 'UNRESOLVED-MECHANISM'},      # predetermined acceptance refinement (D2)
    'F8': {'MAGNITUDE (SHRINKAGE)'},                               # prospective attenuation validation: the intended class is required for clearance
}
ENV_SKIPS = {                                                      # legitimate environment-dependent skips (test -> required reason fragment)
    'SeedsAndGates.test_unpinned_environment_refused_by_default': 'pinned environment',
    'EndToEnd.test_unverified_pins_hold_when_enforced': 'pinned environment',
    'Documentary.test_fixture_params_unchanged_since_predetermination': 'git history unavailable',
}
F5_EXPECTED = {c: 'CONTROL-FAILED' for c in ('C2', 'C3', 'C5', 'C6', 'C7', 'C8', 'C9')}


def _file_sha(name):
    return hashlib.sha256((HERE / name).read_bytes()).hexdigest()


def test_names_in_file(path):
    tree = ast.parse(Path(path).read_text())
    return sorted(f'{c.name}.{f.name}' for c in tree.body if isinstance(c, ast.ClassDef)
                  for f in c.body if isinstance(f, ast.FunctionDef) and f.name.startswith('test_'))


def report_digest(rep):
    return hashlib.sha256(json.dumps({k: v for k, v in rep.items() if k != 'report_digest'}, sort_keys=True, separators=(',', ':'), default=float).encode()).hexdigest()


def validate_report(report_path=None, reviewed_sha=None):
    """Control C9. The report must be COMPLETE and internally consistent: code, parameter and fixture digests; every test of the current test
    file recorded with a legitimate status; every fixture entry digest-bound and re-derived from its recorded intervals; the truth table
    recomputed; the single F8 attempt recorded in its ledger and accepted. Rejects missing, inconsistent or failed evidence."""
    problems = []
    me = _file_sha('mini010.py')
    p = Path(report_path) if report_path else HERE / REPORT_NAME
    out = dict(passed=False, driver_sha256=me, problems=problems, report_sha256=None, python_matches_pin=None, why=None)
    def fail(msg):
        problems.append(msg); return out
    if not p.is_file():
        out['why'] = 'fixture report missing'; problems.append(out['why']); return out
    out['report_sha256'] = _sha(p)
    if reviewed_sha is not None and out['report_sha256'] != reviewed_sha:
        problems.append('report digest differs from the reviewed digest bound at preflight')
    try:
        rep = json.loads(p.read_text())
    except Exception as e:
        problems.append(f'unreadable report ({e!r})'); out['why'] = '; '.join(problems); return out
    if not isinstance(rep, dict) or rep.get('schema') != REPORT_SCHEMA:
        problems.append('report schema missing or not ' + REPORT_SCHEMA); out['why'] = '; '.join(problems); return out
    need = ('code', 'params', 'tests', 'fixtures', 'fixture_notes', 'truth_table', 'f8_ledger_digest', 'environment', 'all_passed', 'report_digest', 'refinements')
    miss = [k for k in need if k not in rep]
    if miss:
        problems.append('report incomplete: missing ' + ', '.join(miss)); out['why'] = '; '.join(problems); return out
    if rep['report_digest'] != report_digest(rep):
        problems.append('report body digest mismatch')
    if rep['all_passed'] is not True:
        problems.append('report records a failure')
    # code and parameter digests
    code = rep['code']
    expect = dict(driver_sha256=me, fixtures_sha256=_file_sha('fixtures010.py'), tests_sha256=_file_sha('test_mini010.py'), plan_sha256=_file_sha('PLAN.md'),
                  mini009_sha256=M9_SHA256, mini008_sha256=MINI008_SHA256)
    for k, v in expect.items():
        if code.get(k) != v:
            problems.append(f'code digest {k} differs from the current file')
    if _sha(M9_PATH) != M9_SHA256:
        problems.append('inherited mini009.py differs from its pin')
    if hashlib.sha256(Path(M.mini008().__file__).read_bytes()).hexdigest() != MINI008_SHA256:
        problems.append('inherited mini008.py differs from its pin')
    for name, d in PARAM_DIGESTS.items():
        if _file_sha(name) != d or rep['params'].get(name) != d:
            problems.append(f'parameter file {name} differs from its pre-evaluation digest')
    # tests: exactly the tests of the current file, each passed or a legitimate environment skip
    names = test_names_in_file(HERE / 'test_mini010.py')
    t = rep['tests']
    if sorted(t) != names:
        problems.append(f'test list differs from the test file (missing {sorted(set(names) - set(t))[:5]}, extra {sorted(set(t) - set(names))[:5]})')
    skips = []
    for n, r in t.items():
        st = r.get('status') if isinstance(r, dict) else None
        if st == 'passed':
            continue
        if st == 'skipped' and n in ENV_SKIPS and ENV_SKIPS[n] in (r.get('reason') or ''):
            skips.append(n); continue
        problems.append(f'test {n}: {st}')
    out['skips'] = skips
    # fixtures
    try:
        import fixtures010 as FX
    except Exception as e:
        problems.append(f'fixtures module unavailable ({e!r})'); out['why'] = '; '.join(problems); return out
    fx = rep['fixtures']
    for name in REQUIRED_FIXTURES:
        if name not in fx:
            problems.append(f'fixture {name} missing')
    for name, e in fx.items():
        if e.get('digest') != FX.entry_digest(e):
            problems.append(f'fixture {name}: entry digest mismatch')
        if 'seeds' in e:
            if sorted(e['seeds']) != ['1', '2', '3']:
                problems.append(f'fixture {name}: not three seeds'); continue
            re_ = FX.rederive(e)
            if FX.canon(dict(predictions=re_['predictions'], source=re_['source'], classification=re_['classification'])) != \
                    FX.canon(dict(predictions=e['predictions'], source=e['source'], classification=e['classification'])):
                problems.append(f'fixture {name}: recorded outcome is not what its recorded intervals derive')
            if name in APPROVED_LABELS and e['classification'].get('label') not in APPROVED_LABELS[name]:
                problems.append(f'fixture {name}: label {e["classification"].get("label")} not approved')
    notes = rep['fixture_notes']
    f3 = fx.get('F3', {})
    if not (notes.get('F3', {}).get('role') == 'historical-shortfall' and notes['F3'].get('expected_original') == 'MAGNITUDE (SHRINKAGE)'
            and f3.get('predictions', {}).get('P0') == 'MIXED/UNRESOLVED'):
        problems.append('F3 historical shortfall record missing or altered')
    if notes.get('F3b', {}).get('role') != 'supplemental':
        problems.append('F3b supplemental status missing')
    f4 = fx.get('F4', {})
    if f4.get('seeds'):
        cover = sum(int(s['sstar']['ci_low'] <= 1.0 <= s['sstar']['ci_high']) for s in f4['seeds'].values())
        if not (cover >= 2 and all(s['info_gate'] == 'INFORMATION-SHIFTED' for s in f4['seeds'].values())):
            problems.append('F4 coverage or information-gate refinement not met')
    f7 = fx.get('F7', {})
    if f7.get('classification', {}).get('label') in CLASSES or f7.get('classification', {}).get('label') == 'COMPOSITE':
        problems.append('F7 issued a positive class')
    if notes.get('F5', {}).get('controls') != F5_EXPECTED or notes['F5'].get('C1') != 'EVIDENCE-HOLD' or notes['F5'].get('missing_control') != 'CONTROL-FAILED':
        problems.append('F5 control-injection evidence missing or inconsistent')
    f6 = notes.get('F6', {})
    if not (f6.get('weak') == 'SOURCE-WEAK' and f6.get('unconfirmed') == 'SOURCE-UNCONFIRMED' and f6.get('reverse') == 'SOURCE-UNCONFIRMED'):
        problems.append('F6 source-confirmation evidence missing or inconsistent')
    ref = rep['refinements']
    for key in ('F7-acceptance', 'F4-coverage', 'F3-historical-shortfall', 'F3b-supplemental', 'F8-prospective'):
        if key not in ref:
            problems.append(f'refinement {key} not recorded')
    # truth table recomputed from the classifier itself
    tt = FX.truth_table_digest()
    if rep['truth_table'] != tt or tt['cases'] != 38016:
        problems.append('truth-table evidence differs from the recomputed classifier enumeration')
    # the single F8 attempt
    lp = HERE / 'F8_ATTEMPT.json'
    if not lp.is_file():
        problems.append('F8 attempt ledger missing')
    else:
        led = json.loads(lp.read_text())
        if rep['f8_ledger_digest'] != led.get('ledger_digest') or led.get('ledger_digest') != hashlib.sha256(FX.canon({k: v for k, v in led.items() if k != 'ledger_digest'}).encode()).hexdigest():
            problems.append('F8 ledger digest mismatch')
        if led.get('attempt_number') != 1 or led.get('fixture') != 'F8':
            problems.append('F8 ledger is not the single first attempt')
        if led.get('driver_sha256') != me or led.get('fixtures_sha256') != expect['fixtures_sha256'] or led.get('params_c1_sha256') != PARAM_DIGESTS['FIXTURE_PARAMS_C1.json']:
            problems.append('F8 ledger was produced by different code or parameters')
        if fx.get('F8') != led.get('entry') or led['entry'].get('digest') != FX.entry_digest(led['entry']):
            problems.append('report F8 entry differs from the ledger entry')
        acc = FX.f8_acceptance(led['entry'])
        if not (acc['passed'] and led.get('accepted') is True and led.get('acceptance') == acc):
            problems.append('F8 acceptance requirements A1-A5 not met')
    env = rep['environment']
    if (env.get('numpy'), env.get('scipy'), env.get('highs'), env.get('psutil')) != PINS:
        problems.append('report was produced with unpinned packages')
    out['python_matches_pin'] = env.get('python') == PY_PIN
    out['passed'] = not problems
    out['why'] = None if out['passed'] else '; '.join(problems[:6])
    return out


def fixture_gate(report_path=None, reviewed_sha=None):
    return validate_report(report_path, reviewed_sha)


def verify_evidence(wd, anchors, enforce_pins=True):
    """C1: every phase-1 manifest and phase-2 record exists and verifies. Returns (problems, per-seed loaded data)."""
    import numpy as np
    wd = Path(wd)
    problems, data = [], {}
    for k in SEEDS:
        anchor = (anchors or {}).get(str(k))
        if not anchor:
            problems.append(f'k{k}: no supervisor anchor digest'); continue
        mp, rp = wd / f'phase1_k{k}.json', wd / f'rec_k{k}.json'
        if not mp.is_file() or not rp.is_file():
            problems.append(f'k{k}: missing phase record'); continue
        try:
            if _sha(mp) != anchor:
                problems.append(f'k{k}: phase-1 manifest differs from the supervisor anchor'); continue
            man, rec = json.loads(mp.read_text()), json.loads(rp.read_text())
            bad = []
            for n, f in man['files'].items():
                if not (wd / f['name']).is_file() or _sha(wd / f['name']) != f['sha256']:
                    bad.append(f'artefact {n}')
            if rec.get('anchor_sha256') != anchor or rec.get('phase1_verified') is not True:
                bad.append('phase 2 did not verify the anchor')
            ev = wd / f'evidence_k{k}.npz'
            if not ev.is_file() or _sha(ev) != rec.get('evidence_npz_sha256'):
                bad.append('evidence array checksum')
            if enforce_pins:
                for v in (man.get('versions') or {}, rec.get('versions') or {}):
                    try:
                        M.require_pins(v)
                    except Stop:
                        bad.append('environment pins'); break
            if (man.get('keyhash'), man.get('te_keyhash')) != (rec.get('keyhash'), rec.get('te_keyhash')):
                bad.append('key hashes differ between phases')
            if not bad:
                z = np.load(ev)
                arrs = {n: z[n] for n in z.files}
                n_test = rec['n_test']
                if any(len(v) != n_test for v in arrs.values()):
                    bad.append('array length')
                if not all(np.isfinite(v).all() for n, v in arrs.items() if v.dtype.kind == 'f'):
                    bad.append('nonfinite array')
            if bad:
                problems.append(f'k{k}: ' + '; '.join(bad)); continue
            sc = {s: {key: arrs[f'{s}_{key}'] for key in ('y', 'p0', 'gh', 'avail', 'RH', 'day', 'u', 'errA', 'errB', 'errC', 'errD', 'errZ', 'errQ', 'errHF', 'errHM', 'errRM')}
                  for s in ('S1', 'S2', 'S3', 'S4')}
            for s in sc:
                sc[s].update(rec['scalars'][s]); sc[s]['avail'] = sc[s]['avail'].astype(bool)
            data[k] = dict(sc=sc, man=man, rec=rec)
        except Exception as e:
            problems.append(f'k{k}: unreadable evidence ({e!r})')
    return problems, data


def control_results(data):
    """Controls C2, C3, C6, C7, C8 from the verified records (all must be True to PASS)."""
    c = {n: True for n in CONTROLS}
    why = {n: [] for n in CONTROLS}
    for k, d in data.items():
        man, rec = d['man'], d['rec']
        for P in (120, 480):
            if not man[f'P{P}']['identity_control']['passed']:
                c['C2'] = False; why['C2'].append(f'k{k} identity P{P}')
            if man[f'P{P}']['max_rel_obj_gap'] > M.SOLVER_GAP_TOL:
                c['C3'] = False; why['C3'].append(f'k{k} solver gap P{P}')
        if not rec['own_world_identity']:
            c['C2'] = False; why['C2'].append(f'k{k} own-world arrays')
        if not (man['P120'].get('fidelity_vs_mini008') or {}).get('passed'):
            c['C2'] = False; why['C2'].append(f'k{k} fidelity')
        for n in ('fwd', 'rev'):
            if rec['D'][n]['solver']['rel_obj_gap'] > M.SOLVER_GAP_TOL:
                c['C3'] = False; why['C3'].append(f'k{k} D solver gap {n}')
        if rec['block_identity_max_abs'] > 1e-9:
            c['C2'] = False; why['C2'].append(f'k{k} block identity {rec["block_identity_max_abs"]}')
        for nm in ('leakage_forward', 'leakage_reverse'):
            x = rec.get(nm) or {}
            if not (x.get('passed') and x.get('digest_equal')):
                c['C6'] = False; why['C6'].append(f'k{k} {nm}')
        for nm in ('arms_forward', 'arms_reverse', 'd_forward', 'd_reverse'):
            if not (rec.get(nm) or {}).get('passed'):
                c['C6'] = False; why['C6'].append(f'k{k} {nm}')
        if not rec['perm_valid']:
            c['C6'] = False; why['C6'].append(f'k{k} permutation validity')
        if not (rec.get('isolation') or {}).get('passed'):
            c['C8'] = False; why['C8'].append(f'k{k} isolation')
        s = d['sc']
        if not all(np_equal(s['S1'][x], s['S2'][x]) for x in ('day',)) or not all(np_equal(s['S1']['day'], s[t]['day']) for t in ('S3', 'S4')):
            c['C7'] = False; why['C7'].append(f'k{k} ordered days')
    return c, why


def np_equal(a, b):
    import numpy as np
    return bool(np.array_equal(a, b))


def aggregate(workdir='.', anchors=None, enforce_pins=True, report_path=None, report_sha=None):
    wd = Path(workdir)
    if anchors is None:
        f = wd / 'anchors.json'
        anchors = json.loads(f.read_text()) if f.is_file() else {}
    problems, data = verify_evidence(wd, anchors, enforce_pins)
    complete = not problems and len(data) == len(SEEDS)
    out = dict(status='COMPLETE' if complete else 'HOLD', problems=problems, verified_seeds=sorted(data),
               note='classification requires verified evidence for all seeds and all controls; the 0.10 min margin is exploratory only; no safety inference from equivalence')
    seed_results = {}
    for k, d in sorted(data.items()):
        boot = M.BootDraws(d['sc']['S1']['day'], BOOT_LABEL.format(k=k))
        seed_results[k] = analyze_seed(k, d['sc'], boot)
    key = 'seed_results' if complete else 'partial_seed_results_NOT_FOR_VERDICTS'
    out[key] = {str(k): v for k, v in seed_results.items()}
    if complete:
        ctl, why = control_results(data)
        gate = fixture_gate(report_path, report_sha)
        ctl['C9'] = gate['passed']; why['C9'] = [] if gate['passed'] else [gate['why']]
        out['fixture_gate'] = gate
        ev = evaluate(seed_results, ctl, c1_ok=True)
        out['control_failures'] = {n: w_ for n, w_ in why.items() if w_}
        out['evaluation'] = ev
        out['note_C5'] = c5_control(seed_results)
    else:
        out['evaluation'] = 'WITHHELD: incomplete or unverified evidence'
    (wd / 'aggregate.json').write_text(json.dumps(out, indent=2, sort_keys=True, default=float) + '\n')
    return out


# ----------------------------------------------------------------------------------------------------------------------
# plan / run / CLI
# ----------------------------------------------------------------------------------------------------------------------
def plan():
    me = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    print(json.dumps(dict(plan_commit=PLAN_COMMIT, order=[f'phase{1 if p == PHASE1 else 2}|k{k}' for p, k in ORDER], pins=PINS, python=PY_PIN,
                          budget_s=BUDGET, child_deadline_s=CHILD_DEADLINE, kill_at_s=KILL_AT, mem_cap_bytes=CAP,
                          fits_per_seed=12, concurrency=1, solver_threads=1, worlds=['P120', 'P480'], seeds=list(SEEDS),
                          estimated_wall_s=dict(point=530, range=[450, 650]), margins=dict(primary=DELTA, exploratory=DELTA2),
                          mini009_sha256=M9_SHA256, self_sha256=me), indent=2))


def run(authorize, report_sha=None):
    import psutil
    me = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    if authorize != me:
        raise SystemExit('REFUSED: --authorize must equal the sha256 of this file (separate founder authorization and a pinned review are required)')
    if not report_sha:
        raise SystemExit('REFUSED: --report-sha256 (the reviewed fixture-report digest) is required at preflight')
    gate = fixture_gate(None, report_sha)
    if not gate['passed']:
        raise SystemExit('REFUSED: control C9: ' + str(gate['why']))
    M.require_pins(); check_seed_isolation()
    Path('run').mkdir()
    self_path = str(Path(__file__).resolve())
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', PYTHONHASHSEED='0', MINI010_EXPERIMENT='1')
    cap = min(CAP, psutil.virtual_memory().available - 500_000_000)
    child_argv = lambda P, k, anchor: [sys.executable, self_path, 'child1', str(k)] if P == PHASE1 else [sys.executable, self_path, 'child2', str(k), '--anchor', anchor]
    s = M.supervise(ORDER, child_argv, [sys.executable, self_path, 'aggregate', '--report-sha256', report_sha], 'run', mem_cap=cap, env=env, anchor_of=_anchor_of)
    print(s)


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'plan':
        plan()
    elif a[0] == 'run':
        run(a[a.index('--authorize') + 1] if '--authorize' in a else '', a[a.index('--report-sha256') + 1] if '--report-sha256' in a else None)
    elif a[0] == 'child1':
        child1(int(a[1]))
    elif a[0] == 'child2':
        child2(int(a[1]), a[a.index('--anchor') + 1] if '--anchor' in a else None)
    elif a[0] == 'aggregate':
        aggregate('.', report_sha=a[a.index('--report-sha256') + 1] if '--report-sha256' in a else None)
    elif a[0] == 'score-clean10':
        if '--expect' not in a:
            raise SystemExit('score-clean10 requires --expect SHA256 (supervisor anchor chain)')
        Path(a[4]).write_text(json.dumps(clean_arms(a[1], a[2], a[a.index('--expect') + 1], a[3], a[a.index('--perm') + 1], shift='--shift' in a), sort_keys=True) + '\n')
    else:
        raise SystemExit(__doc__)
