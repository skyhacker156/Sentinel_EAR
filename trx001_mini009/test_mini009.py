"""Synthetic control tests for TRX-001-MINI-009-I. Fixture worlds only (tags fx*); MINI-009 experimental seeds are never built.

    python -m unittest -v test_mini009            (fast; set MINI009_ALLOW_UNPINNED=1 outside the pinned environment)
    MINI009_SLOW=1 python -m unittest -v test_mini009.SlowHistorical   (replays the published MINI-008 P120 k=1 record; MINI-008 seed)
"""
import os, sys, json, hashlib, tempfile, subprocess, unittest, time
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
        k = {'fxa': 1, 'fxb': 2, 'fxc': 3}[tag]
        for P in (120, 480, 60, 240):
            anchor = None if P == 120 else _REC[tag][120][0]['frozen_sha256']          # supervisor-held digest, from the source record
            _REC[tag][P] = m9.process_world(world(tag, P), P, k, wd, anchor_sha=anchor)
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
            m9.process_world(world('fxb', 480), 480, 1, Path(TMP) / 'fxa', anchor_sha=processed('fxa')[120][0]['frozen_sha256'], do_fidelity=False, do_challenge=False)

    def test_destination_before_source_is_refused(self):
        with self.assertRaises(m9.Stop):
            m9.process_world(world('fxc', 480), 480, 9, Path(TMP) / 'nosource', anchor_sha='0' * 64, do_fidelity=False, do_challenge=False)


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


def dump_evidence(wd, tags=(('fxa', 1), ('fxb', 2), ('fxc', 3))):
    wd = Path(wd); wd.mkdir(parents=True, exist_ok=True)
    anchors = {}
    for tag, k in tags:
        for P, (rec, arr) in processed(tag).items():
            z = wd / f'errs_P{P}_k{k}.npz'
            np.savez(z, te_keyhash=np.array(rec['te_keyhash']), keyhash=np.array(rec['keyhash']), **arr)
            rec = dict(rec, errs_npz_sha256=hashlib.sha256(z.read_bytes()).hexdigest())
            (wd / f'world_P{P}_k{k}.json').write_text(json.dumps(rec))
        anchors[str(k)] = processed(tag)[120][0]['frozen_sha256']
    return anchors


class EndToEnd(unittest.TestCase):
    def test_three_fixture_seeds_through_aggregate(self):
        wd = Path(TMP) / 'agg'; anchors = dump_evidence(wd)
        m9.aggregate(wd, anchors, enforce_pins=False)
        out = json.loads((wd / 'aggregate.json').read_text())                 # the persisted artefact is what is verified
        self.assertEqual((out['status'], out['problems'], out['verified_seeds']), ('COMPLETE', [], [1, 2, 3]))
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
            for n in ('retraining_advantage', 'baseline_shift', 'loss_of_observer_benefit', 'B_minus_B120'):
                self.assertEqual(c120[n]['delta'], 0.0)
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


class C1B1Anchor(unittest.TestCase):
    """B1: the frozen digest is anchored outside the bytes under test."""
    @classmethod
    def setUpClass(cls):
        cls.d = Path(TMP) / 'fxp'
        cls.rec, _ = m9.process_world(world('fxp', 120), 120, 5, cls.d, do_fidelity=False)
        cls.anchor = cls.rec['frozen_sha256']
        cls.fp = cls.d / 'frozen_P120_k5.json'
        cls.orig = cls.fp.read_bytes()

    def tamper(self):
        obj = json.loads(self.orig.decode())
        obj['rh15nat']['beta'][0] = (float.fromhex(obj['rh15nat']['beta'][0]) + 1.0).hex()      # a changed but valid coefficient
        self.fp.write_bytes(json.dumps(obj, sort_keys=True, separators=(',', ':')).encode())

    def tearDown(self):
        self.fp.write_bytes(self.orig)

    def test_positive_control_unchanged_file_passes(self):
        rec, _ = m9.process_world(world('fxp', 60), 60, 5, self.d, anchor_sha=self.anchor, do_fidelity=False, do_challenge=False)
        self.assertTrue(rec['frozen_digest_verified']); self.assertEqual(rec['anchor_sha256'], self.anchor)

    def test_changed_valid_coefficient_is_rejected_by_destination_path(self):
        self.tamper()
        self.assertNotEqual(hashlib.sha256(self.fp.read_bytes()).hexdigest(), self.anchor)
        with self.assertRaises(m9.Stop):
            m9.process_world(world('fxp', 60), 60, 5, self.d, anchor_sha=self.anchor, do_fidelity=False, do_challenge=False)

    def test_destination_without_anchor_is_refused(self):
        with self.assertRaises(m9.Stop):
            m9.process_world(world('fxp', 60), 60, 5, self.d, do_fidelity=False, do_challenge=False)

    def test_clean_scorers_get_the_anchor_independently(self):
        w = world('fxp', 480)
        ok = m9.leakage_challenge(self.fp, w, Path(TMP) / 'fxp_ch_ok', self.anchor)
        self.assertTrue(ok['passed'] and ok['digest_equal'] and ok['expected_sha256'] == self.anchor)
        self.tamper()
        with self.assertRaises(m9.Stop):
            m9.leakage_challenge(self.fp, w, Path(TMP) / 'fxp_ch_bad', self.anchor)
        with self.assertRaises(m9.Stop):                                       # wrong anchor over good bytes
            self.fp.write_bytes(self.orig); m9.leakage_challenge(self.fp, w, Path(TMP) / 'fxp_ch_bad2', '0' * 64)

    def test_score_clean_cli_requires_expect(self):
        r = subprocess.run([sys.executable, str(HERE / 'mini009.py'), 'score-clean', 'a', 'b', 'c'], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)


class C1B2Evidence(unittest.TestCase):
    """B2: no verdict and no COMPLETE from partial, altered or corrupted evidence."""
    def fresh(self, name, **kw):
        wd = Path(TMP) / f'ev_{name}'
        if wd.exists():
            import shutil; shutil.rmtree(wd)
        return wd, dump_evidence(wd, **kw)

    def hold(self, wd, anchors, expect):
        out = m9.aggregate(wd, anchors, enforce_pins=False)
        self.assertEqual(out['status'], 'HOLD'); self.assertTrue(str(out['decisions']).startswith('WITHHELD'))
        self.assertNotIn('seed_results', out)
        self.assertTrue(any(expect in p for p in out['problems']), out['problems'])
        return out

    def test_codex_reproduction_partial_worlds_with_bad_checksums(self):
        wd, anchors = self.fresh('partial')
        for k in (1, 2, 3):
            for P in (60, 240):
                (wd / f'world_P{P}_k{k}.json').unlink(); (wd / f'errs_P{P}_k{k}.npz').unlink()
            for P in (120, 480):
                f = wd / f'world_P{P}_k{k}.json'; r = json.loads(f.read_text()); r['errs_npz_sha256'] = 'bad'; f.write_text(json.dumps(r))
        out = self.hold(wd, anchors, 'checksum mismatch')
        self.assertTrue(any('missing' in p for p in out['problems']))

    def test_missing_record(self):
        wd, anchors = self.fresh('missing')
        (wd / 'world_P60_k2.json').unlink()
        self.hold(wd, anchors, 'P60k2: missing')

    def test_altered_error_array_checksum(self):
        wd, anchors = self.fresh('alt')
        z = wd / 'errs_P480_k1.npz'; a = dict(np.load(z)); a['R_F'] = a['R_F'] + 1.0; np.savez(z, **a)
        self.hold(wd, anchors, 'checksum mismatch')

    def test_nonfinite_array_even_with_consistent_checksum(self):
        wd, anchors = self.fresh('nan')
        z = wd / 'errs_P480_k1.npz'; a = dict(np.load(z)); a['R_F'] = a['R_F'].copy(); a['R_F'][0] = np.nan; np.savez(z, **a)
        f = wd / 'world_P480_k1.json'; r = json.loads(f.read_text()); r['errs_npz_sha256'] = hashlib.sha256(z.read_bytes()).hexdigest(); f.write_text(json.dumps(r))
        self.hold(wd, anchors, 'nonfinite')

    def test_length_mismatch(self):
        wd, anchors = self.fresh('len')
        z = wd / 'errs_P60_k3.npz'; a = dict(np.load(z)); a['H_F'] = a['H_F'][:-1]; np.savez(z, **a)
        f = wd / 'world_P60_k3.json'; r = json.loads(f.read_text()); r['errs_npz_sha256'] = hashlib.sha256(z.read_bytes()).hexdigest(); f.write_text(json.dumps(r))
        self.hold(wd, anchors, 'array length')

    def test_failed_control_flags(self):
        for name, path in (('identity', ('identity_control', 'passed')), ('fidelity', ('fidelity_vs_mini008', 'passed')),
                           ('challenge', ('leakage_challenge', 'passed'))):
            wd, anchors = self.fresh('ctl_' + name)
            P = 120 if name == 'identity' else 480
            f = wd / f'world_P{P}_k2.json'; r = json.loads(f.read_text()); r[path[0]][path[1]] = False; f.write_text(json.dumps(r))
            self.hold(wd, anchors, f'P{P}k2')

    def test_anchor_mismatch_and_missing_anchor(self):
        wd, anchors = self.fresh('anchor')
        self.hold(wd, dict(anchors, **{'2': '0' * 64}), 'anchor')
        self.hold(wd, {k: v for k, v in anchors.items() if k != '3'}, 'no supervisor anchor')

    def test_destination_record_claiming_unverified_digest(self):
        wd, anchors = self.fresh('unver')
        f = wd / 'world_P240_k1.json'; r = json.loads(f.read_text()); r['frozen_digest_verified'] = False; f.write_text(json.dumps(r))
        self.hold(wd, anchors, 'did not verify the anchor')

    def test_swapped_world_from_another_seed_is_caught(self):
        wd, anchors = self.fresh('swap')
        import shutil
        shutil.copy(wd / 'errs_P60_k2.npz', wd / 'errs_P60_k1.npz')
        f = wd / 'world_P60_k1.json'; r = json.loads((wd / 'world_P60_k2.json').read_text()); r['k'] = 1
        r['errs_npz_sha256'] = hashlib.sha256((wd / 'errs_P60_k1.npz').read_bytes()).hexdigest(); f.write_text(json.dumps(r))
        self.hold(wd, anchors, 'P60k1')

    def test_environment_pins_enforced_in_evidence(self):
        wd, anchors = self.fresh('pins')
        out = m9.aggregate(wd, anchors, enforce_pins=True)
        good = m9.versions()['python'] == m9.PY_PIN
        self.assertEqual(out['status'] == 'COMPLETE', good, out['problems'][:2])

    def test_require_pins_checks_python(self):
        v = dict(python=m9.PY_PIN, numpy='2.3.5', scipy='1.17.0', highs='1.8.0', psutil='7.2.2')
        self.assertEqual(m9.require_pins(v), v)
        for key, bad in (('python', '3.13.18'), ('python', '3.12.3'), ('numpy', '2.5.3'), ('psutil', None)):
            with self.assertRaises(m9.Stop):
                m9.require_pins(dict(v, **{key: bad}))


DUMMY = r"""
import sys, json, time, os, subprocess
mode, P, k = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
anchor = sys.argv[sys.argv.index('--anchor') + 1] if '--anchor' in sys.argv else None
def grandchild():
    g = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(120)'])
    open(f'gc_P{P}_k{k}.pid', 'w').write(str(g.pid))
open(f'seen_P{P}_k{k}.json', 'w').write(json.dumps(dict(anchor=anchor, mode=mode)))
if mode == 'agg':
    open('aggregate.json', 'w').write(json.dumps(dict(status='COMPLETE')))
elif mode == 'aggslow':
    grandchild(); time.sleep(120)
elif mode == 'ok':
    open(f'world_P{P}_k{k}.json', 'w').write(json.dumps(dict(frozen_sha256='AAA')))
    time.sleep(float(os.environ.get('DUMMY_WORK', '0.1')))
elif mode == 'hang':
    grandchild(); time.sleep(120)
elif mode == 'straggler':
    open(f'world_P{P}_k{k}.json', 'w').write(json.dumps(dict(frozen_sha256='AAA'))); grandchild()
elif mode == 'rewrite':
    open(f'world_P{P}_k{k}.json', 'w').write(json.dumps(dict(frozen_sha256='AAA')))
    if P == 120: pass
"""


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    try:
        with open(f'/proc/{pid}/stat') as fh:
            return fh.read().split()[2] != 'Z'
    except OSError:
        return False


class C1B3Deadlines(unittest.TestCase):
    """B3: cutoff covers descendants and aggregation. Dummy workers and scaled limits (budget 9 s, child deadline 4 s, cutoff 6 s)."""
    LIM = (9, 4, 6)

    def setUp(self):
        self.d = Path(tempfile.mkdtemp(prefix='sup_', dir=TMP)); (self.d / 'dummy.py').write_text(DUMMY)

    def go(self, order, modes, agg='agg', env=None, limits=None):
        dummy = str(self.d / 'dummy.py')
        cargv = lambda P, k, a: [sys.executable, dummy, modes(P, k), str(P), str(k)] + (['--anchor', a] if a else [])
        tic = time.time()
        s = m9.supervise(order, cargv, [sys.executable, dummy, agg, '0', '0'], self.d, limits=limits or self.LIM,
                         anchor_of=m9._anchor_of, env=dict(os.environ, **(env or {})))
        return s, time.time() - tic

    def test_hung_child_and_its_descendant_are_killed_at_the_cutoff(self):
        s, el = self.go([(120, 1), (480, 1)], lambda P, k: 'hang')
        self.assertIn('computation cutoff', s['status']); self.assertLess(el, self.LIM[0]); self.assertGreaterEqual(el, self.LIM[2] - .5)
        pid = int((self.d / 'gc_P120_k1.pid').read_text()); time.sleep(.3)
        self.assertFalse(alive(pid)); self.assertEqual(s['aggregate'], 'not started: computation cutoff reached')
        self.assertTrue((self.d / 'summary.json').is_file())

    def test_straggler_after_normal_exit_is_swept(self):
        s, el = self.go([(120, 1)], lambda P, k: 'straggler')
        pid = int((self.d / 'gc_P120_k1.pid').read_text()); time.sleep(.3)
        self.assertFalse(alive(pid)); self.assertEqual(s['status'], 'COMPLETE')

    def test_slow_aggregation_is_bounded_by_the_same_cutoff(self):
        s, el = self.go([(120, 1)], lambda P, k: 'ok', agg='aggslow')
        self.assertIn('computation cutoff', s['status']); self.assertLess(el, self.LIM[0])
        time.sleep(.3); self.assertFalse(alive(int((self.d / 'gc_P0_k0.pid').read_text())))

    def test_no_aggregation_after_cutoff_and_hold_is_persisted_in_time(self):
        s, el = self.go([(120, 1), (480, 1), (60, 1)], lambda P, k: 'ok', env=dict(DUMMY_WORK='2.5'))
        self.assertTrue(s['status'].startswith('HOLD')); self.assertLess(el, self.LIM[0])
        self.assertEqual(json.loads((self.d / 'summary.json').read_text())['status'], s['status'])

    def test_child_deadline_stops_new_children(self):
        s, el = self.go([(120, 1), (480, 1), (60, 1), (240, 1)], lambda P, k: 'ok', env=dict(DUMMY_WORK='1.5'))
        self.assertIn('child deadline', s['status']); self.assertLess(len(s['completed']), 4)
        self.assertFalse((self.d / 'seen_P240_k1.json').exists())

    def test_anchor_captured_once_and_passed_to_destinations_and_not_from_later_files(self):
        order = [(120, 1), (480, 1), (60, 1)]
        s, _ = self.go(order, lambda P, k: 'ok')
        self.assertEqual(s['status'], 'COMPLETE')
        self.assertIsNone(json.loads((self.d / 'seen_P120_k1.json').read_text())['anchor'])
        for P in (480, 60):
            self.assertEqual(json.loads((self.d / f'seen_P{P}_k1.json').read_text())['anchor'], 'AAA')
        self.assertEqual(json.loads((self.d / 'anchors.json').read_text()), {'1': 'AAA'})

    def test_aggregate_hold_status_prevents_complete(self):
        d = self.d
        (d / 'dummy.py').write_text(DUMMY.replace("json.dumps(dict(status='COMPLETE'))", "json.dumps(dict(status='HOLD'))"))
        s, _ = self.go([(120, 1)], lambda P, k: 'ok')
        self.assertTrue(s['status'].startswith('HOLD'), s)

    def test_leakage_challenge_respects_the_deadline_environment(self):
        w = world('fxp', 480); fp = Path(TMP) / 'fxp' / 'frozen_P120_k5.json'
        os.environ['MINI009_DEADLINE'] = str(time.time() - 5)
        try:
            with self.assertRaises(m9.Stop):
                m9.leakage_challenge(fp, w, Path(TMP) / 'fxp_dl', hashlib.sha256(fp.read_bytes()).hexdigest())
        finally:
            os.environ.pop('MINI009_DEADLINE', None)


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
        anchor = None
        for P in (120, 480):
            m9.child(P, 4, provider=prov, workdir=wd, pins=False, anchor=anchor)
            anchor = json.loads((wd / 'world_P120_k4.json').read_text())['frozen_sha256']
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
