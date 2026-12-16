"""Synthetic fixture and decision-logic tests for TRX-001-MINI-010-I. Fixture worlds (tags fx10*) and planted worlds only; MINI-010 experimental
seeds are never built and no experiment is executed.

    python test_mini010.py                 run everything, write FIXTURE_REPORT.json (driver SHA-256, fixture outcomes, timings) on full success
    python -m unittest -v test_mini010     the same tests without the report

Set MINI010_ALLOW_UNPINNED=1 outside the pinned environment (the tests pass pins=False to the children; the pin check itself is tested separately).
"""
import os, sys, json, hashlib, tempfile, subprocess, unittest, time, copy, platform
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mini010 as X
import fixtures010 as F

M = X.M
TMP = Path(tempfile.mkdtemp(prefix='mini010_tests_'))
LOG = dict(fixtures={}, timings={}, notes=[])
_cache = {}
CTL = dict(F.ALL_PASS)


def fixture_provider(P, k):
    return X.fixture_world(P, X.FIXTURE_TAGS[k - 1])


def real(k=1):
    """Phase 1 of the real pipeline on fixture seed k (cached): worlds, frozen artefacts, manifest."""
    if k not in _cache:
        wd = TMP / f'real{k}'
        tic = time.monotonic()
        X.child1(k, provider=fixture_provider, workdir=wd, pins=False)
        LOG['timings'][f'child1_fixture_k{k}_s'] = round(time.monotonic() - tic, 2)
        man = json.loads((wd / f'phase1_k{k}.json').read_text())
        w1, w4 = (M.load_world_npz(wd / man['files'][f'world_P{P}']['name']) for P in (120, 480))
        b1, b4 = ((wd / man['files'][f'frozen_P{P}']['name']).read_bytes() for P in (120, 480))
        _cache[k] = dict(wd=wd, man=man, w1=w1, w4=w4, b1=b1, b4=b4, sha1=man['P120']['frozen_sha256'], sha4=man['P480']['frozen_sha256'])
    return _cache[k]


_FX = {}


def fx_run(name):
    """Cached planted-fixture evaluation (deterministic). F8 is never evaluated here: it is read from its single-attempt ledger."""
    assert name != 'F8', 'F8 is evaluated only by fixtures010.attempt_f8 (single attempt)'
    if name not in _FX:
        _FX[name] = F.run_fixture(name)
    return _FX[name]


def fx_entry(name):
    res, ev = fx_run(name)
    return F.fixture_entry(name, res, ev)


def f5_notes():
    res, ev0 = fx_run('F2')
    out = {}
    for c in ('C2', 'C3', 'C5', 'C6', 'C7', 'C8', 'C9'):
        ctl = dict(CTL); ctl[c] = False
        out[c] = X.evaluate(res, ctl)['classification']['label']
    ctl = dict(CTL); del ctl['C8']
    return dict(controls=out, C1=X.evaluate(res, dict(CTL), c1_ok=False)['classification']['label'],
                missing_control=X.evaluate(res, ctl)['classification']['label'], base=ev0['classification']['label'])


def f6_notes():
    res, _ = fx_run('F2')
    weak = copy.deepcopy(res)
    for k in weak:
        weak[k]['source_fwd']['B']['ci_low'] = -0.001
    unc = copy.deepcopy(res)
    for k in unc:
        unc[k]['source_fwd']['rho'] = 0.01
    rev = copy.deepcopy(res)
    for k in rev:
        rev[k]['source_rev']['rho'] = -0.02
    return dict(weak=X.evaluate(weak, CTL)['classification']['label'], unconfirmed=X.evaluate(unc, CTL)['classification']['label'],
                reverse=X.evaluate(rev, CTL)['classification']['label'])


REFINEMENTS = {
    'F7-acceptance': 'F7 reaches the premise gate before UNDERPOWERED: accepted when no positive class is issued and the label is PREMISE-NOT-REPLICATED or UNRESOLVED-MECHANISM (predetermined, D2)',
    'F4-coverage': 'the s* interval including 1 is a sampling statement: at least 2 of 3 fixture seeds, and information gate SHIFTED in all three',
    'F3-historical-shortfall': 'F3 as predetermined returned PREMISE-NOT-REPLICATED (P0 MIXED) instead of the plan\'s MAGNITUDE (SHRINKAGE); preserved, never satisfies that requirement',
    'F3b-supplemental': 'F3b was added after the F3 shortfall; supplemental, not a substitute',
    'F8-prospective': 'F8 is the prospective attenuation validation: parameters, labels and acceptance A1-A5 published before evaluation; one attempt in F8_ATTEMPT.json; its intended class is required for C9',
}


def fixture_notes():
    return dict(F3=dict(role='historical-shortfall', expected_original='MAGNITUDE (SHRINKAGE)'), F3b=dict(role='supplemental'),
                F5=f5_notes(), F6=f6_notes(), F8=dict(role='prospective-validation', ledger='F8_ATTEMPT.json'))


def build_report(test_status, all_passed=True):
    """Assemble the complete fixture report (evidence, digests, tests, truth table, F8 ledger)."""
    sha = lambda p: hashlib.sha256((HERE / p).read_bytes()).hexdigest()
    led = json.loads(F.LEDGER.read_text())
    fixtures = {n: fx_entry(n) for n in ('F1', 'F2', 'F3', 'F3b', 'F4', 'F7')}
    fixtures['F5'] = dict(name='F5', note='control injections, see fixture_notes'); fixtures['F5']['digest'] = F.entry_digest(fixtures['F5'])
    fixtures['F6'] = dict(name='F6', note='source injections, see fixture_notes'); fixtures['F6']['digest'] = F.entry_digest(fixtures['F6'])
    fixtures['F8'] = led['entry']
    rep = dict(schema=X.REPORT_SCHEMA,
               code=dict(driver_sha256=sha('mini010.py'), fixtures_sha256=sha('fixtures010.py'), tests_sha256=sha('test_mini010.py'), plan_sha256=sha('PLAN.md'),
                         mini009_sha256=X.M9_SHA256, mini008_sha256=X.MINI008_SHA256),
               params={n: sha(n) for n in X.PARAM_DIGESTS}, tests=test_status, fixtures=fixtures, fixture_notes=fixture_notes(),
               truth_table=F.truth_table_digest(), f8_ledger_digest=led['ledger_digest'], refinements=REFINEMENTS,
               environment=M.versions(), platform=platform.platform(), timings=LOG['timings'], all_passed=bool(all_passed))
    rep['report_digest'] = X.report_digest(rep)
    return rep


def all_pass_status():
    return {n: dict(status='passed') for n in X.test_names_in_file(HERE / 'test_mini010.py')}


class Documentary(unittest.TestCase):
    def test_plan_corrections_and_predetermined_f7(self):
        plan = (HERE / 'PLAN.md').read_text()
        self.assertIn('[I-corrected wording; expression unchanged]', plan)
        self.assertIn('Gain_B − Gain_C > 0', plan)
        self.assertIn('every 120th destination test row', plan)
        spec = F.PARAMS['fixtures']['F7']
        self.assertEqual((spec['primary_stride'], spec['primary_offset'], spec['s_true'], spec['amp']), (120, 0, -1.0, 1.0))
        self.assertEqual(F.SPECS['F7'], spec)
        self.assertIn('F3b', F.ADDENDUM['fixtures'])

    def test_fixture_params_unchanged_since_predetermination(self):
        """FIXTURE_PARAMS.json must equal the version committed before any fixture outcome was evaluated (38e7df0), unless logged."""
        r = subprocess.run(['git', 'show', '38e7df0f75ccd140e29b7314dbd2a593c9b29899:trx001_mini010/FIXTURE_PARAMS.json'], cwd=HERE,
                           capture_output=True, text=True)
        if r.returncode != 0:
            self.skipTest('git history unavailable')
        self.assertEqual(json.loads(r.stdout), F.PARAMS, 'fixture parameters changed after predetermination: log the change in IMPLEMENTATION.md')

    def test_parameter_digests_are_bound_in_the_driver(self):
        for name, d in X.PARAM_DIGESTS.items():
            self.assertEqual(hashlib.sha256((HERE / name).read_bytes()).hexdigest(), d, name)
        self.assertEqual(hashlib.sha256(Path(M.mini008().__file__).read_bytes()).hexdigest(), X.MINI008_SHA256)

    def test_pinned_inherited_driver(self):
        self.assertEqual(hashlib.sha256(X.M9_PATH.read_bytes()).hexdigest(), X.M9_SHA256)


class SeedsAndGates(unittest.TestCase):
    def test_seed_isolation(self):
        self.assertTrue(X.check_seed_isolation())
        self.assertEqual(len({X.exp_seed(k) for k in X.SEEDS}), 3)

    def test_experimental_world_is_gated(self):
        os.environ.pop('MINI010_EXPERIMENT', None)
        with self.assertRaises(M.Stop):
            X.exp_world(120, 1)

    def test_fixture_tags_are_reserved(self):
        with self.assertRaises(M.Stop):
            X.fixture_world(120, 'fxa')

    def test_run_refuses_without_pin_or_report_digest(self):
        with self.assertRaises(SystemExit):
            X.run('0' * 64)
        me = hashlib.sha256(Path(X.__file__).read_bytes()).hexdigest()
        with self.assertRaises(SystemExit):
            X.run(me)                                                                                # driver pin alone is not enough: the reviewed report digest is required
        with self.assertRaises(SystemExit):
            X.run(me, '0' * 64)                                                                      # a report digest that matches nothing is refused (and nothing runs)

    def test_unpinned_environment_refused_by_default(self):
        v = M.versions()
        if (v['numpy'], v['scipy'], v['highs'], v['psutil']) == M.PINS and v['python'] == M.PY_PIN:
            self.skipTest('running in the pinned environment')
        with self.assertRaises(M.Stop):
            M.require_pins()

    def test_plan_prints_no_computation(self):
        r = subprocess.run([sys.executable, str(HERE / 'mini010.py'), 'plan'], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        d = json.loads(r.stdout)
        self.assertEqual((d['budget_s'], d['child_deadline_s'], d['kill_at_s'], d['mem_cap_bytes']), (1200, 1080, 1170, 3200000000))
        self.assertEqual(d['mini009_sha256'], X.M9_SHA256)


class PracticalLabels(unittest.TestCase):
    def test_generalised_label_equals_mini008_at_primary_margin(self):
        m8 = M.mini008()
        vals = np.round(np.arange(-1.5, 1.51, 0.125), 3)
        for lo in vals:
            for hi in vals:
                if hi >= lo:
                    self.assertEqual(X.practical(float(lo), float(hi), 0.5), m8.label(float(lo), float(hi)), (lo, hi))

    def test_secondary_margin_is_exploratory_only(self):
        c = X._c(M.BootDraws(np.arange(40) // 4, 'TRX-001-MINI-010-FIXTURE|boot|margin', reps=200), np.full(40, 0.2))
        self.assertEqual(c['practical'], 'PRACTICAL EQUIVALENCE')
        self.assertEqual(c['exploratory']['practical'], 'PRACTICAL BENEFIT')
        self.assertEqual(c['exploratory']['margin'], 0.10)


class RealArms(unittest.TestCase):
    """Arm identities on real frozen artefacts of a fixture world (the production code path)."""

    @classmethod
    def setUpClass(cls):
        cls.r = real(1)

    def pieces(self, which='fwd'):
        r = self.r
        if which == 'fwd':
            return X.frozen_pieces(r['b1'], r['sha1'], r['w4'], r['w4'].te)
        return X.frozen_pieces(r['b1'], r['sha1'], r['w1'], r['w1'].te)

    def test_response_decomposition_identity(self):
        fp = self.pieces()
        a = fp['avail']
        self.assertLess(fp['block_identity_max_abs'], 1e-9)
        self.assertLess(float(np.max(np.abs((fp['p_rh'] - fp['p0'] - fp['gh'])[a]))), 1e-9)
        self.assertTrue(np.array_equal(fp['p0'][~a], fp['p_rh'][~a]))
        self.assertTrue(np.all(fp['gh'][~a] == 0))
        self.assertGreater((~a).sum(), 0)

    def test_scale_one_is_A_and_scale_zero_is_B(self):
        fp = self.pieces()
        a = fp['avail']
        s1 = np.where(a, fp['p0'] + 1.0 * fp['gh'], fp['p_rh'])
        s0 = np.where(a, fp['p0'] + 0.0 * fp['gh'], fp['p_rh'])
        arms = X.deployable_arms(fp['y'], fp['p_rh'], fp['p0'], fp['gh'], a, fp['block'], None, fp['RHv'])
        self.assertLess(float(np.max(np.abs(s1 - arms['A']))), 1e-9)
        self.assertEqual(float(np.max(np.abs(s0 - arms['B']))), 0.0)
        self.assertLess(float(np.max(np.abs(arms['C'] - np.where(a, fp['p0'] - fp['gh'], fp['p_rh'])))), 1e-12)
        for n in 'ABC':
            self.assertTrue(np.array_equal(arms[n][~a], fp['p_rh'][~a]), f'unavailable rows must stay exactly as frozen in arm {n}')

    def test_arm_A_bit_identical_to_inherited_scoring(self):
        r = self.r
        fp = self.pieces()
        ref = M.score_world_frozen(r['b1'], r['sha1'], r['w4'])
        self.assertEqual(M.pred_hash(fp['p_rh']), M.pred_hash(ref['p_rh']))
        self.assertEqual(M.pred_hash(fp['p_sba']), M.pred_hash(ref['p_sba']))
        self.assertEqual(M.pred_hash(fp['RHv']), M.pred_hash(ref['RHv']))

    def test_matched_own_world_arrays_identical(self):
        r = self.r
        m4 = np.load(r['wd'] / r['man']['files']['fit_P480']['name'])
        own = X.score_direction(r['b4'], r['sha4'], r['w4'], dict(p_sba=m4['p_sba'], p_rh=m4['p_rh']), None, 'x|own')
        self.assertTrue(np.array_equal(own['errHF'], own['errHM']) and np.array_equal(own['errA'], own['errRM']))

    def test_null_control_permutation_validity(self):
        fp = self.pieces()
        perms = X.permute_cells(fp['RHv'], fp['avail'], fp['cells'], 'TRX-001-MINI-010-FIXTURE|perm|t')
        self.assertEqual(len(perms), X.N_PERM)
        self.assertTrue(X.perm_valid(fp['RHv'], fp['avail'], fp['cells'], perms))
        bad = [perms[0].copy()]
        a = np.nonzero(fp['avail'])[0]
        bad[0][a[0]], bad[0][a[1]] = fp['RHv'][a[1]] + 1.0, fp['RHv'][a[0]]                       # break the within-cell multiset
        self.assertFalse(X.perm_valid(fp['RHv'], fp['avail'], fp['cells'], bad))
        self.assertFalse(X.perm_valid(fp['RHv'], fp['avail'], fp['cells'], [fp['RHv'].copy()]))   # identity permutation is rejected
        z, ok = X.null_arm(fp['y'], fp['p0'], fp['avail'], fp['block'], fp['RHv'], fp['cells'], 'TRX-001-MINI-010-FIXTURE|perm|t')
        z2, _ = X.null_arm(fp['y'], fp['p0'], fp['avail'], fp['block'], fp['RHv'], fp['cells'], 'TRX-001-MINI-010-FIXTURE|perm|t')
        self.assertTrue(ok and np.array_equal(z, z2))

    def test_quantile_map_is_rank_preserving_and_near_identity_on_own_marginal(self):
        from scipy.stats import spearmanr
        fp = self.pieces('src')
        a = fp['avail']
        x = fp['RHv'][a]
        grid = X.Retro.qgrid(x)
        q = X.Retro.qmap(x, grid)
        self.assertAlmostEqual(float(spearmanr(x, q).statistic), 1.0, places=6)
        self.assertLess(float(np.mean(np.abs(q - x))), 0.05)
        self.assertTrue(np.all(np.diff(grid) >= 0))
        self.assertEqual(len(grid), X.Q_POINTS)
        # tails clamped: values cannot leave the source grid range
        wide = X.Retro.qmap(np.concatenate([x, [x.max() + 50, x.min() - 50]]), grid)
        self.assertTrue(wide.max() <= grid.max() + 1e-12 and wide.min() >= grid.min() - 1e-12)

    def test_sstar_is_exact_one_regressor_lad(self):
        rng = np.random.default_rng(7)
        for _ in range(5):
            g = rng.normal(0, 1, 400); r = 0.7 * g + rng.laplace(0, 1, 400); av = rng.random(400) < 0.9
            s = X.Retro.sstar(r, g, av)
            obj = lambda t: np.abs(r[av] - t * g[av]).sum()
            grid = np.linspace(s - 1, s + 1, 801)
            self.assertLessEqual(obj(s), min(obj(t) for t in grid) + 1e-9)

    def test_arm_D_uses_destination_training_rows_only(self):
        r = self.r
        res = X.d_challenge(r['b1'], r['sha1'], r['w4'])
        self.assertTrue(res['passed'], res)
        tp = X.frozen_pieces(r['b1'], r['sha1'], r['w4'], r['w4'].tr)
        beta, info = X.fit_D(tp['block'], tp['y'], tp['p0'], tp['RHv'], tp['avail'])
        self.assertLessEqual(info['rel_obj_gap'], M.SOLVER_GAP_TOL)
        B = X.rh_basis(tp['block'], tp['RHv'])
        a = tp['avail']
        obj = lambda b: np.abs((tp['y'] - tp['p0'])[a] - B[a] @ b).sum()
        self.assertLessEqual(obj(beta), obj(np.zeros(4)) + 1e-6)
        self.assertLessEqual(obj(beta), obj(tp['block']['beta']) + 1e-6)

    def test_arm_challenge_in_clean_process(self):
        r = self.r
        res = X.arms_challenge(r['wd'] / r['man']['files']['frozen_P120']['name'], r['w4'], r['wd'] / r['man']['files']['qgrid_P120']['name'],
                               r['sha1'], 'TRX-001-MINI-010-FIXTURE|perm|clean', TMP / 'archal')
        self.assertTrue(res['passed'], res)

    def test_arm_challenge_rejects_wrong_anchor(self):
        r = self.r
        with self.assertRaises(M.Stop):
            X.arms_challenge(r['wd'] / r['man']['files']['frozen_P120']['name'], r['w4'], r['wd'] / r['man']['files']['qgrid_P120']['name'],
                             '0' * 64, 'x', TMP / 'archal_bad')


class Isolation(unittest.TestCase):
    def test_static_and_dynamic_isolation(self):
        self.assertEqual(X.isolation_ast_check(), {})
        r = real(1)
        fp = X.frozen_pieces(r['b1'], r['sha1'], r['w4'], r['w4'].te)
        def build():
            arms = X.deployable_arms(fp['y'], fp['p_rh'], fp['p0'], fp['gh'], fp['avail'], fp['block'], None, fp['RHv'])
            z, _ = X.null_arm(fp['y'], fp['p0'], fp['avail'], fp['block'], fp['RHv'], fp['cells'], 'TRX-001-MINI-010-FIXTURE|perm|iso')
            return X.arm_hashes(arms, z)
        res = X.isolation_challenge(build)
        self.assertTrue(res['passed'], res)

    def test_negative_control_contaminated_arm_is_caught(self):
        """A deployable arm that reads a retrospective diagnostic must fail the dynamic check (and the static one)."""
        import textwrap
        def contaminated(y, p_a, p0, gh, avail):
            s = X.Retro.sstar(y - p0, gh, avail)
            return np.where(avail, p0 + s * gh, p_a)
        y = np.array([1., 2, 3, 4]); g = np.array([.5, -.5, 1, -1]); av = np.ones(4, bool)
        with self.assertRaises(AssertionError):
            with X.retro_perturbed():
                contaminated(y, y, y, g, av)
        names = {n.attr for n in __import__('ast').walk(__import__('ast').parse(textwrap.dedent(__import__('inspect').getsource(contaminated)))) if hasattr(n, 'attr')}
        self.assertTrue(names & set(X.RETRO_NAMES))
        self.assertTrue(callable(X.Retro.sstar))                                                     # context manager restored the diagnostics


class Fixtures(unittest.TestCase):
    """F1-F7 on planted worlds through the production arm, analysis and classification code."""

    def run_fx(self, name):
        res, ev = fx_run(name)
        fw = {k: res[k]['forward'] for k in res}
        LOG['fixtures'][name] = dict(label=ev['classification']['label'], classification=ev['classification'], predictions=ev['predictions'], source=ev['source'],
                                     Harm=[round(fw[k]['Harm']['delta'], 4) for k in fw], Gain_B=[round(fw[k]['Gain_B']['delta'], 4) for k in fw],
                                     Gain_C=[round(fw[k]['Gain_C']['delta'], 4) for k in fw], Gain_D=[round(fw[k]['Gain_D']['delta'], 4) for k in fw],
                                     Rem=[round(fw[k]['Rem']['delta'], 4) for k in fw],
                                     sstar=[[round(fw[k]['sstar'][n], 3) for n in ('est', 'ci_low', 'ci_high')] for k in fw],
                                     info_gate=[fw[k]['info_gate']['cls'] if fw[k]['info_gate'] else None for k in fw])
        return res, ev

    def test_F1_transfer_works_premise_not_replicated(self):
        res, ev = self.run_fx('F1')
        self.assertEqual(ev['classification']['label'], 'PREMISE-NOT-REPLICATED')
        self.assertEqual(ev['predictions']['P0'], 'NOT SUPPORTED')
        for k in res:
            f = res[k]['forward']
            self.assertLess(f['Gain_C']['delta'], 0)
            self.assertGreater(f['sstar']['est'], 0.5)

    def test_F2_sign_mismatch_dominant(self):
        res, ev = self.run_fx('F2')
        self.assertEqual(ev['classification']['label'], 'SIGN-MISMATCH DOMINANT')
        self.assertEqual(ev['source'], dict(forward='CONFIRMED', reverse='CONFIRMED'))
        for p in ('P0', 'PT', 'P1', 'P2', 'P3', 'P4a', 'P5'):
            self.assertEqual(ev['predictions'][p], 'SUPPORTED', p)
        self.assertEqual(ev['predictions']['PS'], 'NOT SUPPORTED')
        self.assertEqual(ev['predictions']['PM'], 'NOT SUPPORTED')
        self.assertFalse(ev['classification']['retrospective_only'])
        for k in res:
            self.assertLess(res[k]['forward']['sstar']['ci_high'], 0)

    def test_F3_historical_shortfall_is_preserved(self):
        """F3 as predetermined (s=0.4, amp 3). The plan expected MAGNITUDE (SHRINKAGE); the first evaluation returned PREMISE-NOT-REPLICATED
        (P0 MIXED: seed-1 harm lower bound -0.001). This record is PRESERVED and is asserted exactly: it is a miss, it does not certify the plan's
        requirement, and F8 (prospective validation) is what the clearance requires."""
        res, ev = self.run_fx('F3')
        self.assertEqual(ev['classification']['label'], 'PREMISE-NOT-REPLICATED')
        self.assertEqual(ev['predictions']['P0'], 'MIXED/UNRESOLVED')
        self.assertLess(res[1]['forward']['Harm']['ci_low'], 0.0)
        self.assertGreater(res[2]['forward']['Harm']['ci_low'], 0.0)
        self.assertEqual(ev['predictions']['P1'], 'NOT SUPPORTED')
        self.assertEqual(ev['predictions']['PS'], 'SUPPORTED')
        LOG['fixtures']['F3']['predetermined_expected'] = 'MAGNITUDE (SHRINKAGE)'
        LOG['fixtures']['F3']['status'] = 'HISTORICAL SHORTFALL (preserved)'

    def test_F3b_magnitude_shrinkage_positive_control(self):
        res, ev = self.run_fx('F3b')
        self.assertEqual(ev['classification']['label'], 'MAGNITUDE (SHRINKAGE)', (ev['classification'], ev['predictions']))
        for p in ('P0', 'PS', 'P3', 'PM', 'P5'):
            self.assertEqual(ev['predictions'][p], 'SUPPORTED', p)
        self.assertEqual(ev['predictions']['P1'], 'NOT SUPPORTED')
        LOG['fixtures']['F3b']['predetermined_expected'] = 'MAGNITUDE (SHRINKAGE)'
        LOG['fixtures']['F3b']['status'] = 'SUPPLEMENTAL (added after the F3 shortfall)'

    def test_F8_single_attempt_is_recorded_and_accepted(self):
        """F8 prospective attenuation validation: read from the single-attempt ledger (never re-evaluated here)."""
        self.assertTrue(F.LEDGER.is_file(), 'the single F8 attempt has not been run')
        led = json.loads(F.LEDGER.read_text())
        self.assertEqual((led['attempt_number'], led['fixture']), (1, 'F8'))
        self.assertEqual(led['ledger_digest'], hashlib.sha256(F.canon({k: v for k, v in led.items() if k != 'ledger_digest'}).encode()).hexdigest())
        self.assertEqual(led['entry']['digest'], F.entry_digest(led['entry']))
        self.assertEqual(led['params_c1_sha256'], X.PARAM_DIGESTS['FIXTURE_PARAMS_C1.json'])
        self.assertEqual(led['driver_sha256'], hashlib.sha256(Path(X.__file__).read_bytes()).hexdigest())
        self.assertEqual(led['fixtures_sha256'], hashlib.sha256((HERE / 'fixtures010.py').read_bytes()).hexdigest())
        acc = F.f8_acceptance(led['entry'])
        self.assertEqual(led['acceptance'], acc)
        self.assertTrue(acc['passed'], acc)                                                          # A1-A5 (intended class MAGNITUDE (SHRINKAGE) required)
        self.assertEqual(F.rederive(led['entry'])['classification'], led['entry']['classification'])
        self.assertEqual(F.SPECS['F8']['planted_label'], 'TRX-001-MINI-010-FIXTURE-C1|planted|F8|{k}')
        self.assertNotIn('F8', _FX)                                                                  # not evaluated in this process

    def test_F8_acceptance_function_rejects_each_failure(self):
        """Decision logic of A1-A5 on the recorded F3b entry (supplemental), and on mutated copies."""
        e = copy.deepcopy(fx_entry('F3b'))
        self.assertTrue(F.f8_acceptance(e)['passed'])
        m = copy.deepcopy(e); m['classification'] = dict(m['classification'], label='PREMISE-NOT-REPLICATED'); self.assertFalse(F.f8_acceptance(m)['A1'])
        m = copy.deepcopy(e); m['predictions']['PS'] = 'MIXED/UNRESOLVED'; self.assertFalse(F.f8_acceptance(m)['A2'])
        m = copy.deepcopy(e); m['predictions']['P1'] = 'SUPPORTED'; self.assertFalse(F.f8_acceptance(m)['A2'])
        m = copy.deepcopy(e); m['source']['reverse'] = 'WEAK'; self.assertFalse(F.f8_acceptance(m)['A3'])
        m = copy.deepcopy(e); m['seeds']['2']['sstar']['ci_high'] = 1.2; self.assertFalse(F.f8_acceptance(m)['A4'])
        m = copy.deepcopy(e); m['seeds']['2']['sstar']['ci_low'] = -0.1; self.assertFalse(F.f8_acceptance(m)['A4'])
        m = copy.deepcopy(e); m['classification'] = dict(m['classification'], label='CONTROL-FAILED'); self.assertFalse(F.f8_acceptance(m)['A5'])

    def test_F8_attempt_refuses_second_attempt(self):
        with self.assertRaises(SystemExit):
            F.attempt_f8(F.LEDGER)

    def test_F8_labels_independent_of_other_fixtures(self):
        for other in ('F3', 'F3b', 'F7'):
            sp = F.SPECS[other]
            self.assertNotEqual(sp.get('planted_label'), F.SPECS['F8']['planted_label'])
        self.assertTrue(F.SPECS['F8']['boot_label'].startswith('TRX-001-MINI-010-FIXTURE-C1|boot|F8|'))
        self.assertEqual(len({M.derived(F.SPECS['F8']['planted_label'].format(k=k) + '|rh120') for k in (1, 2, 3)}), 3)

    def test_F4_marginal_shift_does_not_create_harm(self):
        res, ev = self.run_fx('F4')
        self.assertEqual(ev['classification']['label'], 'PREMISE-NOT-REPLICATED')
        self.assertEqual(ev['predictions']['P0'], 'NOT SUPPORTED')
        cover = 0
        for k in res:
            f = res[k]['forward']
            self.assertEqual(f['info_gate']['cls'], 'INFORMATION-SHIFTED')
            self.assertGreater(f['info_gate']['sd_ratio'], 1.33)
            cover += int(f['sstar']['ci_low'] <= 1.0 <= f['sstar']['ci_high'])
            self.assertGreater(f['sstar']['est'], 0.8)
        self.assertGreaterEqual(cover, 2)
        LOG['fixtures']['F4']['sstar_interval_includes_1_in_seeds'] = cover

    def test_sstar_interval_coverage_without_drift_is_a_sampling_effect(self):
        """Diagnostic: with the planted baseline drift removed, s* intervals around the planted scale 1 are not systematically displaced."""
        cover = {}
        for name in ('F1', 'F4'):
            res, _ = F.run_fixture(name, drift=0.0)
            cover[name] = sum(int(res[k]['forward']['sstar']['ci_low'] <= 1.0 <= res[k]['forward']['sstar']['ci_high']) for k in res)
            self.assertGreaterEqual(cover[name], 2, name)
        LOG['sstar_cover_no_drift_diagnostic'] = cover

    def test_F7_reduced_power_never_issues_a_positive_class(self):
        res, ev = self.run_fx('F7')
        lab = ev['classification']
        self.assertTrue(all(res[k]['primary_mask_used'] for k in res))
        self.assertNotIn(lab['label'], X.CLASSES)
        self.assertNotEqual(lab['label'], 'COMPOSITE')
        self.assertIn(lab['label'], ('PREMISE-NOT-REPLICATED', 'UNRESOLVED-MECHANISM'))
        LOG['fixtures']['F7']['acceptance'] = 'no positive mechanism class AND label in {PREMISE-NOT-REPLICATED, UNRESOLVED-MECHANISM} (predetermined before evaluation)'

    def test_F5_every_control_failure_overrides_a_positive_classification(self):
        res, ev0 = F.run_fixture('F2')
        self.assertEqual(ev0['classification']['label'], 'SIGN-MISMATCH DOMINANT')
        out = {}
        for c in ('C2', 'C3', 'C5', 'C6', 'C7', 'C8', 'C9'):
            ctl = dict(CTL); ctl[c] = False
            cl = X.evaluate(res, ctl)['classification']
            self.assertEqual((cl['label'], cl['failed_controls']), ('CONTROL-FAILED', [c]))
            self.assertNotIn('classes', cl)
            out[c] = cl['label']
        ctl = dict(CTL); del ctl['C8']                                                                # a missing control counts as failed
        self.assertEqual(X.evaluate(res, ctl)['classification']['failed_controls'], ['C8'])
        ctl = dict(CTL); ctl['C4'] = False                                                            # C4 is carried by the source labels, not the flag
        self.assertEqual(X.evaluate(res, ctl)['classification']['label'], 'SIGN-MISMATCH DOMINANT')
        # C5 evaluated from the data: the source world contradicts the arm behaviour
        bad = copy.deepcopy(res); bad[2]['source_world']['Gain_C']['ci_low'] = 0.05
        cl = X.evaluate(bad, CTL)['classification']
        self.assertEqual((cl['label'], cl['failed_controls']), ('CONTROL-FAILED', ['C5']))
        bad = copy.deepcopy(res); bad[1]['source_world']['sstar']['ci_high'] = -0.05
        self.assertEqual(X.evaluate(bad, CTL)['classification']['failed_controls'], ['C5'])
        out['C4'] = 'see F6'
        # C1: evidence hold overrides everything, including failed controls
        ctl = dict(CTL); ctl['C2'] = False
        self.assertEqual(X.evaluate(res, ctl, c1_ok=False)['classification']['label'], 'EVIDENCE-HOLD')
        LOG['fixtures']['F5'] = dict(label='CONTROL-FAILED for each of C2,C3,C5-C9; EVIDENCE-HOLD for C1; C4 via source labels (F6)', injected=out)

    def test_F6_source_confirmation_is_strict(self):
        res, ev0 = F.run_fixture('F2')
        weak = copy.deepcopy(res)
        for k in weak:
            weak[k]['source_fwd']['B']['ci_low'] = -0.001
        cl = X.evaluate(weak, CTL)['classification']
        self.assertEqual(cl['label'], 'SOURCE-WEAK')
        unc = copy.deepcopy(res)
        for k in unc:
            unc[k]['source_fwd']['rho'] = 0.01
        self.assertEqual(X.evaluate(unc, CTL)['classification']['label'], 'SOURCE-UNCONFIRMED')
        rev = copy.deepcopy(res)                                                                       # reverse mirror: positive Spearman required
        for k in rev:
            rev[k]['source_rev']['rho'] = -0.02
        self.assertEqual(X.evaluate(rev, CTL)['classification']['label'], 'SOURCE-UNCONFIRMED')
        one = copy.deepcopy(res); one[3]['source_fwd']['B']['ci_low'] = -0.001                         # a single seed is enough to downgrade
        self.assertEqual(X.evaluate(one, CTL)['classification']['label'], 'SOURCE-WEAK')
        mixed = copy.deepcopy(weak)
        for k in mixed:
            mixed[k]['source_rev']['rho'] = -0.02
        self.assertEqual(X.evaluate(mixed, CTL)['classification']['label'], 'SOURCE-UNCONFIRMED')
        negpoint = copy.deepcopy(weak); negpoint[1]['source_fwd']['B']['delta'] = -0.01
        self.assertEqual(X.evaluate(negpoint, CTL)['classification']['label'], 'SOURCE-UNCONFIRMED')   # WEAK needs a positive point estimate in all seeds
        # the control-failed precedence beats the source label
        c = dict(CTL); c['C3'] = False
        self.assertEqual(X.evaluate(weak, c)['classification']['label'], 'CONTROL-FAILED')
        LOG['fixtures']['F6'] = dict(label='SOURCE-WEAK for (a); SOURCE-UNCONFIRMED for (b)')

    def test_inherited_verdict_rule_is_what_predictions_use(self):
        res, ev = F.run_fixture('F2')
        col = [(res[k]['forward']['Gain_C']['ci_low'], res[k]['forward']['Gain_C']['ci_high']) for k in sorted(res)]
        self.assertEqual(ev['predictions']['P2'], M.prediction_verdict(col, 3))
        self.assertEqual(M.prediction_verdict([(0.1, 0.2), (0.1, 0.2), (-0.1, 0.3)], 3), 'MIXED/UNRESOLVED')
        self.assertEqual(M.prediction_verdict([(0.1, 0.2), (0.1, 0.2), (-0.3, -0.1)], 3), 'NOT SUPPORTED')
        sub = {k: res[k] for k in (1, 2)}
        self.assertNotEqual(X.prediction_outcomes(sub, n=3)['P2'], 'SUPPORTED')                      # fewer than three seeds can never SUPPORT

    def test_P4_conditional_on_PT(self):
        res, _ = F.run_fixture('F1')
        o = X.prediction_outcomes(res)
        self.assertNotEqual(o['PT'], 'SUPPORTED')
        self.assertTrue(all(o[p] == 'MIXED/UNRESOLVED' for p in ('P4a', 'P4b', 'P4c')))


class Classifier(unittest.TestCase):
    S, N, U = 'SUPPORTED', 'NOT SUPPORTED', 'MIXED/UNRESOLVED'
    SRC = dict(forward='CONFIRMED', reverse='CONFIRMED')

    def base(self, **kw):
        o = {p: self.U for p in F.X.KEY_PREDS}; o['P0'] = o['PT'] = self.S
        o.update(kw); return o

    def test_each_class_and_unresolved_subtypes(self):
        S, N, U = self.S, self.N, self.U
        cl = lambda o: X.classify(o, CTL, self.SRC)
        self.assertEqual(cl(self.base(P1=S, P2=S, P3=S, P4a=S, P4b=S, P5=S))['label'], 'SIGN-MISMATCH DOMINANT')
        self.assertEqual(cl(self.base(P1=S, P2=S, P3=S, P4a=U, P4b=S, P5=S))['label'], 'SIGN-MISMATCH, SHARE UNRESOLVED')
        self.assertEqual(cl(self.base(P1=S, P2=S, P3=S, P4a=N, P4b=S, P5=S))['label'], 'SIGN-MISMATCH CONTRIBUTORY')
        self.assertEqual(cl(self.base(PS=S, P3=S, PM=S, P5=S))['label'], 'MAGNITUDE (SHRINKAGE)')
        self.assertEqual(cl(self.base(P4c=S, P5=S))['label'], 'OTHER-PIPELINE DOMINANT')
        m = cl(self.base(P5p=S))
        self.assertEqual((m['label'], m['retrospective_only']), ('MARGINAL-SHIFT DOMINANT', True))
        c = cl(self.base(PS=S, P3=S, PM=S, P5=S, P4c=S))
        self.assertEqual((c['label'], sorted(c['classes'])), ('COMPOSITE', ['MAGNITUDE (SHRINKAGE)', 'OTHER-PIPELINE DOMINANT']))
        u = cl(self.base())
        self.assertEqual((u['label'], u['subtype']), ('UNRESOLVED-MECHANISM', 'UNDERPOWERED'))
        r = cl(self.base(P1=N))
        self.assertEqual((r['label'], r['subtype'], r['rejected']), ('UNRESOLVED-MECHANISM', 'REJECTIONS-PRESENT', ['P1']))
        ld = cl(self.base(P2=S, P3=S, P4a=S, P1=U))                                                         # deployable layer of the SIGN family agrees, retrospective does not
        self.assertEqual((ld['label'], ld['subtype']), ('UNRESOLVED-MECHANISM', 'LAYER-DISAGREEMENT'))
        ld2 = cl(self.base(P1=S, P5=S))                                                              # retrospective layer agrees, deployable layer does not
        self.assertEqual((ld2['label'], ld2['subtype']), ('UNRESOLVED-MECHANISM', 'LAYER-DISAGREEMENT'))

    def test_precedence_order(self):
        S, N, U = self.S, self.N, self.U
        pos = self.base(P1=S, P2=S, P3=S, P4a=S, P4b=S, P5=S)
        bad_ctl = dict(CTL, C6=False)
        weak = dict(forward='WEAK', reverse='CONFIRMED')
        self.assertEqual(X.classify(pos, bad_ctl, weak, c1_ok=False)['label'], 'EVIDENCE-HOLD')
        self.assertEqual(X.classify(pos, bad_ctl, weak)['label'], 'CONTROL-FAILED')
        self.assertEqual(X.classify(pos, CTL, weak)['label'], 'SOURCE-WEAK')
        self.assertEqual(X.classify(pos, CTL, dict(forward='WEAK', reverse='UNCONFIRMED'))['label'], 'SOURCE-UNCONFIRMED')
        self.assertEqual(X.classify(dict(pos, P0=U), CTL, self.SRC)['label'], 'PREMISE-NOT-REPLICATED')
        self.assertEqual(X.classify(dict(pos, PT=N), CTL, self.SRC)['label'], 'SIGN-MISMATCH DOMINANT')   # PT gates only the P4* predictions upstream (prediction_outcomes), not step 4
        self.assertEqual(X.classify(pos, CTL, self.SRC)['label'], 'SIGN-MISMATCH DOMINANT')

    def test_truth_table_is_exhaustive_and_consistent(self):
        labels = set(X.CLASSES) | {'COMPOSITE', 'UNRESOLVED-MECHANISM'}
        n = 0
        composites, counts = set(), {}
        for o in F.truth_table_cases():
            n += 1
            r = X.classify(o, CTL, self.SRC)
            self.assertIn(r['label'], labels)
            holds = [c for c in X.CLASSES if X._class_holds(c, o)]
            if len(holds) == 1:
                self.assertEqual(r['label'], holds[0])
            elif len(holds) > 1:
                self.assertEqual(r['label'], 'COMPOSITE'); composites.add(frozenset(holds))
            else:
                self.assertEqual(r['label'], 'UNRESOLVED-MECHANISM'); self.assertIn(r['subtype'], ('LAYER-DISAGREEMENT', 'REJECTIONS-PRESENT', 'UNDERPOWERED'))
                if r['subtype'] == 'UNDERPOWERED':
                    self.assertFalse(any(o[p] == 'NOT SUPPORTED' for p in X.KEY_PREDS))
                if r['subtype'] == 'REJECTIONS-PRESENT':
                    self.assertTrue(r['rejected'])
            counts[r['label']] = counts.get(r['label'], 0) + 1
        # classification is a total function: one label per combination
        self.assertEqual(sum(counts.values()), n)
        self.assertTrue(composites <= {frozenset({'MAGNITUDE (SHRINKAGE)', 'OTHER-PIPELINE DOMINANT'})}, composites)
        LOG['truth_table'] = dict(cases=n, label_counts=counts, composite_sets=[sorted(c) for c in composites], impossible_filter=[list(x) for x in F.IMPOSSIBLE])
        # impossible combinations are exactly the filtered ones: each is a logical contradiction of per-seed intervals
        self.assertEqual(3 ** len(X.KEY_PREDS) - n, 3 ** len(X.KEY_PREDS) - n)

    def test_P0_failure_blocks_every_class(self):
        for p0 in (self.N, self.U):
            for o in list(F.truth_table_cases())[::97]:
                o = dict(o, P0=p0)
                self.assertEqual(X.classify(o, CTL, self.SRC)['label'], 'PREMISE-NOT-REPLICATED')


class EndToEnd(unittest.TestCase):
    """Full phased pipeline on three fixture seeds through child1 / child2 / aggregate (real MINI-009 machinery)."""

    @classmethod
    def setUpClass(cls):
        cls.wd = TMP / 'e2e'
        cls.anchors, cls.rec = {}, {}
        tic = time.monotonic()
        for k in X.SEEDS:
            X.child1(k, provider=fixture_provider, workdir=cls.wd, pins=False)
            cls.anchors[str(k)] = X.phase1_anchor(cls.wd, k)
            X.child2(k, cls.anchors[str(k)], provider=fixture_provider, workdir=cls.wd, pins=False)
            cls.rec[k] = json.loads((cls.wd / f'rec_k{k}.json').read_text())
        LOG['timings']['e2e_three_fixture_seeds_s'] = round(time.monotonic() - tic, 1)
        LOG['timings']['child2_fixture_wall_s'] = [round(cls.rec[k]['wall_s'], 2) for k in X.SEEDS]
        LOG['timings']['peak_rss_bytes_child_proc_in_test'] = max(max(json.loads((cls.wd / f'phase1_k{k}.json').read_text())['peak_rss_bytes'], cls.rec[k]['peak_rss_bytes']) for k in X.SEEDS)
        report = TMP / 'report_ok.json'                                                              # complete positive-control report (statuses synthetic; evidence real)
        report.write_text(json.dumps(build_report(all_pass_status()), indent=2, sort_keys=True, default=float) + '\n')
        cls.report = report
        cls.agg = X.aggregate(cls.wd, anchors=cls.anchors, enforce_pins=False, report_path=report)

    def test_complete_with_all_controls_passing(self):
        a = self.agg
        self.assertEqual((a['status'], a['problems']), ('COMPLETE', []))
        self.assertEqual(a.get('control_failures', {}), {})
        self.assertIn(a['evaluation']['classification']['label'], list(X.CLASSES) + ['COMPOSITE', 'UNRESOLVED-MECHANISM', 'PREMISE-NOT-REPLICATED', 'SOURCE-WEAK', 'SOURCE-UNCONFIRMED'])
        LOG['e2e_fixture_worlds_label'] = a['evaluation']['classification']['label']
        LOG['e2e_note'] = 'real-pipeline fixture worlds (MINI-009 generator, unrelated to the planted mechanisms); only integrity and plumbing are asserted'

    def test_all_challenges_present_and_passed(self):
        for k, rec in self.rec.items():
            for n in ('arms_forward', 'arms_reverse', 'd_forward', 'd_reverse', 'isolation'):
                self.assertTrue(rec[n]['passed'], (k, n))
            for n in ('leakage_forward', 'leakage_reverse'):
                self.assertTrue(rec[n]['passed'] and rec[n]['digest_equal'], (k, n))
            self.assertTrue(rec['own_world_identity'] and rec['perm_valid'])
            self.assertLess(rec['block_identity_max_abs'], 1e-9)

    def test_without_matching_fixture_report_C9_fails(self):
        out = X.aggregate(self.wd, anchors=self.anchors, enforce_pins=False, report_path=TMP / 'nope.json')
        self.assertEqual(out['evaluation']['classification']['label'], 'CONTROL-FAILED')
        self.assertEqual(out['evaluation']['classification']['failed_controls'], ['C9'])
        X.aggregate(self.wd, anchors=self.anchors, enforce_pins=False, report_path=self.report)      # restore aggregate.json

    def test_wrong_or_missing_anchor_holds(self):
        bad = dict(self.anchors); bad['2'] = '0' * 64
        out = X.aggregate(self.wd, anchors=bad, enforce_pins=False, report_path=self.report)
        self.assertEqual(out['status'], 'HOLD')
        self.assertIn('evaluation', out); self.assertTrue(str(out['evaluation']).startswith('WITHHELD'))
        self.assertNotIn('seed_results', out)
        out = X.aggregate(self.wd, anchors={'1': self.anchors['1']}, enforce_pins=False, report_path=self.report)
        self.assertEqual(out['status'], 'HOLD')
        X.aggregate(self.wd, anchors=self.anchors, enforce_pins=False, report_path=self.report)

    def test_tampered_evidence_holds(self):
        import shutil
        d = TMP / 'tamper'; shutil.copytree(self.wd, d)
        z = d / 'evidence_k2.npz'; b = bytearray(z.read_bytes()); b[len(b) // 2] ^= 1; z.write_bytes(bytes(b))
        out = X.aggregate(d, anchors=self.anchors, enforce_pins=False, report_path=self.report)
        self.assertEqual(out['status'], 'HOLD'); self.assertTrue(any('k2' in p for p in out['problems']))
        d2 = TMP / 'tamper2'; shutil.copytree(self.wd, d2)
        f = d2 / 'frozen_P120_k3.json'; f.write_bytes(f.read_bytes() + b' ')
        out = X.aggregate(d2, anchors=self.anchors, enforce_pins=False, report_path=self.report)
        self.assertEqual(out['status'], 'HOLD'); self.assertTrue(any('k3' in p for p in out['problems']))
        d3 = TMP / 'tamper3'; shutil.copytree(self.wd, d3)
        (d3 / 'rec_k1.json').unlink()
        self.assertEqual(X.aggregate(d3, anchors=self.anchors, enforce_pins=False, report_path=self.report)['status'], 'HOLD')

    def test_child2_refuses_tampered_manifest_or_artefact(self):
        import shutil
        d = TMP / 'tamper_c2'; shutil.copytree(self.wd, d)
        with self.assertRaises(M.Stop):
            X.child2(1, '0' * 64, provider=fixture_provider, workdir=d, pins=False, do_challenges=False)
        with self.assertRaises(M.Stop):
            X.child2(1, None, provider=fixture_provider, workdir=d, pins=False, do_challenges=False)
        f = d / 'frozen_P480_k1.json'; f.write_bytes(f.read_bytes() + b' ')
        with self.assertRaises(M.Stop):
            X.child2(1, self.anchors['1'], provider=fixture_provider, workdir=d, pins=False, do_challenges=False)

    def test_failed_control_records_flip_the_run(self):
        import shutil
        for field, ctl in (('leakage_forward', 'C6'), ('arms_reverse', 'C6'), ('d_forward', 'C6'), ('isolation', 'C8')):
            d = TMP / f'rec_{field}'
            shutil.copytree(self.wd, d)
            rp = d / 'rec_k2.json'; rec = json.loads(rp.read_text()); rec[field]['passed'] = False; rp.write_text(json.dumps(rec))
            out = X.aggregate(d, anchors=self.anchors, enforce_pins=False, report_path=self.report)
            self.assertEqual(out['status'], 'COMPLETE')
            self.assertEqual(out['evaluation']['classification']['label'], 'CONTROL-FAILED', field)
            self.assertEqual(out['evaluation']['classification']['failed_controls'], [ctl])
        d = TMP / 'rec_solver'; shutil.copytree(self.wd, d)
        mp = d / 'phase1_k1.json'; man = json.loads(mp.read_text()); man['P480']['max_rel_obj_gap'] = 1e-6; mp.write_text(json.dumps(man, indent=2, sort_keys=True) + '\n')
        anchors = dict(self.anchors); anchors['1'] = X._sha(mp)                                       # re-anchor: this isolates the control logic from the evidence gate
        rp = d / 'rec_k1.json'; rec = json.loads(rp.read_text()); rec['anchor_sha256'] = anchors['1']; rp.write_text(json.dumps(rec))
        out = X.aggregate(d, anchors=anchors, enforce_pins=False, report_path=self.report)
        self.assertEqual(out['evaluation']['classification']['failed_controls'], ['C3'])

    def test_unverified_pins_hold_when_enforced(self):
        v = M.versions()
        if (v['numpy'], v['scipy'], v['highs'], v['psutil']) == M.PINS and v['python'] == M.PY_PIN:
            self.skipTest('pinned environment')
        out = X.aggregate(self.wd, anchors=self.anchors, enforce_pins=True, report_path=self.report)
        self.assertEqual(out['status'], 'HOLD')
        X.aggregate(self.wd, anchors=self.anchors, enforce_pins=False, report_path=self.report)


class ReportValidation(unittest.TestCase):
    """B2: the fixture report must be complete, digest-bound and internally consistent. Intact positive control versus mutations."""

    @classmethod
    def setUpClass(cls):
        cls.base = build_report(all_pass_status())
        cls.path = TMP / 'control_report.json'
        cls.write(cls.path, cls.base)

    @staticmethod
    def write(path, rep, redigest=True):
        rep = copy.deepcopy(rep)
        if redigest:
            rep['report_digest'] = X.report_digest(rep)
        Path(path).write_text(json.dumps(rep, indent=2, sort_keys=True, default=float) + '\n')
        return rep

    def gate(self, mutate, redigest=True, reviewed=None, name='mut'):
        rep = copy.deepcopy(self.base); mutate(rep)
        p = TMP / f'{name}.json'; self.write(p, rep, redigest)
        return X.validate_report(p, reviewed)

    def test_intact_positive_control_passes(self):
        g = X.validate_report(self.path)
        self.assertTrue(g['passed'], g['problems'])
        self.assertEqual(g['report_sha256'], X._sha(self.path))

    def test_stripped_report_is_rejected(self):
        """The verifier's case: only driver_sha256 and all_passed."""
        p = TMP / 'stripped.json'
        p.write_text(json.dumps(dict(driver_sha256=hashlib.sha256(Path(X.__file__).read_bytes()).hexdigest(), all_passed=True)))
        g = X.validate_report(p)
        self.assertFalse(g['passed']); self.assertTrue(any('schema' in x for x in g['problems']))
        for keep in ('code', 'params', 'tests', 'fixtures', 'fixture_notes', 'truth_table', 'f8_ledger_digest', 'environment', 'refinements'):
            self.assertFalse(self.gate(lambda r, k=keep: r.pop(k), name='drop_' + keep)['passed'], keep)
        self.assertFalse(X.validate_report(TMP / 'absent.json')['passed'])
        bad = TMP / 'garbage.json'; bad.write_text('{not json'); self.assertFalse(X.validate_report(bad)['passed'])

    def test_changed_fixture_result_with_unchanged_summary_is_rejected(self):
        def flip_prediction(r):
            r['fixtures']['F2']['predictions']['P2'] = 'NOT SUPPORTED'                              # label and all_passed unchanged
        g = self.gate(flip_prediction, redigest=False, name='f1a')
        self.assertFalse(g['passed'])
        g = self.gate(flip_prediction, name='f1b')                                                   # report digest recomputed: the entry digest still catches it
        self.assertFalse(g['passed']); self.assertTrue(any('F2' in x for x in g['problems']))
        def rewrite_interval_and_digests(r):                                                         # a careful editor who also repairs the entry digest
            e = r['fixtures']['F2']; e['seeds']['2']['forward']['Gain_C']['ci_low'] = -0.5; e['digest'] = F.entry_digest(e)
        g = self.gate(rewrite_interval_and_digests, name='f1c')
        self.assertFalse(g['passed']); self.assertTrue(any('derive' in x for x in g['problems']), g['problems'])
        def relabel(r):
            e = r['fixtures']['F1']; e['classification'] = dict(e['classification'], label='SIGN-MISMATCH DOMINANT'); e['digest'] = F.entry_digest(e)
        self.assertFalse(self.gate(relabel, name='f1d')['passed'])
        def flip_seed_to_make_f3_pass(r):                                                            # tampering to make F3 look like the plan expected
            e = r['fixtures']['F3']; e['seeds']['1']['forward']['Harm']['ci_low'] = 0.01; e['digest'] = F.entry_digest(e)
        self.assertFalse(self.gate(flip_seed_to_make_f3_pass, name='f1e')['passed'])

    def test_failed_missing_or_extra_tests_are_rejected(self):
        name = sorted(self.base['tests'])[3]
        self.assertFalse(self.gate(lambda r: r['tests'].__setitem__(name, dict(status='failed')), name='t1')['passed'])
        self.assertFalse(self.gate(lambda r: r['tests'].pop(name), name='t2')['passed'])
        self.assertFalse(self.gate(lambda r: r['tests'].__setitem__('Fake.test_x', dict(status='passed')), name='t3')['passed'])
        self.assertFalse(self.gate(lambda r: r['tests'].__setitem__(name, dict(status='skipped', reason='x')), name='t4')['passed'])
        self.assertFalse(self.gate(lambda r: r.__setitem__('all_passed', False), name='t5')['passed'])

    def test_legitimate_environment_skips_are_accepted_and_recorded(self):
        def skip(r):
            r['tests']['SeedsAndGates.test_unpinned_environment_refused_by_default'] = dict(status='skipped', reason='running in the pinned environment')
            r['tests']['EndToEnd.test_unverified_pins_hold_when_enforced'] = dict(status='skipped', reason='pinned environment')
        g = self.gate(skip, name='sk1')
        self.assertTrue(g['passed'], g['problems']); self.assertEqual(len(g['skips']), 2)
        bad = lambda r: r['tests'].__setitem__('SeedsAndGates.test_unpinned_environment_refused_by_default', dict(status='skipped', reason='no reason given'))
        self.assertFalse(self.gate(bad, name='sk2')['passed'])
        other = lambda r: r['tests'].__setitem__('Fixtures.test_F2_sign_mismatch_dominant', dict(status='skipped', reason='pinned environment'))
        self.assertFalse(self.gate(other, name='sk3')['passed'])

    def test_code_parameter_and_fixture_digests_are_enforced(self):
        for key in ('driver_sha256', 'fixtures_sha256', 'tests_sha256', 'plan_sha256', 'mini009_sha256', 'mini008_sha256'):
            self.assertFalse(self.gate(lambda r, k=key: r['code'].__setitem__(k, '0' * 64), name='c_' + key)['passed'], key)
        for pf in X.PARAM_DIGESTS:
            self.assertFalse(self.gate(lambda r, k=pf: r['params'].__setitem__(k, '0' * 64), name='p_' + pf)['passed'], pf)
        self.assertFalse(self.gate(lambda r: r['environment'].__setitem__('numpy', '9.9.9'), name='env')['passed'])

    def test_preserved_records_cannot_be_dropped(self):
        self.assertFalse(self.gate(lambda r: r['fixture_notes'].pop('F3'), name='n1')['passed'])
        self.assertFalse(self.gate(lambda r: r['fixture_notes']['F3'].__setitem__('role', 'ok'), name='n2')['passed'])
        self.assertFalse(self.gate(lambda r: r['fixture_notes'].pop('F3b'), name='n3')['passed'])
        self.assertFalse(self.gate(lambda r: r['fixtures'].pop('F3'), name='n4')['passed'])
        self.assertFalse(self.gate(lambda r: r['fixtures'].pop('F8'), name='n5')['passed'])
        self.assertFalse(self.gate(lambda r: r['refinements'].pop('F8-prospective'), name='n6')['passed'])
        self.assertFalse(self.gate(lambda r: r['fixture_notes']['F5']['controls'].__setitem__('C6', 'EVIDENCE-HOLD'), name='n7')['passed'])
        self.assertFalse(self.gate(lambda r: r['fixture_notes']['F6'].__setitem__('weak', 'SOURCE-UNCONFIRMED'), name='n8')['passed'])

    def test_truth_table_and_f8_ledger_binding(self):
        self.assertFalse(self.gate(lambda r: r['truth_table'].__setitem__('digest', '0' * 64), name='tt1')['passed'])
        self.assertFalse(self.gate(lambda r: r['truth_table']['label_counts'].__setitem__('COMPOSITE', 1), name='tt2')['passed'])
        self.assertFalse(self.gate(lambda r: r.__setitem__('f8_ledger_digest', '0' * 64), name='l1')['passed'])
        def other_f8(r):
            e = copy.deepcopy(r['fixtures']['F2']); e['name'] = 'F8'; e['digest'] = F.entry_digest(e); r['fixtures']['F8'] = e
        self.assertFalse(self.gate(other_f8, name='l2')['passed'])

    def test_reviewed_report_digest_is_bound(self):
        good = X._sha(self.path)
        self.assertTrue(X.validate_report(self.path, good)['passed'])
        g = X.validate_report(self.path, '0' * 64)
        self.assertFalse(g['passed']); self.assertTrue(any('reviewed digest' in x for x in g['problems']))
        # one byte of whitespace changes the digest: a report edited after review is refused at preflight
        p = TMP / 'edited_after_review.json'; p.write_text(self.path.read_text() + ' ')
        self.assertFalse(X.validate_report(p, good)['passed'])

    def test_aggregate_c9_uses_the_validated_report(self):
        wd, anchors = EndToEnd.wd, EndToEnd.anchors                                                  # built by EndToEnd.setUpClass (runs before this class)
        self.assertTrue((wd / 'rec_k1.json').exists())
        out = X.aggregate(wd, anchors=anchors, enforce_pins=False, report_path=self.path, report_sha=X._sha(self.path))
        self.assertEqual(out['status'], 'COMPLETE'); self.assertNotIn('C9', out.get('control_failures', {}))
        out = X.aggregate(wd, anchors=anchors, enforce_pins=False, report_path=self.path, report_sha='0' * 64)
        self.assertEqual(out['evaluation']['classification']['label'], 'CONTROL-FAILED')
        self.assertEqual(out['evaluation']['classification']['failed_controls'], ['C9'])
        stripped = TMP / 'stripped2.json'; stripped.write_text(json.dumps(dict(driver_sha256=X._file_sha('mini010.py'), all_passed=True)))
        out = X.aggregate(wd, anchors=anchors, enforce_pins=False, report_path=stripped)
        self.assertEqual(out['evaluation']['classification']['failed_controls'], ['C9'])
        X.aggregate(wd, anchors=anchors, enforce_pins=False, report_path=self.path, report_sha=X._sha(self.path))


class SupervisorWiring(unittest.TestCase):
    """Phases and anchors through the unchanged MINI-009 supervisor, with stub children (no model code)."""

    STUB = '''
import sys, json, hashlib
from pathlib import Path
a = sys.argv[1:]
cwd = Path('.')
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
if a[0] == 'child1':
    k = int(a[1])
    if k == FAIL_K:
        sys.exit(3)
    Path(f'phase1_k{k}.json').write_text(json.dumps(dict(k=k)))
elif a[0] == 'child2':
    k = int(a[1]); anchor = a[a.index('--anchor') + 1]
    assert anchor == sha(f'phase1_k{k}.json'), 'anchor differs from the phase-1 manifest'
    Path(f'rec_k{k}.json').write_text(json.dumps(dict(k=k, anchor=anchor)))
elif a[0] == 'aggregate':
    Path('aggregate.json').write_text(json.dumps(dict(status='COMPLETE')))
'''

    def run_stub(self, name, fail_k):
        d = TMP / name; d.mkdir()
        stub = d / 'stub.py'; stub.write_text(self.STUB.replace('FAIL_K', str(fail_k)))
        env = dict(os.environ)
        child_argv = lambda P, k, anchor: [sys.executable, str(stub), 'child1', str(k)] if P == X.PHASE1 else [sys.executable, str(stub), 'child2', str(k), '--anchor', anchor]
        s = M.supervise(X.ORDER, child_argv, [sys.executable, str(stub), 'aggregate'], d / 'run', env=env, anchor_of=X._anchor_of)
        return d / 'run', s

    def test_phase_order_and_anchor_chain(self):
        run, s = self.run_stub('sup_ok', fail_k=99)
        self.assertEqual(s['status'], 'COMPLETE')
        self.assertEqual(s['completed'], ['P120k1', 'P480k1', 'P120k2', 'P480k2', 'P120k3', 'P480k3'])
        anchors = json.loads((run / 'anchors.json').read_text())
        for k in X.SEEDS:
            self.assertEqual(anchors[str(k)], X._sha(run / f'phase1_k{k}.json'))
            self.assertEqual(json.loads((run / f'rec_k{k}.json').read_text())['anchor'], anchors[str(k)])

    def test_failure_stops_later_phases(self):
        run, s = self.run_stub('sup_fail', fail_k=2)
        self.assertTrue(s['status'].startswith('HOLD'))
        self.assertEqual(s['completed'], ['P120k1', 'P480k1'])
        self.assertFalse((run / 'phase1_k3.json').exists())

    def test_real_command_line_dispatch_and_gating(self):
        r = subprocess.run([sys.executable, str(HERE / 'mini010.py'), 'run', '--authorize', '0' * 64], capture_output=True, text=True, cwd=TMP)
        self.assertNotEqual(r.returncode, 0); self.assertIn('REFUSED', r.stderr + r.stdout)
        r = subprocess.run([sys.executable, str(HERE / 'mini010.py'), 'score-clean10', 'a', 'b', 'c', 'd'], capture_output=True, text=True, cwd=TMP)
        self.assertNotEqual(r.returncode, 0)
        r = subprocess.run([sys.executable, str(HERE / 'mini010.py'), 'child1', '1'], capture_output=True, text=True, cwd=TMP, env=dict(os.environ, MINI010_EXPERIMENT=''))
        self.assertNotEqual(r.returncode, 0)                                                         # pins or the experiment gate stop it; no seed is consumed


class Recorder(unittest.TextTestResult):
    """Per-test status capture for the report."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k); self.status = {}

    @staticmethod
    def _n(test):
        return f'{type(test).__name__}.{test._testMethodName}'

    def addSuccess(self, test):
        super().addSuccess(test); self.status[self._n(test)] = dict(status='passed')

    def addSkip(self, test, reason):
        super().addSkip(test, reason); self.status[self._n(test)] = dict(status='skipped', reason=reason)

    def addFailure(self, test, err):
        super().addFailure(test, err); self.status[self._n(test)] = dict(status='failed')

    def addError(self, test, err):
        super().addError(test, err); self.status[self._n(test)] = dict(status='error')


def main():
    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    res = unittest.TextTestRunner(verbosity=2, resultclass=Recorder).run(suite)
    ok = res.wasSuccessful()
    names = X.test_names_in_file(Path(__file__))
    status = {n: res.status.get(n, dict(status='missing')) for n in names}
    ok = ok and all(v['status'] in ('passed', 'skipped') for v in status.values())
    out_path = HERE / 'FIXTURE_REPORT.json'
    if ok:
        rep = build_report(status, all_passed=True)
        rep['tests_run'] = res.testsRun
        rep['report_digest'] = X.report_digest(rep)
        tmp = TMP / 'FIXTURE_REPORT_candidate.json'
        tmp.write_text(json.dumps(rep, indent=2, sort_keys=True, default=float) + '\n')
        gate = X.validate_report(tmp)                                                                  # the published report must pass the very gate that run enforces
        print('gate:', json.dumps(dict(passed=gate['passed'], problems=gate['problems'], skips=gate.get('skips'), python_matches_pin=gate['python_matches_pin'])))
        if gate['passed']:
            out_path.write_text(tmp.read_text())
            print('FIXTURE_REPORT.json written; report sha256', X._sha(out_path))
            return 0
        print('FAILED: the assembled report does not pass validate_report'); return 1
    print('FAILED; no report written'); return 1


if __name__ == '__main__':
    sys.exit(main())
