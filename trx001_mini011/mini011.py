"""TRX-001-MINI-011-I: separately pinned entry point for one final fresh-seed replication of the MINI-010 protocol.

Protocol: 250d9838561869f3cb022cf247c543d7a229a694 (trx001_mini011/PLAN.md). Candidate only; NOT executed on experimental seeds.

What this file does, and nothing else:
  * loads the reviewed MINI-010 driver (trx001_mini010/mini010.py) only if it is byte-identical to the reviewed digest;
  * sets the three seed namespaces from SEEDS_CONFIG.json (world, boot, perm) and a wider seed-isolation check;
  * routes every child process and the aggregator through this file, so the namespaces reach every process;
  * binds control C9 to BOTH the unchanged reviewed MINI-010 report (validating the unchanged MINI-010 code) AND the MINI-011 delta
    report (validating this entry point, its configuration and the propagation evidence);
  * writes terminal.json: the protocol's terminal decision, derived only from the inherited aggregate.
Scientific definitions, arms, controls, thresholds, classifier, bootstrap, margins, pins and resource limits are the inherited objects,
unchanged (test_mini011.Identity checks that no other attribute of the driver is replaced).

  python mini011.py plan
  python mini011.py run --authorize SHA256(mini011.py) --report-sha256 SHA256(reviewed DELTA_REPORT.json)
  python mini011.py child1 k | child2 k --anchor A | aggregate --report-sha256 S        (supervisor only)
HFX-001 STOP. Activation NONE.
"""
import os, sys, json, hashlib, importlib.util, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MINI010_PATH = ROOT / 'trx001_mini010' / 'mini010.py'
CONFIG_PATH = HERE / 'SEEDS_CONFIG.json'
DELTA_REPORT_PATH = HERE / 'DELTA_REPORT.json'
PROTOCOL_COMMIT = '250d9838561869f3cb022cf247c543d7a229a694'

# reviewed and immutable inputs (MINI-010-I-C1 candidate 89f18985, verified at a1b0bc72)
PINNED = {
    'trx001_mini010/mini010.py': '6a6db0b1916cb7be11e8d1e4531cd697b6cd636ae8914516fa7bbcda1b080f49',
    'trx001_mini010/fixtures010.py': 'abfe41bb368f1bfebe72a25b8e2e1b049af3c9c4d04381a0292004a77cb5d1c6',
    'trx001_mini010/test_mini010.py': 'f416558ef351b6721135fa463ae40b7dffc875b428f2afa3ab9a4e090ddd0a4d',
    'trx001_mini010/PLAN.md': '6af498f084bc708d4301aa43d2860c63d2f1aaf901b643ed1f3885a0df99fde0',
    'trx001_mini010/F8_ATTEMPT.json': '8f909986e6d703c30e6c8632e1886e55c77caa9864b49b0237abf42da381a30c',
    'trx001_mini010/FIXTURE_REPORT.json': 'a6cbbe9caca49cac02852a1f5cceb19a8fd5aed548aed1e90a93efd9d568de51',
    'trx001_mini010/FIXTURE_PARAMS.json': '1c6aada1a538e66612c8de3056a4fa0e8083e2b8eca21ff5e9e861495992a07a',
    'trx001_mini010/FIXTURE_PARAMS_ADDENDUM.json': '4e208c7c179dbafb72d121e34e1d7d67bde2452c07a73695e31de91c0e06aa42',
    'trx001_mini010/FIXTURE_PARAMS_C1.json': 'fd62b90e2248e42eaac5d04d5ea01f7f1b3d50a322e68e29b0dacb3d5eb8aa63',
    'trx001_mini009/mini009.py': 'e47e53d04d3139c45dc1f113f87cedd69f676d616228e4a301b7425e240a2da2',
    'trx001_mini008/mini008.py': '72e15914fa2d082202ce5c6db6775997336a2fc14ed08043f9c45c5305a3c002',
    'trx001_mini011/PLAN.md': '8d172ce6012b6335f020f664d64326dbb5ae8e6f3a0a56fe952fc89f8a67237f',
    'trx001_mini011/SEEDS_CONFIG.json': '28b81c11e250785e9b855f6688c19510464c9ef9183f779e89fdd17c607bf66e',
}
MINI010_REPORT_SHA256 = PINNED['trx001_mini010/FIXTURE_REPORT.json']
DELTA_SCHEMA = 'TRX-001-MINI-011-DELTA-REPORT-1'
PATCHED = ('WORLD_LABEL', 'BOOT_LABEL', 'PERM_LABEL', 'check_seed_isolation')   # the only driver attributes this file replaces
LIMITS = (1200, 1080, 1170)                                                      # budget, last-start boundary, computation cutoff (inherited)
TARGET = 'SIGN-MISMATCH DOMINANT'


class Refused(SystemExit):
    pass


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def check_pinned():
    bad = [n for n, d in PINNED.items() if not (ROOT / n).is_file() or sha_file(ROOT / n) != d]
    if bad:
        raise Refused('REFUSED: reviewed inputs differ from their pinned digests: ' + ', '.join(bad))


def load_config():
    if sha_file(CONFIG_PATH) != PINNED['trx001_mini011/SEEDS_CONFIG.json']:
        raise Refused('REFUSED: SEEDS_CONFIG.json differs from its pinned digest')
    return json.loads(CONFIG_PATH.read_text())


def load_driver(apply_namespace=True):
    """The reviewed MINI-010 driver, byte-identical, with the MINI-011 namespaces applied (the only change)."""
    check_pinned()
    if str(MINI010_PATH.parent) not in sys.path:                                  # the inherited validator imports fixtures010 (which imports
        sys.path.append(str(MINI010_PATH.parent))                                 # mini010) by name, as when it was reviewed from that directory
    spec = importlib.util.spec_from_file_location('mini010_for_mini011', MINI010_PATH)
    X = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(X)
    if apply_namespace:
        cfg = load_config()
        if tuple(cfg['seeds']) != X.SEEDS or tuple(cfg['worlds']) != (X.PHASE1, X.PHASE2):
            raise Refused('REFUSED: configured seeds or worlds differ from the inherited protocol')
        X.WORLD_LABEL, X.BOOT_LABEL, X.PERM_LABEL = cfg['world_label'], cfg['boot_label'], cfg['perm_label']
        X.check_seed_isolation = lambda: check_isolation(X, cfg)
    return X


# ----------------------------------------------------------------------------------------------------------------------
# seed isolation (MINI-008 .. MINI-010, earlier exploratory series, every fixture stream, V0 and EFF-B1)
# ----------------------------------------------------------------------------------------------------------------------
V0_SEED = 987431620                                                   # trx001_v0/v0.py
EFF_B1_SEED = 233083128050318761514535500396899705184                # trx001_eff_c/README.md


def prior_labels(X):
    """Every seed label used before MINI-011 that this repository defines (V1 has no committed seeds)."""
    ks, M = (1, 2, 3), X.M
    labs = [f'TRX-001-MINI|world|{w}|{k}' for w in 'ABC' for k in ks]
    labs += [f'TRX-001-MINI-002|world|B|{k}' for k in ks]
    labs += [f'TRX-001-MINI-003|world|{w}|{k}' for w in 'AB' for k in ks]
    labs += [f'TRX-001-MINI-{s}|world|{w}|{k}' for s in ('004', '005') for w in 'ABCDE' for k in ks]
    labs += [f'TRX-001-MINI-008|world|P|{k}' for k in ks]
    labs += [M.EXP_LABEL.format(k=k) for k in ks] + [M.BOOT_LABEL.format(k=k) for k in ks]
    labs += [f'TRX-001-MINI-010|world|P|{k}' for k in ks] + [f'TRX-001-MINI-010|boot|{k}' for k in ks]
    labs += [f'TRX-001-MINI-010|perm|{k}|{d}' for k in ks for d in ('fwd', 'fwdsrc', 'rev', 'revsrc')]
    labs += [M.FIX_PREFIX + t for t in ('fxa', 'fxb', 'fxc', 'fxd', 'fxe', 'fxf', 'fx10a', 'fx10b', 'fx10c')]
    fx = ('F1', 'F2', 'F3', 'F3b', 'F4', 'F5', 'F6', 'F7', 'F8')
    labs += [f'TRX-001-MINI-010-FIXTURE|planted|{f}|{k}' for f in fx for k in ks] + [f'TRX-001-MINI-010-FIXTURE|boot|{k}' for k in ks]
    labs += [f'TRX-001-MINI-010-FIXTURE-C1|{s}|F8|{k}' for s in ('planted', 'boot') for k in ks]
    return labs


def new_labels(cfg):
    ks = cfg['seeds']
    return ([cfg['world_label'].format(k=k) for k in ks] + [cfg['boot_label'].format(k=k) for k in ks]
            + [cfg['perm_label'].format(k=k, d=d) for k in ks for d in cfg['directions']])


def isolation_report(X, cfg):
    try:
        if '{P}' in cfg['world_label']:
            raise KeyError('P')
        new = new_labels(cfg)
    except (KeyError, IndexError, ValueError):
        return dict(passed=False, n_new=0, n_prior=0, world_seeds={}, why='malformed label template')
    old = prior_labels(X)
    nd = [X.M.derived(x) for x in new]
    od = set(X.M.derived(x) for x in old) | {V0_SEED, EFF_B1_SEED}
    ok = (len(set(new)) == len(new) and not set(new) & set(old) and len(set(nd)) == len(nd) and not set(nd) & od
          and all(x.startswith('TRX-001-MINI-011|') for x in new))
    return dict(passed=bool(ok), n_new=len(new), n_prior=len(od), world_seeds={str(k): str(X.M.derived(cfg['world_label'].format(k=k))) for k in cfg['seeds']})


def check_isolation(X, cfg):
    r = isolation_report(X, cfg)
    if not r['passed']:
        raise X.Stop('MINI-011 seed namespaces are not isolated from prior seeds')
    return True


# ----------------------------------------------------------------------------------------------------------------------
# validation binding (control C9 = inherited reviewed report AND MINI-011 delta report)
# ----------------------------------------------------------------------------------------------------------------------
def code_digests():
    d = {n: sha_file(ROOT / n) for n in PINNED}
    for n in ('trx001_mini011/mini011.py', 'trx001_mini011/test_mini011.py'):
        d[n] = sha_file(ROOT / n)
    return d


def canon(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), default=float)


def report_digest(rep):
    return hashlib.sha256(canon({k: v for k, v in rep.items() if k != 'report_digest'}).encode()).hexdigest()


def expected_propagation(cfg, X):
    ks = cfg['seeds']
    return dict(
        phase1={str(k): dict(world_label=cfg['world_label'].format(k=k), world_seed=str(X.M.derived(cfg['world_label'].format(k=k))), requested=[120, 480]) for k in ks},
        phase2={str(k): dict(perm_labels=[cfg['perm_label'].format(k=k, d=d) for d in cfg['directions']]) for k in ks},
        aggregate=dict(boot_labels=[cfg['boot_label'].format(k=k) for k in ks]),
        grandchild_perm_label_effective=True, aggregate_boot_label_effective=True)


def validate_delta(report_path=None, reviewed_sha=None, X=None):
    p = Path(report_path or DELTA_REPORT_PATH)
    out = dict(passed=False, problems=[], report_sha256=None)
    pr = out['problems']
    try:
        X = X or load_driver()
        cfg = load_config()
        raw = p.read_bytes(); out['report_sha256'] = hashlib.sha256(raw).hexdigest()
        rep = json.loads(raw)
    except (OSError, ValueError, SystemExit) as e:
        pr.append(f'delta report or inputs unreadable: {e}'); out['why'] = pr[0]; return out
    if not reviewed_sha:
        pr.append('no reviewed delta-report digest supplied')
    elif out['report_sha256'] != reviewed_sha:
        pr.append('delta report differs from the reviewed digest')
    need = ('schema', 'protocol_commit', 'code', 'config', 'isolation', 'inherited', 'propagation', 'tests', 'all_passed', 'report_digest')
    if not isinstance(rep, dict) or rep.get('schema') != DELTA_SCHEMA or any(k not in rep for k in need):
        pr.append('delta report schema or required sections missing')
    else:
        if rep['report_digest'] != report_digest(rep):
            pr.append('delta report digest does not match its content')
        if rep['all_passed'] is not True:
            pr.append('delta report all_passed is not true')
        if rep['protocol_commit'] != PROTOCOL_COMMIT:
            pr.append('protocol commit differs')
        if rep['code'] != code_digests():
            pr.append('code or input digests differ from current files')
        if rep['config'] != cfg:
            pr.append('seed configuration differs')
        if rep['isolation'] != isolation_report(X, cfg):
            pr.append('isolation record differs from recomputation')
        inh = rep['inherited']
        if (inh.get('report_sha256'), inh.get('f8_ledger_sha256'), inh.get('passed')) != (MINI010_REPORT_SHA256, PINNED['trx001_mini010/F8_ATTEMPT.json'], True):
            pr.append('inherited MINI-010 binding missing or failed')
        if rep['propagation'] != expected_propagation(cfg, X):
            pr.append('namespace propagation evidence missing or different')
        names = test_names(ROOT / 'trx001_mini011' / 'test_mini011.py')
        if sorted(rep['tests']) != names:
            pr.append('test list differs from the test file')
        elif any(v.get('status') != 'passed' for v in rep['tests'].values()):
            pr.append('not every MINI-011 test passed')
    out['passed'] = not pr
    out['why'] = None if out['passed'] else '; '.join(pr[:6])
    return out


def test_names(path):
    import ast
    t = ast.parse(Path(path).read_text())
    return sorted(f'{c.name}.{f.name}' for c in t.body if isinstance(c, ast.ClassDef)
                  for f in c.body if isinstance(f, ast.FunctionDef) and f.name.startswith('test'))


def combined_gate(X, delta_path=None, delta_sha=None):
    inherited = X.validate_report(None, MINI010_REPORT_SHA256)          # unchanged MINI-010 code against its reviewed report
    delta = validate_delta(delta_path, delta_sha, X)                    # the new entry point and configuration against the delta report
    passed = bool(inherited['passed'] and delta['passed'])
    return dict(passed=passed, inherited=dict(passed=inherited['passed'], problems=inherited['problems'], report_sha256=inherited.get('report_sha256')),
                delta=delta, why=None if passed else '; '.join(x for x in (inherited.get('why'), delta.get('why')) if x))


# ----------------------------------------------------------------------------------------------------------------------
# terminal decision (protocol §Decision; derived from the inherited aggregate only)
# ----------------------------------------------------------------------------------------------------------------------
def flip(iv):
    return dict(delta=-iv['delta'], ci_low=-iv['ci_high'], ci_high=-iv['ci_low'])


def terminal(agg):
    out = dict(series='TRX-001-MINI-011', protocol=PROTOCOL_COMMIT, mini010_e_status='SOURCE-WEAK (70cf092e), unchanged; never pooled or replaced',
               notes=['a missed target alone cannot establish the opposite mechanism',
                      'performance recovery (Gain_D) is reported separately from causal attribution',
                      'a positive classification does not isolate all drift or establish useful size, novelty, autonomous recognition or market applicability',
                      'series closes after reporting; no retries, substitutions or follow-on confirmation'])
    if agg.get('status') != 'COMPLETE' or not isinstance(agg.get('evaluation'), dict):
        out.update(status='HOLD', target_met=False, label=None, withheld='incomplete or unverified evidence (partial evidence kept under HOLD)',
                   problems=agg.get('problems'))
        return out
    ev = agg['evaluation']; cl = ev['classification']
    sole = cl.get('label') == TARGET and cl.get('classes') == [TARGET]
    consistent = (ev['source'] == dict(forward='CONFIRMED', reverse='CONFIRMED') and ev['predictions'].get('P0') == 'SUPPORTED'
                  and all(ev['controls'].values()))
    out.update(status='COMPLETE', label=cl.get('label'), classes=cl.get('classes'), target_met=bool(sole and consistent),
               source=ev['source'], controls=ev['controls'], predictions=ev['predictions'],
               withheld=None if sole else dict(label=cl.get('label'), reason=cl.get('detail') or cl.get('subtype') or f'not the sole {TARGET} class',
                                               failed_controls=cl.get('failed_controls'), rejected=cl.get('rejected'), classes=cl.get('classes')))
    if sole and not consistent:
        out['withheld'] = 'INCONSISTENT: target label without confirmed sources, P0 or all controls'
    seeds = {}
    for k, r in agg['seed_results'].items():
        f = r['forward']
        seeds[k] = dict(source_fwd=r['source_fwd'], source_rev=r['source_rev'],
                        gain_removal=f['Gain_B'], gain_reversal=f['Gain_C'], gain_recalibration=f['Gain_D'],
                        reversal_minus_removal=flip(f['PM']), PM=f['PM'], Harm=f['Harm'], Total=f['Total'], Rem=f['Rem'],
                        baseline_shift=f['baseline_shift'], P8_rem_minus_drift=r['P8_rem_minus_drift'], sstar=f['sstar'],
                        info_gate=f['info_gate'], reverse=r['reverse'])
    out['seeds'] = seeds
    return out


# ----------------------------------------------------------------------------------------------------------------------
# processes
# ----------------------------------------------------------------------------------------------------------------------
def _ns_record(X, name, body):
    rec = dict(body, config_sha256=sha_file(CONFIG_PATH), entry_sha256=sha_file(__file__), driver_sha256=sha_file(MINI010_PATH))
    Path(name).write_text(json.dumps(rec, indent=2, sort_keys=True) + '\n')


def dispatch(argv, _standin=None):
    """Child/aggregate dispatch. `_standin` (tests only) supplies fixture worlds and disables pin enforcement; it is refused whenever an
    experiment flag is set, and `__main__` never passes it."""
    experiment = os.environ.get('MINI011_EXPERIMENT') == '1' or os.environ.get('MINI010_EXPERIMENT') == '1'
    if _standin is not None and experiment:
        raise Refused('REFUSED: stand-in worlds are never used under an experiment flag')
    pins = True if _standin is None else _standin.get('pins', True)
    X = load_driver()
    cmd = argv[0]
    if cmd == 'child1':
        k = int(argv[1])
        if _standin is None and os.environ.get('MINI011_EXPERIMENT') != '1':
            raise Refused('REFUSED: experimental seeds are consumed only by an authorized MINI-011 supervisor run')
        requested = []

        def recorder(P, kk):
            requested.append(P)
            return _standin['provider'](X, P, kk)
        _ns_record(X, f'mini011_ns_phase1_k{k}.json', dict(world_label=X.WORLD_LABEL.format(k=k), world_seed=str(X.exp_seed(k))))
        X.child1(k, provider=None if _standin is None else recorder, pins=pins)
        if _standin is not None:
            r = json.loads(Path(f'mini011_ns_phase1_k{k}.json').read_text()); r['requested'] = requested
            Path(f'mini011_ns_phase1_k{k}.json').write_text(json.dumps(r, indent=2, sort_keys=True) + '\n')
    elif cmd == 'child2':
        k = int(argv[1])
        _ns_record(X, f'mini011_ns_phase2_k{k}.json', dict(perm_labels=[X.PERM_LABEL.format(k=k, d=d) for d in ('fwd', 'fwdsrc', 'rev', 'revsrc')]))
        X.child2(k, argv[argv.index('--anchor') + 1] if '--anchor' in argv else None, pins=pins)
    elif cmd == 'aggregate':
        delta_sha = argv[argv.index('--report-sha256') + 1] if '--report-sha256' in argv else None
        delta_path = None if _standin is None else _standin.get('delta_report')
        X.fixture_gate = lambda report_path=None, reviewed_sha=None: combined_gate(X, delta_path, delta_sha)
        _ns_record(X, 'mini011_ns_aggregate.json', dict(boot_labels=[X.BOOT_LABEL.format(k=k) for k in X.SEEDS]))
        agg = X.aggregate('.', enforce_pins=pins, report_sha=delta_sha)
        Path('terminal.json').write_text(json.dumps(terminal(agg), indent=2, sort_keys=True, default=float) + '\n')
    else:
        raise SystemExit(__doc__)


def plan():
    X = load_driver(); cfg = load_config()
    print(json.dumps(dict(protocol=PROTOCOL_COMMIT, config=cfg, limits=dict(zip(('budget_s', 'last_start_s', 'cutoff_s'), LIMITS)),
                          pins=X.PINS, python=X.PY_PIN, serial=True, solver_threads=1, order=[f'phase{1 if p == X.PHASE1 else 2}|k{k}' for p, k in X.ORDER],
                          entry_sha256=sha_file(__file__), driver_sha256=sha_file(MINI010_PATH), inherited_report_sha256=MINI010_REPORT_SHA256), indent=2))


def claim_run_dir(cwd='.'):
    """One authorized launch maximum: the run directory must not exist."""
    p = Path(cwd) / 'run'
    try:
        p.mkdir()
    except FileExistsError:
        raise Refused('REFUSED: run/ already exists; MINI-011 allows one launch and no retries')
    return p


def run(authorize, report_sha=None):
    import psutil
    me = sha_file(__file__)
    if authorize != me:
        raise Refused('REFUSED: --authorize must equal the sha256 of mini011.py (separate single-run release required)')
    if not report_sha:
        raise Refused('REFUSED: --report-sha256 (the reviewed MINI-011 delta-report digest) is required at preflight')
    X = load_driver()
    gate = combined_gate(X, None, report_sha)
    if not gate['passed']:
        raise Refused('REFUSED: control C9: ' + str(gate['why']))
    X.M.require_pins(); X.check_seed_isolation()
    if (X.M.BUDGET, X.M.CHILD_DEADLINE, X.M.KILL_AT) != LIMITS:
        raise Refused('REFUSED: inherited limits differ from the protocol')
    rd = claim_run_dir()
    (rd / 'launch.json').write_text(json.dumps(dict(entry_sha256=me, delta_report_sha256=report_sha, inherited_report_sha256=MINI010_REPORT_SHA256,
                                                    config_sha256=sha_file(CONFIG_PATH), protocol=PROTOCOL_COMMIT, started_unix=time.time()), indent=2) + '\n')
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', PYTHONHASHSEED='0',
               MINI010_EXPERIMENT='1', MINI011_EXPERIMENT='1')
    cap = min(X.CAP, psutil.virtual_memory().available - 500_000_000)
    self_path = str(Path(__file__).resolve())
    child_argv = lambda P, k, anchor: [sys.executable, self_path, 'child1', str(k)] if P == X.PHASE1 else [sys.executable, self_path, 'child2', str(k), '--anchor', anchor]
    s = X.M.supervise(X.ORDER, child_argv, [sys.executable, self_path, 'aggregate', '--report-sha256', report_sha], str(rd),
                      limits=LIMITS, mem_cap=cap, env=env, anchor_of=X._anchor_of)
    print(s)


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'plan':
        plan()
    elif a[0] == 'run':
        run(a[a.index('--authorize') + 1] if '--authorize' in a else '', a[a.index('--report-sha256') + 1] if '--report-sha256' in a else None)
    else:
        dispatch(a)
