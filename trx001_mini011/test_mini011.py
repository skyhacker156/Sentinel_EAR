"""TRX-001-MINI-011-I tests. Synthetic stand-ins and decision logic only: no experimental world is built, no MINI-011 experimental seed is
consumed, F8 is not repeated and the reviewed MINI-010 report is not replaced. Writes DELTA_REPORT.json only if every test passes and the
assembled report passes mini011.validate_delta, and only when invoked with --write-report (a verification rerun never replaces the reviewed
report; it prints the digest of its own candidate instead). Run: python test_mini011.py [--write-report]"""
import os, sys, json, copy, shutil, hashlib, subprocess, tempfile, unittest, ast
from unittest import mock
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mini011 as E

X = E.load_driver()
M = X.M
CFG = E.load_config()
TMP = Path(tempfile.mkdtemp(prefix='mini011_'))
LOG = dict(propagation={})
OLD = dict(world='TRX-001-MINI-010|world|P|{k}', boot='TRX-001-MINI-010|boot|{k}', perm='TRX-001-MINI-010|perm|{k}|{d}')
NOFLAG = {k: v for k, v in os.environ.items() if k not in ('MINI010_EXPERIMENT', 'MINI011_EXPERIMENT')}


def all_pass_status():
    return {n: dict(status='passed') for n in E.test_names(HERE / 'test_mini011.py')}


def build_delta(status, propagation, all_passed=True):
    inh = X.validate_report(None, E.MINI010_REPORT_SHA256)
    rep = dict(schema=E.DELTA_SCHEMA, protocol_commit=E.PROTOCOL_COMMIT, code=E.code_digests(), config=CFG,
               isolation=E.isolation_report(X, CFG),
               inherited=dict(report_sha256=E.MINI010_REPORT_SHA256, f8_ledger_sha256=E.PINNED['trx001_mini010/F8_ATTEMPT.json'],
                              passed=inh['passed'], problems=inh['problems'], python_matches_pin=inh.get('python_matches_pin')),
               propagation=propagation, tests=status, all_passed=all_passed,
               environment=M.versions(), note='synthetic stand-ins only; no experimental seed consumed; F8 not repeated')
    rep['report_digest'] = E.report_digest(rep)
    return rep


def write(path, rep, redigest=True):
    rep = copy.deepcopy(rep)
    if redigest:
        rep['report_digest'] = E.report_digest(rep)
    Path(path).write_text(json.dumps(rep, indent=2, sort_keys=True, default=float) + '\n')
    return E.sha_file(path)


class Identity(unittest.TestCase):
    def test_reviewed_inputs_byte_identical(self):
        E.check_pinned()
        for n, d in E.PINNED.items():
            self.assertEqual(E.sha_file(E.ROOT / n), d, n)

    def test_only_namespace_attributes_replaced(self):
        fresh = E.load_driver(apply_namespace=False)
        def same(a, b):
            if type(a) is not type(b):
                return False
            if inspect_module(a):
                return a.__name__ == b.__name__
            if callable(a) and hasattr(a, '__code__'):
                return a.__code__ == b.__code__
            if isinstance(a, type):
                return a.__qualname__ == b.__qualname__
            try:
                return bool(a == b)
            except Exception:
                return False
        names = {n for n in vars(fresh) if not n.startswith('__')} | {n for n in vars(X) if not n.startswith('__')}
        diff = sorted(n for n in names if n not in vars(fresh) or n not in vars(X) or not same(vars(fresh)[n], vars(X)[n]))
        self.assertEqual(diff, sorted(E.PATCHED))
        self.assertEqual((fresh.WORLD_LABEL, fresh.BOOT_LABEL, fresh.PERM_LABEL), (OLD['world'], OLD['boot'], OLD['perm']))

    def test_inherited_protocol_constants(self):
        self.assertEqual((X.DELTA, X.DELTA2, X.N_PERM, X.Q_POINTS), (0.5, 0.10, 5, 1001))
        self.assertEqual(X.LADDER, tuple(x / 2 for x in range(-4, 5)))
        self.assertEqual((X.SEEDS, X.PHASE1, X.PHASE2), ((1, 2, 3), 120, 480))
        self.assertEqual(X.ORDER, [(p, k) for k in (1, 2, 3) for p in (120, 480)])
        self.assertEqual((M.BUDGET, M.CHILD_DEADLINE, M.KILL_AT), E.LIMITS)
        self.assertEqual(E.LIMITS, (1200, 1080, 1170))
        self.assertEqual(X.PY_PIN, '3.12.16'); self.assertEqual(X.PINS, ('2.3.5', '1.17.0', '1.8.0', '7.2.2'))
        self.assertEqual(X.CONTROLS, tuple(f'C{i}' for i in range(1, 10)))
        self.assertEqual(set(X.CLASSES), {'SIGN-MISMATCH DOMINANT', 'SIGN-MISMATCH, SHARE UNRESOLVED', 'SIGN-MISMATCH CONTRIBUTORY',
                                          'MAGNITUDE (SHRINKAGE)', 'OTHER-PIPELINE DOMINANT', 'MARGINAL-SHIFT DOMINANT'})

    def test_main_never_uses_standin(self):
        tree = ast.parse((HERE / 'mini011.py').read_text())
        main = [n for n in tree.body if isinstance(n, ast.If) and 'main' in ast.unparse(n.test)][0]
        calls = [c for c in ast.walk(main) if isinstance(c, ast.Call) and getattr(c.func, 'id', '') == 'dispatch']
        self.assertTrue(calls); self.assertTrue(all(not c.keywords and len(c.args) == 1 for c in calls))

    def test_inherited_report_validates_unchanged_and_f8_untouched(self):
        led = E.ROOT / 'trx001_mini010' / 'F8_ATTEMPT.json'; st = led.stat()
        g = X.validate_report(None, E.MINI010_REPORT_SHA256)
        self.assertTrue(g['passed'], g['problems'])
        self.assertEqual((led.stat().st_mtime_ns, E.sha_file(led)), (st.st_mtime_ns, E.PINNED['trx001_mini010/F8_ATTEMPT.json']))
        self.assertFalse(any((E.ROOT / 'trx001_mini010').glob('F8_ATTEMPT*.bak')))


def inspect_module(a):
    import types
    return isinstance(a, types.ModuleType)


class Namespace(unittest.TestCase):
    def test_labels_applied_with_inherited_derivation(self):
        self.assertEqual((X.WORLD_LABEL, X.BOOT_LABEL, X.PERM_LABEL),
                         ('TRX-001-MINI-011|world|P|{k}', 'TRX-001-MINI-011|boot|{k}', 'TRX-001-MINI-011|perm|{k}|{d}'))
        for k in X.SEEDS:
            lab = f'TRX-001-MINI-011|world|P|{k}'
            self.assertEqual(X.exp_seed(k), int.from_bytes(hashlib.sha256(lab.encode()).digest()[:16], 'little'))
            self.assertEqual(X.exp_seed(k), M.derived(lab))
            self.assertNotEqual(X.exp_seed(k), M.derived(OLD['world'].format(k=k)))

    def test_common_random_numbers_literal_P(self):
        self.assertNotIn('{P}', CFG['world_label']); self.assertIn('|P|', CFG['world_label'])
        self.assertEqual(CFG['directions'], ['fwd', 'fwdsrc', 'rev', 'revsrc'])

    def test_isolation_against_prior_series(self):
        r = E.isolation_report(X, CFG)
        self.assertTrue(r['passed']); self.assertEqual(r['n_new'], 18)
        self.assertGreaterEqual(r['n_prior'], 100)
        prior = set(E.prior_labels(X))
        for lab in ('TRX-001-MINI-010|world|P|1', 'TRX-001-MINI-010|boot|3', 'TRX-001-MINI-010|perm|2|rev', 'TRX-001-MINI-009|world|P|1',
                    'TRX-001-MINI-008|world|P|2', 'TRX-001-MINI-010-FIXTURE-C1|planted|F8|1', 'TRX-001-MINI-009-FIXTURE|fx10a'):
            self.assertIn(lab, prior)
        self.assertTrue(X.check_seed_isolation())

    def test_isolation_detects_collisions(self):
        for key, val in (('world_label', OLD['world']), ('boot_label', 'TRX-001-MINI-009|boot|{k}'), ('perm_label', OLD['perm']),
                         ('world_label', 'TRX-001-MINI-011|world|{P}|{k}'), ('boot_label', 'TRX-001-MINI-011|world|P|{k}')):
            cfg = dict(CFG, **{key: val})
            self.assertFalse(E.isolation_report(X, cfg)['passed'], (key, val))
            with self.assertRaises(X.Stop):
                E.check_isolation(X, cfg)

    def test_v0_and_eff_b1_excluded(self):
        with mock.patch.object(M, 'derived', side_effect=lambda lab: E.V0_SEED if lab == 'TRX-001-MINI-011|world|P|1' else M.mini008().derived(lab)):
            self.assertFalse(E.isolation_report(X, CFG)['passed'])


class Gating(unittest.TestCase):
    def test_child1_refused_without_experiment_flag(self):
        d = TMP / 'gate_child'; d.mkdir()
        r = subprocess.run([sys.executable, str(HERE / 'mini011.py'), 'child1', '1'], capture_output=True, text=True, cwd=d, env=NOFLAG)
        self.assertNotEqual(r.returncode, 0); self.assertIn('REFUSED', r.stderr + r.stdout)
        self.assertEqual(list(d.iterdir()), [])                                                    # nothing built, nothing recorded

    def test_exp_world_refused_in_process(self):
        with mock.patch.dict(os.environ, {'MINI010_EXPERIMENT': ''}):
            with self.assertRaises(X.Stop):
                X.exp_world(120, 1)

    def test_standin_refused_under_experiment_flag(self):
        for flag in ('MINI010_EXPERIMENT', 'MINI011_EXPERIMENT'):
            with mock.patch.dict(os.environ, {flag: '1'}):
                with self.assertRaises(E.Refused):
                    E.dispatch(['child1', '1'], _standin=dict(provider=None, pins=False))

    def test_run_refusals_create_nothing(self):
        d = TMP / 'gate_run'; d.mkdir(); cwd = os.getcwd(); os.chdir(d)
        try:
            for args in (('0' * 64,), (E.sha_file(HERE / 'mini011.py'),), (E.sha_file(HERE / 'mini011.py'), '0' * 64)):
                with self.assertRaises(E.Refused):
                    E.run(*args)
            self.assertFalse((d / 'run').exists())
        finally:
            os.chdir(cwd)
        r = subprocess.run([sys.executable, str(HERE / 'mini011.py'), 'run', '--authorize', '0' * 64], capture_output=True, text=True, cwd=d, env=NOFLAG)
        self.assertNotEqual(r.returncode, 0); self.assertIn('REFUSED', r.stderr + r.stdout)

    def test_single_launch(self):
        d = TMP / 'launch'; d.mkdir()
        E.claim_run_dir(d)
        with self.assertRaises(E.Refused):
            E.claim_run_dir(d)


class Binding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = build_delta(all_pass_status(), E.expected_propagation(CFG, X))
        cls.path = TMP / 'delta_control.json'
        cls.sha = write(cls.path, cls.base)

    def gate(self, mutate, redigest=True, name='m'):
        rep = copy.deepcopy(self.base); mutate(rep)
        p = TMP / f'delta_{name}.json'; sha = write(p, rep, redigest)
        return E.validate_delta(p, sha, X)

    def test_positive_control_passes(self):
        g = E.validate_delta(self.path, self.sha, X)
        self.assertTrue(g['passed'], g['problems'])

    def test_reviewed_digest_required_and_bound(self):
        self.assertFalse(E.validate_delta(self.path, None, X)['passed'])
        self.assertFalse(E.validate_delta(self.path, '0' * 64, X)['passed'])
        p = TMP / 'delta_edited.json'; p.write_text(self.path.read_text() + ' ')
        self.assertFalse(E.validate_delta(p, self.sha, X)['passed'])

    def test_stripped_and_missing_sections_rejected(self):
        p = TMP / 'delta_stripped.json'; p.write_text(json.dumps(dict(all_passed=True, schema=E.DELTA_SCHEMA)))
        self.assertFalse(E.validate_delta(p, E.sha_file(p), X)['passed'])
        for key in ('code', 'config', 'isolation', 'inherited', 'propagation', 'tests', 'protocol_commit'):
            self.assertFalse(self.gate(lambda r, k=key: r.pop(k), name='drop_' + key)['passed'], key)
        self.assertFalse(self.gate(lambda r: r.__setitem__('report_digest', '0' * 64), redigest=False, name='digest')['passed'])

    def test_code_config_and_inherited_binding(self):
        for n in ('trx001_mini011/mini011.py', 'trx001_mini011/test_mini011.py', 'trx001_mini010/mini010.py', 'trx001_mini011/SEEDS_CONFIG.json'):
            self.assertFalse(self.gate(lambda r, n=n: r['code'].__setitem__(n, '0' * 64), name='code')['passed'], n)
        self.assertFalse(self.gate(lambda r: r['config'].__setitem__('boot_label', OLD['boot']), name='cfg')['passed'])
        self.assertFalse(self.gate(lambda r: r['isolation'].__setitem__('passed', False), name='iso')['passed'])
        self.assertFalse(self.gate(lambda r: r['inherited'].__setitem__('report_sha256', '0' * 64), name='inh1')['passed'])
        self.assertFalse(self.gate(lambda r: r['inherited'].__setitem__('passed', False), name='inh2')['passed'])
        self.assertFalse(self.gate(lambda r: r['inherited'].__setitem__('f8_ledger_sha256', '0' * 64), name='inh3')['passed'])

    def test_propagation_and_test_evidence_required(self):
        self.assertFalse(self.gate(lambda r: r['propagation']['phase1']['2'].__setitem__('world_label', OLD['world'].format(k=2)), name='pr1')['passed'])
        self.assertFalse(self.gate(lambda r: r['propagation'].__setitem__('grandchild_perm_label_effective', False), name='pr2')['passed'])
        self.assertFalse(self.gate(lambda r: r['propagation']['aggregate'].__setitem__('boot_labels', []), name='pr3')['passed'])
        n = sorted(self.base['tests'])[2]
        self.assertFalse(self.gate(lambda r: r['tests'].__setitem__(n, dict(status='failed')), name='t1')['passed'])
        self.assertFalse(self.gate(lambda r: r['tests'].pop(n), name='t2')['passed'])
        self.assertFalse(self.gate(lambda r: r['tests'].__setitem__(n, dict(status='skipped', reason='x')), name='t3')['passed'])
        self.assertFalse(self.gate(lambda r: r.__setitem__('all_passed', False), name='t4')['passed'])

    def test_combined_gate_requires_both(self):
        self.assertTrue(E.combined_gate(X, self.path, self.sha)['passed'])
        self.assertFalse(E.combined_gate(X, self.path, '0' * 64)['passed'])
        with mock.patch.object(E, 'MINI010_REPORT_SHA256', '0' * 64):
            g = E.combined_gate(X, self.path, self.sha)
            self.assertFalse(g['passed']); self.assertFalse(g['inherited']['passed'])


def wrapper_script(delta_path):
    return f'''import sys
sys.path.insert(0, {str(HERE)!r})
import mini011 as E
prov = lambda X, P, k: X.fixture_world(P, X.FIXTURE_TAGS[k - 1])
E.dispatch(sys.argv[1:], _standin=dict(provider=prov, pins=False, delta_report={str(delta_path)!r}))
'''


class Propagation(unittest.TestCase):
    """Namespace propagation through real child, grandchild and aggregation processes under the inherited supervisor, on fixture worlds."""

    @classmethod
    def setUpClass(cls):
        cls.d = TMP / 'prop'; cls.d.mkdir()
        cls.delta = cls.d / 'delta_control.json'
        cls.delta_sha = write(cls.delta, build_delta(all_pass_status(), E.expected_propagation(CFG, X)))
        cls.wrap = cls.d / 'standin.py'; cls.wrap.write_text(wrapper_script(cls.delta))
        child_argv = lambda P, k, anchor: ([sys.executable, str(cls.wrap), 'child1', str(k)] if P == X.PHASE1
                                           else [sys.executable, str(cls.wrap), 'child2', str(k), '--anchor', anchor])
        env = dict(NOFLAG, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', PYTHONHASHSEED='0')
        cls.env = env
        cls.summary = M.supervise(X.ORDER, child_argv, [sys.executable, str(cls.wrap), 'aggregate', '--report-sha256', cls.delta_sha],
                                  cls.d / 'run', limits=E.LIMITS, env=env, anchor_of=X._anchor_of)
        cls.rd = cls.d / 'run'
        cls.agg = json.loads((cls.rd / 'aggregate.json').read_text())
        cls.term = json.loads((cls.rd / 'terminal.json').read_text())

    def rerun_aggregate(self, name, sha, mutate=None):
        d = self.d / name; shutil.copytree(self.rd, d)
        if mutate:
            mutate(d)
        r = subprocess.run([sys.executable, str(self.wrap), 'aggregate', '--report-sha256', sha], cwd=d, env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        return json.loads((d / 'aggregate.json').read_text()), json.loads((d / 'terminal.json').read_text())

    def test_supervised_run_complete(self):
        self.assertEqual(self.summary['status'], 'COMPLETE', self.summary)
        self.assertEqual(self.summary['completed'], ['P120k1', 'P480k1', 'P120k2', 'P480k2', 'P120k3', 'P480k3'])
        self.assertEqual(self.agg['status'], 'COMPLETE')

    def test_phase1_children_use_mini011_world_seeds(self):
        obs = {}
        for k in X.SEEDS:
            r = json.loads((self.rd / f'mini011_ns_phase1_k{k}.json').read_text())
            self.assertEqual(r['world_label'], CFG['world_label'].format(k=k))
            self.assertEqual(int(r['world_seed']), M.derived(CFG['world_label'].format(k=k)))
            self.assertEqual(r['requested'], [120, 480])                                           # one seed, both worlds (common random numbers)
            self.assertEqual((r['config_sha256'], r['driver_sha256']), (E.PINNED['trx001_mini011/SEEDS_CONFIG.json'], E.PINNED['trx001_mini010/mini010.py']))
            obs[str(k)] = dict(world_label=r['world_label'], world_seed=r['world_seed'], requested=r['requested'])
        LOG['propagation']['phase1'] = obs

    def test_phase2_children_use_mini011_perm_labels(self):
        obs = {}
        for k in X.SEEDS:
            r = json.loads((self.rd / f'mini011_ns_phase2_k{k}.json').read_text())
            self.assertEqual(r['perm_labels'], [CFG['perm_label'].format(k=k, d=d) for d in CFG['directions']])
            obs[str(k)] = dict(perm_labels=r['perm_labels'])
        LOG['propagation']['phase2'] = obs

    def test_grandchild_scorer_uses_mini011_perm_label(self):
        """The `python -I mini010.py score-clean10` grandchild receives the permutation label through argv: its Z errors equal the in-process
        ones (C6 passed) and differ from what the MINI-010 label would give."""
        man = json.loads((self.rd / 'phase1_k1.json').read_text())
        rec = json.loads((self.rd / 'rec_k1.json').read_text())
        self.assertTrue(rec['arms_forward']['passed'] and rec['arms_reverse']['passed'])
        gc_out = json.loads((self.rd / 'archal_fwd_k1' / 'arms_orig.json').read_text())
        args = (self.rd / man['files']['frozen_P120']['name'], self.rd / 'archal_fwd_k1' / 'dest_orig.npz', man['P120']['frozen_sha256'],
                self.rd / man['files']['qgrid_P120']['name'])
        new = X.clean_arms(*args, CFG['perm_label'].format(k=1, d='fwd'))
        old = X.clean_arms(*args, OLD['perm'].format(k=1, d='fwd'))
        self.assertEqual(gc_out['Zerr'], new['Zerr']); self.assertEqual(gc_out['Zerr'], rec['arm_hashes']['S1']['Zerr'])
        self.assertNotEqual(old['Zerr'], new['Zerr'])
        LOG['propagation']['grandchild_perm_label_effective'] = True

    def test_aggregate_uses_mini011_boot_label_and_combined_gate(self):
        r = json.loads((self.rd / 'mini011_ns_aggregate.json').read_text())
        self.assertEqual(r['boot_labels'], [CFG['boot_label'].format(k=k) for k in X.SEEDS])
        LOG['propagation']['aggregate'] = dict(boot_labels=r['boot_labels'])
        g = self.agg['fixture_gate']
        self.assertTrue(g['passed'] and g['inherited']['passed'] and g['delta']['passed'], g)
        self.assertEqual(g['delta']['report_sha256'], self.delta_sha)
        self.assertTrue(self.agg['evaluation']['controls']['C9'])
        anchors = json.loads((self.rd / 'anchors.json').read_text())
        _, data = X.verify_evidence(self.rd, anchors, enforce_pins=False)
        sc = data[1]['sc']
        got = self.agg['seed_results']['1']['forward']['Harm']
        new = X.analyze_seed(1, sc, M.BootDraws(sc['S1']['day'], CFG['boot_label'].format(k=1)))['forward']['Harm']
        old = X.analyze_seed(1, sc, M.BootDraws(sc['S1']['day'], OLD['boot'].format(k=1)))['forward']['Harm']
        self.assertEqual((got['ci_low'], got['ci_high']), (new['ci_low'], new['ci_high']))
        self.assertNotEqual((old['ci_low'], old['ci_high']), (new['ci_low'], new['ci_high']))
        LOG['propagation']['aggregate_boot_label_effective'] = True

    def test_terminal_record_from_inherited_aggregate(self):
        t = self.term
        self.assertEqual(t['status'], 'COMPLETE'); self.assertIsInstance(t['target_met'], bool)
        self.assertEqual(t['label'], self.agg['evaluation']['classification']['label'])
        for k in ('1', '2', '3'):
            s, f = t['seeds'][k], self.agg['seed_results'][k]['forward']
            self.assertEqual(s['reversal_minus_removal']['delta'], -f['PM']['delta'])
            self.assertEqual((s['reversal_minus_removal']['ci_low'], s['reversal_minus_removal']['ci_high']), (-f['PM']['ci_high'], -f['PM']['ci_low']))
            self.assertEqual(s['gain_recalibration'], f['Gain_D'])
            self.assertIn('B', s['source_fwd']); self.assertIn('P8_rem_minus_drift', s)

    def test_c9_fails_with_wrong_or_stripped_delta_report(self):
        agg, term = self.rerun_aggregate('agg_wrong', '0' * 64)
        self.assertEqual(agg['evaluation']['classification']['label'], 'CONTROL-FAILED')
        self.assertEqual(agg['evaluation']['classification']['failed_controls'], ['C9'])
        self.assertFalse(term['target_met'])
        stripped = self.d / 'delta_stripped.json'; stripped.write_text(json.dumps(dict(schema=E.DELTA_SCHEMA, all_passed=True)))
        wrap = self.d / 'standin_stripped.py'; wrap.write_text(wrapper_script(stripped))
        d = self.d / 'agg_stripped'; shutil.copytree(self.rd, d)
        r = subprocess.run([sys.executable, str(wrap), 'aggregate', '--report-sha256', E.sha_file(stripped)], cwd=d, env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        self.assertEqual(json.loads((d / 'aggregate.json').read_text())['evaluation']['classification']['failed_controls'], ['C9'])

    def test_partial_evidence_is_hold(self):
        agg, term = self.rerun_aggregate('agg_partial', self.delta_sha, mutate=lambda d: (d / 'rec_k3.json').unlink())
        self.assertEqual(agg['status'], 'HOLD'); self.assertNotIn('seed_results', agg)
        self.assertEqual(term['status'], 'HOLD'); self.assertFalse(term['target_met'])


def iv(x):
    return dict(delta=x, ci_low=x - .1, ci_high=x + .1)


def synth_agg(classification, source=('CONFIRMED', 'CONFIRMED'), p0='SUPPORTED', controls_ok=True):
    fwd = {n: iv(.3) for n in ('Gain_B', 'Gain_C', 'Gain_D', 'PM', 'Harm', 'Total', 'Rem', 'baseline_shift', 'sstar')}
    fwd['info_gate'] = dict(cls='INFORMATION-UNCHANGED')
    seed = dict(forward=fwd, source_fwd=dict(B=iv(.05), rho=-.15), source_rev=dict(B=iv(.2), rho=.38), P8_rem_minus_drift=iv(-.2),
                reverse=dict(Harm=iv(.25)))
    return dict(status='COMPLETE', seed_results={k: seed for k in '123'},
                evaluation=dict(classification=classification, source=dict(forward=source[0], reverse=source[1]),
                                predictions=dict(P0=p0), controls={c: controls_ok for c in X.CONTROLS}))


class Terminal(unittest.TestCase):
    def test_only_the_sole_target_class_meets_the_target(self):
        t = E.terminal(synth_agg(dict(label=E.TARGET, classes=[E.TARGET], retrospective_only=False)))
        self.assertTrue(t['target_met']); self.assertIsNone(t['withheld'])
        for cl in (dict(label='SIGN-MISMATCH, SHARE UNRESOLVED', classes=['SIGN-MISMATCH, SHARE UNRESOLVED']),
                   dict(label='COMPOSITE', classes=[E.TARGET, 'MAGNITUDE (SHRINKAGE)']),
                   dict(label='UNRESOLVED-MECHANISM', subtype='UNDERPOWERED', rejected=[]),
                   dict(label='PREMISE-NOT-REPLICATED', premise='MIXED/UNRESOLVED', detail='transfer harm not replicated'),
                   dict(label='CONTROL-FAILED', failed_controls=['C6'], detail='no mechanism classification issued')):
            t = E.terminal(synth_agg(cl))
            self.assertFalse(t['target_met'], cl); self.assertEqual(t['withheld']['label'], cl['label'])

    def test_source_weak_is_reported_with_reason(self):
        t = E.terminal(synth_agg(dict(label='SOURCE-WEAK', source=dict(forward='WEAK', reverse='CONFIRMED'), detail='no mechanism classification issued'),
                                 source=('WEAK', 'CONFIRMED')))
        self.assertFalse(t['target_met']); self.assertEqual(t['label'], 'SOURCE-WEAK'); self.assertIn('no mechanism', t['withheld']['reason'])

    def test_inconsistent_target_is_not_counted(self):
        for kw in (dict(source=('WEAK', 'CONFIRMED')), dict(p0='MIXED/UNRESOLVED'), dict(controls_ok=False)):
            t = E.terminal(synth_agg(dict(label=E.TARGET, classes=[E.TARGET]), **kw))
            self.assertFalse(t['target_met']); self.assertTrue(t['withheld'].startswith('INCONSISTENT'))

    def test_incomplete_is_hold(self):
        t = E.terminal(dict(status='HOLD', problems=['k2: missing phase record'], evaluation='WITHHELD'))
        self.assertEqual((t['status'], t['target_met']), ('HOLD', False))
        self.assertIn('SOURCE-WEAK', t['mini010_e_status'])


class Recorder(unittest.TextTestResult):
    def __init__(self, *a, **k):
        super().__init__(*a, **k); self.status = {}

    @staticmethod
    def _n(t):
        return f'{type(t).__name__}.{t._testMethodName}'

    def addSuccess(self, t):
        super().addSuccess(t); self.status[self._n(t)] = dict(status='passed')

    def addSkip(self, t, reason):
        super().addSkip(t, reason); self.status[self._n(t)] = dict(status='skipped', reason=reason)

    def addFailure(self, t, err):
        super().addFailure(t, err); self.status[self._n(t)] = dict(status='failed')

    def addError(self, t, err):
        super().addError(t, err); self.status[self._n(t)] = dict(status='error')


def main():
    write_report = '--write-report' in sys.argv
    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    res = unittest.TextTestRunner(verbosity=2, resultclass=Recorder).run(suite)
    status = {n: res.status.get(n, dict(status='missing')) for n in E.test_names(HERE / 'test_mini011.py')}
    if not (res.wasSuccessful() and all(v['status'] == 'passed' for v in status.values())):
        print('FAILED; no delta report written'); return 1
    rep = build_delta(status, LOG['propagation'])
    tmp = TMP / 'DELTA_REPORT_candidate.json'; sha = write(tmp, rep)
    g = E.validate_delta(tmp, sha, X)                                                               # the published report must pass the gate run enforces
    print('delta gate:', json.dumps(dict(passed=g['passed'], problems=g['problems'], python_matches_pin=rep['inherited']['python_matches_pin'],
                                         environment=rep['environment'])))
    if not g['passed']:
        print('FAILED: assembled delta report does not validate'); return 1
    if not write_report:
        print('candidate delta report (not written; use --write-report) sha256', sha, 'at', tmp); return 0
    E.DELTA_REPORT_PATH.write_text(tmp.read_text())
    print('DELTA_REPORT.json written; sha256', E.sha_file(E.DELTA_REPORT_PATH))
    return 0


if __name__ == '__main__':
    sys.exit(main())
