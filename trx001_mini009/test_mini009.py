"""Synthetic control tests for TRX-001-MINI-009-I. Fixture worlds only (tags fx*); MINI-009 experimental seeds are never built.

    python -m unittest -v test_mini009            (fast; set MINI009_ALLOW_UNPINNED=1 outside the pinned environment)
    MINI009_SLOW=1 python -m unittest -v test_mini009.SlowHistorical   (replays the published MINI-008 P120 k=1 record; MINI-008 seed)
"""
import os, sys, json, hashlib, tempfile, subprocess, unittest
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mini009 as m9

PINNED = (lambda v: (v['numpy'], v['scipy'], v['highs'], v['psutil']) == m9.PINS)(m9.versions())
TMP = tempfile.mkdtemp(prefix='mini009_tests_')
_W, _FIT, _REC = {}, {}, {}


def world(tag, P):
    if (tag, P) not in _W:
        _W[(tag, P)] = m9.fixture_world(P, tag)
    return _W[(tag, P)]


def processed(tag):
    """Process P120, P480, P60, P240 for one fixture tag in the frozen order; cached."""
    if tag not in _REC:
        wd = Path(TMP) / tag
        _REC[tag] = {}
        for P in (120, 480, 60, 240):
            _REC[tag][P] = m9.process_world(world(tag, P), P, {'fxa': 1, 'fxb': 2, 'fxc': 3}[tag], wd)
    return _REC[tag]


def per_entry(rec, arr):
    return dict({n: arr[n] for n in ('H_F', 'R_F', 'H_M', 'R_M')}, day=arr['day'], te_keyhash=rec['te_keyhash'],
                day_sha=hashlib.sha256(np.asarray(arr['day'], dtype='<i8').tobytes()).hexdigest())


class Inheritance(unittest.TestCase):
    def test_pinned_mini008_and_extraction(self):
        m8 = m9.mini008()
        self.assertEqual(hashlib.sha256(m9.M8_PATH.read_bytes()).hexdigest(), m9.M8_SHA256)
        self.assertTrue(callable(m9._compile_gen())); self.assertTrue(callable(m9._compile_ref()))
        self.assertEqual(m9.STATE, m8.STATE if hasattr(m8, 'STATE') else m9.STATE)

    def test_seed_isolation(self):
        self.assertTrue(m9.check_seed_isolation())
        self.assertNotIn(m9.exp_seed(1), [m9.fixture_seed(t) for t in ('a', 'b', 'c')])

    def test_experimental_seeds_cannot_be_consumed_here(self):
        os.environ.pop('MINI009_EXPERIMENT', None)
        for k in (1, 2, 3):
            with self.assertRaises(m9.Stop):
                m9.exp_world(120, k)
        with self.assertRaises(m9.Stop):
            m9.fixture_world(120, 'prod1')            # fixture tags must start with fx

    def test_bootstrap_matches_mini008_algorithm(self):
        w = world('fxa', 120)
        day = w.day[w.te]
        diff = np.random.default_rng(3).normal(size=len(day))
        lo, hi = m9.BootDraws(day, 'TRX-001-MINI-008|boot|probe').ci(diff)
        self.assertEqual((lo, hi), m9.mini008().bootstrap(day, diff, 'probe'))


class Fixtures(unittest.TestCase):
    def test_crn_pairing(self):
        a = [world('fxa', P) for P in (120, 480, 60, 240)]
        self.assertEqual(len({w.keyhash for w in a}), 1)
        self.assertEqual(len({w.te_keyhash for w in a}), 1)
        for w in a[1:]:
            self.assertTrue(np.array_equal(w.day, a[0].day))
        self.assertNotEqual(a[0].keyhash, world('fxb', 120).keyhash)    # different tag => different schedule
        self.assertFalse(np.array_equal(a[0].y, a[1].y))                # persistence changes outcomes


class Controls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rec = processed('fxa')

    def test_identity_control(self):
        r, arr = self.rec[120]
        self.assertTrue(r['identity_control']['passed'])
        for a, b in (('H_F', 'H_M'), ('R_F', 'R_M')):
            self.assertTrue(np.array_equal(arr[a], arr[b]))

    def test_refactor_fidelity_to_mini008_code(self):
        for P in (120, 480):
            f = self.rec[P][0]['fidelity_vs_mini008']
            self.assertTrue(f['passed'], f)

    def test_leakage_challenge_passes_and_has_positive_control(self):
        c = self.rec[480][0]['leakage_challenge']
        self.assertTrue(c['passed'], c)
        self.assertTrue(c['train_inputs_changed'] and c['te_inputs_unchanged'])
        self.assertGreaterEqual(len(c['positive_control_statistics_changed']), 1)
        self.assertTrue(all(c['predictions_identical'].values()))

    def test_leaky_scorer_would_fail_the_challenge(self):
        """The test can fail: a scorer that re-derives transforms from destination training rows is caught by the shifted-training replay."""
        w = world('fxa', 480); ws = m9.shift_training(w)
        fz = json.loads((Path(TMP) / 'fxa' / 'frozen_P120_k1.json').read_text())
        def leaky(dest):
            src_all = m9._src(dest)
            tr = m9.fit_transform(src_all, dest.y, m9.STATE + ('H',), dest.tr)      # LEAK: statistics from destination training rows
            model = dict(tr=tr, beta=fz['sba_h']['beta'])
            return m9.pred_hash(m9.predict(model, src_all, dest.te))
        self.assertNotEqual(leaky(w), leaky(ws))
        b = (Path(TMP) / 'fxa' / 'frozen_P120_k1.json').read_bytes(); sha = hashlib.sha256(b).hexdigest()
        h0 = m9.prediction_hashes(m9.score_world_frozen(b, sha, w)); h1 = m9.prediction_hashes(m9.score_world_frozen(b, sha, ws))
        self.assertEqual(h0, h1)                                                     # the real transfer path is invariant

    def test_shift_touches_only_training_rows(self):
        w = world('fxa', 480); ws = m9.shift_training(w)
        self.assertEqual(w.inputs(w.te), ws.inputs(w.te)); self.assertNotEqual(w.inputs(w.tr), ws.inputs(w.tr))
        self.assertTrue(np.array_equal(w.fold, ws.fold))

    def test_native_matched_equals_reference_all_arms_bytes(self):
        r, arr = self.rec[480]
        self.assertEqual(r['matched_pred_sha256'], r['fidelity_vs_mini008']['pred_sha256'])


class Stops(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        processed('fxa')
        cls.b = (Path(TMP) / 'fxa' / 'frozen_P120_k1.json').read_bytes()
        cls.sha = hashlib.sha256(cls.b).hexdigest()

    def test_hash_drift(self):
        bad = bytearray(self.b); bad[40] ^= 1
        with self.assertRaises(m9.Stop):
            m9.score_world_frozen(bytes(bad), self.sha, world('fxa', 480))

    def test_mutation_detected(self):
        spaced = self.b.replace(b'{', b'{ ', 1)                    # same object, different bytes, hash of the new bytes
        with self.assertRaises(m9.Stop):
            m9.score_world_frozen(spaced, hashlib.sha256(spaced).hexdigest(), world('fxa', 480))

    def test_unseen_category(self):
        w = world('fxa', 480); w2 = m9.World(w.P, w.tag, w.keys, {k: v.copy() for k, v in w.x.items()}, w.y, w.t, w.g, w.u)
        w2.x['month'][w2.te] = 13
        with self.assertRaises(m9.Stop):
            m9.score_world_frozen(self.b, self.sha, w2)

    def test_schema_mismatch(self):
        w = world('fxa', 480); x = {k: v.copy() for k, v in w.x.items()}; x['H'] = x['H'].astype(int)
        w2 = m9.World(w.P, w.tag, w.keys, x, w.y, w.t, w.g, w.u)
        with self.assertRaises(m9.Stop):
            m9.score_world_frozen(self.b, self.sha, w2)
        x = {k: v for k, v in w.x.items() if k != 'H'}
        w3 = m9.World(w.P, w.tag, w.keys, x, w.y, w.t, w.g, w.u)
        with self.assertRaises(m9.Stop):
            m9.score_world_frozen(self.b, self.sha, w3)

    def test_nonfinite(self):
        w = world('fxa', 480); x = {k: v.copy() for k, v in w.x.items()}
        idx = np.nonzero(w.te)[0][0]; x['C1'][idx] = np.nan
        w2 = m9.World(w.P, w.tag, w.keys, x, w.y, w.t, w.g, w.u)
        with self.assertRaises(m9.Stop):
            m9.score_world_frozen(self.b, self.sha, w2)

    def test_mismatched_keys_between_source_and_destination(self):
        with self.assertRaises(m9.Stop):
            m9.process_world(world('fxb', 480), 480, 1, Path(TMP) / 'fxa', do_fidelity=False, do_challenge=False)

    def test_destination_before_source_is_refused(self):
        with self.assertRaises(m9.Stop):
            m9.process_world(world('fxc', 480), 480, 9, Path(TMP) / 'nosource', do_fidelity=False, do_challenge=False)


class Statistics(unittest.TestCase):
    def test_verdict_map(self):
        v = m9.prediction_verdict
        self.assertEqual(v([(.1, .5)] * 3), 'SUPPORTED')
        self.assertEqual(v([(.1, .5), (.0, .5), (.1, .5)]), 'MIXED/UNRESOLVED')           # interval touching zero, no contrary seed
        self.assertEqual(v([(.1, .5), (-.5, -.1), (.1, .5)]), 'NOT SUPPORTED')            # any upper bound < 0
        self.assertEqual(v([(.1, .5), (.1, .5)]), 'MIXED/UNRESOLVED')                     # incomplete never SUPPORTED
        self.assertEqual(v([(-.5, -.1), (.1, .5)]), 'NOT SUPPORTED')

    def test_orientation_negates_and_reverses(self):
        seeds = {k: dict(destinations={480: dict(contrasts={'B': dict(ci_low=-.3, ci_high=-.1),
                                                           'loss_of_observer_benefit': dict(ci_low=.1, ci_high=.2),
                                                           'B_minus_B120': dict(ci_low=-.2, ci_high=-.1)}),
                                       120: dict(contrasts={'B': dict(ci_low=.02, ci_high=.05, delta=.03, direction='benefit', practical='PRACTICAL EQUIVALENCE')})}) for k in (1, 2, 3)}
        for s in seeds.values():
            s['destinations'][480]['contrasts']['B'].update(direction='harm', practical='PRACTICAL EQUIVALENCE')
        d = m9.decisions(seeds, [-.1, -.1, -.1])
        self.assertEqual(d['primary_harm_P480 (-B)'], 'SUPPORTED')
        self.assertEqual(d['matching_observer_benefit_P480 (loss_of_observer_benefit)'], 'SUPPORTED')
        self.assertEqual(d['source_pattern_P120'], 'CONFIRMED')
        self.assertEqual(d['B_direction_P480'], 'harm')
        self.assertEqual(d['B_practical_P480'], 'PRACTICAL EQUIVALENCE')

    def test_source_pattern_gate(self):
        sp = m9.source_pattern
        self.assertEqual(sp([(.01, .1)] * 3, [.03] * 3, [-.1] * 3), 'CONFIRMED')
        self.assertEqual(sp([(-.01, .1)] * 3, [.03] * 3, [-.1] * 3), 'WEAK')
        self.assertEqual(sp([(.01, .1)] * 3, [.03] * 3, [-.1, -.1, .1]), 'UNCONFIRMED')
        self.assertEqual(sp([(.01, .1)] * 2, [.03] * 2, [-.1] * 2), 'UNCONFIRMED')

    def test_unanimity_for_practical_and_direction(self):
        self.assertEqual(m9.unanimous(['a', 'a', 'a']), 'a'); self.assertEqual(m9.unanimous(['a', 'a', 'b']), 'MIXED')
        self.assertEqual(m9.unanimous(['a', 'a']), 'MIXED')
        self.assertEqual(m9.direction(.1, .2), 'benefit'); self.assertEqual(m9.direction(-.2, -.1), 'harm')
        self.assertEqual(m9.direction(-.1, .1), 'unresolved')


class EndToEnd(unittest.TestCase):
    def test_three_fixture_seeds_through_aggregate(self):
        wd = Path(TMP) / 'agg'; wd.mkdir(exist_ok=True)
        for tag, k in (('fxa', 1), ('fxb', 2), ('fxc', 3)):
            for P, (rec, arr) in processed(tag).items():
                np.savez(wd / f'errs_P{P}_k{k}.npz', te_keyhash=np.array(rec['te_keyhash']), keyhash=np.array(rec['keyhash']), **arr)
                (wd / f'world_P{P}_k{k}.json').write_text(json.dumps(rec, default=float))
        # fixture tags differ per seed so keys differ ACROSS seeds but must be identical WITHIN a seed: aggregate handles per k
        m9.aggregate(str(wd))
        out = json.loads((wd / 'aggregate.json').read_text())
        self.assertEqual(out['completed_seeds'], [1, 2, 3])
        for k in ('1', '2', '3'):
            d = out['seed_results'][k]['destinations']
            self.assertEqual(sorted(d), ['120', '240', '480', '60'])
            c = d['480']['contrasts']
            for name in ('B', 'matched_benefit', 'retraining_advantage', 'baseline_shift', 'loss_of_observer_benefit', 'B_minus_B120'):
                self.assertLessEqual(c[name]['ci_low'], c[name]['ci_high'])
            self.assertAlmostEqual(c['loss_of_observer_benefit']['delta'], c['matched_benefit']['delta'] - c['B']['delta'], places=12)
            mae = d['480']['MAE']                       # algebra of the contrast table on MAEs
            self.assertAlmostEqual(c['B']['delta'], mae['H_F'] - mae['R_F'], places=12)
            self.assertAlmostEqual(c['retraining_advantage']['delta'], mae['R_F'] - mae['R_M'], places=12)
            self.assertAlmostEqual(c['baseline_shift']['delta'], mae['H_F'] - mae['H_M'], places=12)
            c120 = d['120']['contrasts']
            self.assertEqual(c120['retraining_advantage']['delta'], 0.0); self.assertEqual(c120['baseline_shift']['delta'], 0.0)
            self.assertEqual(c120['loss_of_observer_benefit']['delta'], 0.0)
            self.assertEqual(c120['B_minus_B120']['delta'], 0.0)
        self.assertEqual(len(out['decisions']), 13)

    def test_shared_draws_across_destinations(self):
        w = world('fxa', 120); day = w.day[w.te]
        b1, b2 = m9.BootDraws(day, 'TRX-001-MINI-009|boot|1'), m9.BootDraws(day, 'TRX-001-MINI-009|boot|1')
        self.assertTrue(np.array_equal(b1.idx, b2.idx))
        x = np.random.default_rng(1).normal(size=len(day))
        self.assertEqual(b1.ci(x), b1.ci(x))
        lo, hi = b1.ci(-x); lo2, hi2 = b1.ci(x)
        self.assertAlmostEqual(lo, -hi2, places=12); self.assertAlmostEqual(hi, -lo2, places=12)

    def test_cross_world_day_mismatch_is_a_stop(self):
        rec = processed('fxa'); per = {P: per_entry(*rec[P]) for P in rec}
        boot = m9.BootDraws(per[120]['day'], m9.BOOT_LABEL.format(k=1))
        per[480] = dict(per[480], day_sha='x')
        with self.assertRaises(m9.Stop):
            m9.analyze_seed(1, per, boot)


class Gating(unittest.TestCase):
    def test_run_refuses_without_matching_pin(self):
        for args in ([], ['--authorize', 'deadbeef']):
            r = subprocess.run([sys.executable, str(HERE / 'mini009.py'), 'run'] + args, capture_output=True, text=True, cwd=TMP)
            self.assertNotEqual(r.returncode, 0); self.assertIn('REFUSED', r.stderr + r.stdout)
            self.assertFalse((Path(TMP) / 'run').exists())

    def test_child_refuses_without_supervisor(self):
        env = dict(os.environ); env.pop('MINI009_EXPERIMENT', None)
        r = subprocess.run([sys.executable, str(HERE / 'mini009.py'), 'child', '120', '1'], capture_output=True, text=True, cwd=TMP, env=env)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(list(Path(TMP).glob('world_P120_k1.json')))

    def test_child_artifacts_on_fixture_provider(self):
        wd = Path(TMP) / 'child'
        prov = lambda P, k: m9.fixture_world(P, 'fxd')
        for P in (120, 480):
            m9.child(P, 4, provider=prov, workdir=wd, pins=False)
        for P in (120, 480):
            rec = json.loads((wd / f'world_P{P}_k4.json').read_text())
            z = wd / f'errs_P{P}_k4.npz'
            self.assertEqual(rec['errs_npz_sha256'], hashlib.sha256(z.read_bytes()).hexdigest())
        self.assertTrue((wd / 'frozen_P120_k4.json').is_file())
        self.assertTrue(json.loads((wd / 'world_P480_k4.json').read_text())['leakage_challenge']['passed'])

    def test_plan_is_pure_and_constants_are_frozen(self):
        r = subprocess.run([sys.executable, str(HERE / 'mini009.py'), 'plan'], capture_output=True, text=True, cwd=TMP)
        p = json.loads(r.stdout)
        self.assertEqual((p['budget_s'], p['child_deadline_s'], p['kill_at_s'], p['planned_fits'], p['concurrency']), (1200, 1080, 1170, 108, 1))
        self.assertEqual(len(p['order']), 12); self.assertEqual(p['order'][0], 'P120|k1')


@unittest.skipUnless(os.environ.get('MINI009_SLOW') == '1' and PINNED, 'historical replay: MINI009_SLOW=1 and pinned environment')
class SlowHistorical(unittest.TestCase):
    """Replays the published MINI-008 P120 k=1 record (MINI-008 seed, already published; no MINI-009 seed is consumed)."""

    def test_generator_and_native_fit_reproduce_published_hashes(self):
        rec = json.loads((HERE.parent / 'trx001_mini008' / 'run' / 'seed_P1201.json').read_text())
        w = m9.build_world_from_seed(120, m9.derived('TRX-001-MINI-008|world|P|1'), 'mini008-P120-k1')
        self.assertEqual(w.keyhash, rec['pair_key_sha256'])
        fit = m9.fit_pipeline(w)
        self.assertEqual(m9.pred_hash(fit['p_sba']), rec['models']['SBA_H']['pred_sha256'])
        self.assertEqual(m9.pred_hash(fit['p_rh']), rec['models']['RH15@nat']['pred_sha256'])


if __name__ == '__main__':
    unittest.main()
