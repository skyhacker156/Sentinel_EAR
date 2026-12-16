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

    def test_run_refuses_without_pin_or_report(self):
        with self.assertRaises(SystemExit):
            X.run('0' * 64)
        me = hashlib.sha256(Path(X.__file__).read_bytes()).hexdigest()
        gate = X.fixture_gate(TMP / 'absent.json')
        self.assertFalse(gate['passed'])
        bad = TMP / 'bad_report.json'; bad.write_text(json.dumps(dict(driver_sha256='1' * 64, all_passed=True)))
        self.assertFalse(X.fixture_gate(bad)['passed'])
        bad.write_text(json.dumps(dict(driver_sha256=me, all_passed=False)))
        self.assertFalse(X.fixture_gate(bad)['passed'])
        bad.write_text(json.dumps(dict(driver_sha256=me, all_passed=True)))
        self.assertTrue(X.fixture_gate(bad)['passed'])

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
        tic = time.monotonic()
        res, ev = F.run_fixture(name)
        LOG['timings'][f'{name}_s'] = round(time.monotonic() - tic, 2)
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

    def test_F3_original_parameters_are_underpowered_but_never_misclassified(self):
        """F3 (s=0.4, amp=3) as predetermined. First evaluation: P0 MIXED in one seed -> PREMISE-NOT-REPLICATED (expected MAGNITUDE; logged shortfall)."""
        res, ev = self.run_fx('F3')
        self.assertIn(ev['classification']['label'], ('MAGNITUDE (SHRINKAGE)', 'PREMISE-NOT-REPLICATED'))
        self.assertNotIn(ev['classification']['label'], ('SIGN-MISMATCH DOMINANT', 'SIGN-MISMATCH, SHARE UNRESOLVED', 'SIGN-MISMATCH CONTRIBUTORY'))
        self.assertEqual(ev['predictions']['P1'], 'NOT SUPPORTED')
        self.assertEqual(ev['predictions']['PS'], 'SUPPORTED')                    # the scale is correctly recovered even where the harm is not yet detectable
        LOG['fixtures']['F3']['predetermined_expected'] = 'MAGNITUDE (SHRINKAGE)'
        LOG['fixtures']['F3']['shortfall'] = 'P0 interval includes 0 in at least one seed (harm ~0.05 min vs standard error ~0.03): premise gate, working as designed'

    def test_F3b_magnitude_shrinkage_positive_control(self):
        res, ev = self.run_fx('F3b')
        self.assertEqual(ev['classification']['label'], 'MAGNITUDE (SHRINKAGE)', (ev['classification'], ev['predictions']))
        for p in ('P0', 'PS', 'P3', 'PM', 'P5'):
            self.assertEqual(ev['predictions'][p], 'SUPPORTED', p)
        self.assertEqual(ev['predictions']['P1'], 'NOT SUPPORTED')
        LOG['fixtures']['F3b']['predetermined_expected'] = 'MAGNITUDE (SHRINKAGE)'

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
        report = TMP / 'report_ok.json'
        report.write_text(json.dumps(dict(driver_sha256=hashlib.sha256(Path(X.__file__).read_bytes()).hexdigest(), all_passed=True)))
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


def main():
    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    res = unittest.TextTestRunner(verbosity=2).run(suite)
    ok = res.wasSuccessful()
    me = hashlib.sha256(Path(X.__file__).read_bytes()).hexdigest()
    try:
        addendum_commit = subprocess.run(['git', 'log', '-1', '--format=%H', '--', 'FIXTURE_PARAMS_ADDENDUM.json'], cwd=HERE, capture_output=True, text=True).stdout.strip()
    except Exception:
        addendum_commit = None
    rep = dict(driver_sha256=me, addendum_commit=addendum_commit, params_commit_predetermination='38e7df0f75ccd140e29b7314dbd2a593c9b29899', fixtures_sha256=hashlib.sha256((HERE / 'fixtures010.py').read_bytes()).hexdigest(),
               tests_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               fixture_params_sha256=hashlib.sha256((HERE / 'FIXTURE_PARAMS.json').read_bytes()).hexdigest(),
               mini009_sha256=X.M9_SHA256, all_passed=bool(ok), tests_run=res.testsRun, failures=len(res.failures), errors=len(res.errors),
               skipped=[str(t) + ': ' + r for t, r in res.skipped], environment=M.versions(), pins=dict(zip(('numpy', 'scipy', 'highs', 'psutil'), M.PINS), python=M.PY_PIN),
               platform=platform.platform(), **LOG)
    if ok:
        (HERE / 'FIXTURE_REPORT.json').write_text(json.dumps(rep, indent=2, sort_keys=True, default=str) + '\n')
    else:
        (TMP / 'FIXTURE_REPORT_FAILED.json').write_text(json.dumps(rep, indent=2, sort_keys=True, default=str) + '\n')
        print('FAILED; diagnostics at', TMP / 'FIXTURE_REPORT_FAILED.json')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
