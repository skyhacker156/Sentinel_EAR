"""TRX-001-MINI-010-I synthetic fixtures F1-F7 (planted worlds) and the truth-table oracle.

No experimental seed is read here. Parameters come from FIXTURE_PARAMS.json, which was committed (38e7df0) before any fixture outcome was evaluated.
A planted world is an array-level world with a KNOWN frozen response, known true response scale s_true, known baseline drift and known
marginal shift. The frozen components are fed to mini010.scoring_from_components (the very function the production path uses), then
mini010.analyze_seed and mini010.evaluate (production classifier). F5 and F6 are injections at the control / source-summary level.
"""
import json, itertools
from pathlib import Path
import numpy as np

import mini010 as X

M = X.M
PARAMS = json.loads((Path(__file__).resolve().parent / 'FIXTURE_PARAMS.json').read_text())
ADDENDUM = json.loads((Path(__file__).resolve().parent / 'FIXTURE_PARAMS_ADDENDUM.json').read_text())      # F3b: added after the first evaluation, before its own
C1 = json.loads((Path(__file__).resolve().parent / 'FIXTURE_PARAMS_C1.json').read_text())                 # F8: prospective attenuation validation (I-C1), published before its evaluation
SPECS = {**PARAMS['fixtures'], **ADDENDUM['fixtures'], **C1['fixtures']}
LEDGER = Path(__file__).resolve().parent / 'F8_ATTEMPT.json'
LABEL = 'TRX-001-MINI-010-FIXTURE|planted|{fx}|{k}'
BOOT = 'TRX-001-MINI-010-FIXTURE|boot|{k}'
RHO_U = {120: -0.25, 480: +0.35}                       # planted raw Spearman sign of (RH, u): negative at the source, positive at P480 (as MINI-009)


def _rng(fx, k, stream, template=None):
    return np.random.Generator(np.random.PCG64(M.derived((template or LABEL).format(fx=fx, k=k) + '|' + stream)))


def planted_block(rh_train, amp, s_scale=1.0):
    """Frozen RH block with the four real MINI-009 terms (frozen scaling/knots learned from `rh_train`) and unit coefficients x amp x s_scale."""
    v = np.asarray(rh_train, dtype=float)
    df = M.DFS['RH']
    kn = np.unique(np.quantile(v, .05 + .90 * np.arange(df + 1) / df, method='linear'))
    assert len(kn) >= 3
    hx = lambda a: float(a).hex()
    terms = [dict(key='RH', kind='lin', scale=True, included=True, feature='RH', mean=hx(v.mean()), sd=hx(v.std(ddof=0)))]
    a, b2 = kn[-2:]
    for j, kv in enumerate(kn[:-2]):
        t = dict(kind='spline', feature='RH', kv=hx(kv), a=hx(a), b2=hx(b2), k0=hx(kn[0]))
        col = M._spline_value(t, v)
        terms.append(dict(key=f'RH:{j}', kind='spline', scale=True, included=True, mean=hx(col.mean()), sd=hx(col.std(ddof=0)),
                          **{n: t[n] for n in ('feature', 'kv', 'a', 'b2', 'k0')}))
    unit = PARAMS['frozen_block']['coefficients_unit_amp']
    beta = np.array([unit[t['key']] for t in terms]) * amp * s_scale
    return dict(terms=terms, beta=beta, pivot=float(np.median(v)), none_beta=0.0)


class Planted:
    """One fixture seed: source world (P120, true scale 1, amp) and destination world (P480, true scale s_true relative to the frozen block)."""

    def __init__(self, fx, k, s_true, amp, rh_scale=1.0, drift=None, template=None):
        P = PARAMS
        st = P['structure']
        n_days, per_day = st['n_days'], st['per_day']
        self.fx, self.k, self.s, self.amp = fx, k, s_true, amp
        self.template = template
        self.drift = P['baseline_drift_min'] if drift is None else drift
        day = np.repeat(np.arange(n_days), per_day)
        j = np.tile(np.arange(per_day), n_days)
        self.day, self.cells = day, np.array([f'C{c % 4:02}|{5 + (c * 17) // 32:02}' for c in j])
        self.te = ((day // 7) % 4) == 0
        self.tr = ~self.te
        self.base = 30.0 + 0.8 * (5 + (j * 17) // 32 - 12) + 2.0 * (j % 4)                 # frozen non-RH prediction of the source (deterministic)
        self.W = {}
        for Pn, sc_rh in ((120, 1.0), (480, rh_scale)):
            r = _rng(fx, k, f'rh{Pn}', template)
            RH = r.normal(0, P['rh']['sd'] * sc_rh, len(day))
            avail = r.random(len(day)) < P['rh']['available_probability']
            RH = np.where(avail, RH, 0.0)
            z = (RH - RH[avail].mean()) / RH[avail].std()
            rho = RHO_U[Pn]
            u = rho * z + np.sqrt(1 - rho ** 2) * r.normal(0, 1, len(day))
            eps = _rng(fx, k, f'noise{Pn}', template).laplace(0, P['noise']['scale_min'], len(day))
            self.W[Pn] = dict(RH=RH, avail=avail, u=np.where(avail, u, 0.0), eps=eps)
        a = self.W[120]
        self.block120 = planted_block(a['RH'][a['avail'] & self.tr], amp, 1.0)
        self.blockF = {120: self.block120, 480: dict(self.block120, beta=self.block120['beta'] * s_true)}
        self.c0, self.grid, self.stats = {}, {}, {}
        for F, Wn in ((120, 120), (480, 480)):
            w = self.W[Wn]
            m = w['avail'] & self.tr
            g = X.ghat(self.blockF[F], w['RH'])
            self.c0[F] = float(g[m].mean())
            self.grid[F] = X.Retro.qgrid(w['RH'][m])
            self.stats[F] = (float(w['RH'][m].std(ddof=0)), float(w['RH'][m].mean()))
        # truth (planted)
        for Pn in (120, 480):
            w = self.W[Pn]
            F = Pn
            g = np.where(w['avail'], X.ghat(self.blockF[F], w['RH']), 0.0)
            w['y'] = self.base - (self.drift if Pn == 480 else 0.0) + np.where(w['avail'], g, self.c0[F]) + w['eps']

    def comp(self, F, Wn, rows):
        """Frozen artefact F scored on world Wn rows (no fitting)."""
        w = self.W[Wn]
        blk = self.blockF[F]
        p0b = self.base - (self.drift if F == 480 else 0.0)
        avail = w['avail'][rows]
        g = np.where(avail, X.ghat(blk, w['RH'][rows]), 0.0)
        p_rh = np.where(avail, p0b[rows] + g, p0b[rows] + self.c0[F])
        p_sba = p0b[rows] + self.c0[F]
        p0 = np.where(avail, p0b[rows], p_rh)
        ident = float(np.max(np.abs((p_rh - p0 - g)[avail])))
        return dict(y=w['y'][rows], p_rh=p_rh, p_sba=p_sba, p0=p0, gh=g, avail=avail, RHv=w['RH'][rows], day=self.day[rows], u=w['u'][rows],
                    cells=self.cells[rows], block=blk, block_identity_max_abs=ident)

    def scorings(self):
        te, tr = self.te, self.tr
        out = {}
        for name, F, Wn, lab in (('S1', 120, 480, 'fwd'), ('S2', 120, 120, 'fwdsrc'), ('S3', 480, 120, 'rev'), ('S4', 480, 480, 'revsrc')):
            c = self.comp(F, Wn, te)
            matched = self.comp(Wn, Wn, te)
            betaD = None
            if name in ('S1', 'S3'):
                t = self.comp(F, Wn, tr)
                betaD, _ = X.fit_D(t['block'], t['y'], t['p0'], t['RHv'], t['avail'])
            out[name] = X.scoring_from_components(c, dict(p_sba=matched['p_sba'], p_rh=matched['p_rh']), self.grid[F],
                                                  X.PERM_LABEL.format(k=self.k, d=lab) + f'|{self.fx}', betaD, None, self.stats[F])
        return out


def fixture_spec(name):
    return SPECS[name]


def build_fixture(name, k, boot_reps=2000, drift=None):
    """Analysed planted seed for fixture `name` in F1-F4, F7. Returns (seed_result, scorings)."""
    spec = fixture_spec(name)
    pl = Planted(name, k, spec['s_true'], spec['amp'], spec['rh_scale'], drift, spec.get('planted_label'))
    sc = pl.scorings()
    blabel = (spec.get('boot_label') or BOOT).format(k=k)
    boot = M.BootDraws(sc['S1']['day'], blabel, reps=boot_reps)
    stride = spec.get('primary_stride')
    if stride:
        n = len(sc['S1']['day'])
        mask = np.zeros(n, dtype=bool); mask[spec.get('primary_offset', 0)::stride] = True
        bp = M.BootDraws(sc['S1']['day'][mask], blabel + '|primary', reps=boot_reps)
        res = X.analyze_seed(k, sc, boot, boot_primary=bp, primary_mask=mask)
    else:
        res = X.analyze_seed(k, sc, boot)
    return res, sc


ALL_PASS = {c: True for c in X.CONTROLS}


def run_fixture(name, boot_reps=2000, controls=None, seeds=X.SEEDS, drift=None):
    res = {k: build_fixture(name, k, boot_reps, drift)[0] for k in seeds}
    return res, X.evaluate(res, dict(controls or ALL_PASS), c1_ok=True)


# ----------------------------------------------------------------------------------------------------------------------
# truth-table oracle
# ----------------------------------------------------------------------------------------------------------------------
IMPOSSIBLE = (
    ('P4b', 'P4c'), ('P5', 'P5p'), ('P1', 'PS'), ('P4a', 'P4c'),      # exact negations / contradictions / "D worse than A yet Rem<0" under PT SUPPORTED
)
OUTCOMES = ('SUPPORTED', 'NOT SUPPORTED', 'MIXED/UNRESOLVED')


def truth_table_cases():
    """Every assignment of the ten key predictions (P0 and PT fixed SUPPORTED, so P4* are defined), with logically impossible combos removed."""
    for combo in itertools.product(OUTCOMES, repeat=len(X.KEY_PREDS)):
        o = dict(zip(X.KEY_PREDS, combo)); o['P0'] = 'SUPPORTED'; o['PT'] = 'SUPPORTED'
        if any(o[a] == o[b] == 'SUPPORTED' for a, b in IMPOSSIBLE):
            continue
        yield o


# ----------------------------------------------------------------------------------------------------------------------
# evidence entries (compact, digest-bound, re-derivable) and the truth-table digest
# ----------------------------------------------------------------------------------------------------------------------
import hashlib
FWD_NAMES = ('Harm', 'Total', 'Gain_B', 'Gain_C', 'Gain_D', 'Gain_Q', 'Rem', 'P4a', 'P4b', 'P4c', 'P5', 'P5p', 'PM')


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), default=float)


def entry_digest(entry):
    return hashlib.sha256(canon({k: v for k, v in entry.items() if k != 'digest'}).encode()).hexdigest()


def compact_seed(r):
    """The parts of an analysed seed that the prediction, source and classification logic read (enough to re-derive the label)."""
    cut = lambda c: dict(delta=c['delta'], ci_low=c['ci_low'], ci_high=c['ci_high'])
    return dict(forward={n: cut(r['forward'][n]) for n in FWD_NAMES}, sstar=dict(r['forward']['sstar']),
                info_gate=(r['forward']['info_gate'] or {}).get('cls'),
                source_fwd=dict(B=cut(r['source_fwd']['B']), rho=r['source_fwd']['rho']),
                source_rev=dict(B=cut(r['source_rev']['B']), rho=r['source_rev']['rho']),
                source_world=dict(Gain_C=cut(r['source_world']['Gain_C']), sstar=dict(r['source_world']['sstar'])))


def rebuild_results(seeds):
    """Inverse of compact_seed for X.evaluate (keys back to int)."""
    out = {}
    for k, c in seeds.items():
        out[int(k)] = dict(forward=dict(c['forward'], sstar=c['sstar']), source_fwd=c['source_fwd'], source_rev=c['source_rev'], source_world=c['source_world'])
    return out


def fixture_entry(name, res, ev):
    e = dict(name=name, spec=SPECS.get(name), seeds={str(k): compact_seed(res[k]) for k in sorted(res)}, predictions=ev['predictions'],
             source=ev['source'], classification=ev['classification'])
    e['digest'] = entry_digest(e)
    return e


def rederive(entry):
    """Re-derive predictions, source labels and classification from the recorded per-seed intervals (all planted controls passing)."""
    return X.evaluate(rebuild_results(entry['seeds']), dict(ALL_PASS), c1_ok=True)


def truth_table_digest():
    h, n, counts = hashlib.sha256(), 0, {}
    src = dict(forward='CONFIRMED', reverse='CONFIRMED')
    for o in truth_table_cases():
        r = X.classify(o, dict(ALL_PASS), src)
        h.update((r['label'] + '|' + str(r.get('subtype', '')) + '\n').encode())
        counts[r['label']] = counts.get(r['label'], 0) + 1
        n += 1
    return dict(cases=n, digest=h.hexdigest(), label_counts=counts, impossible_filter=[list(x) for x in IMPOSSIBLE])


# ----------------------------------------------------------------------------------------------------------------------
# F8: prospective attenuation validation, ONE attempt (FIXTURE_PARAMS_C1.json, published before this was ever run)
# ----------------------------------------------------------------------------------------------------------------------
def f8_acceptance(entry):
    """A1-A5 of FIXTURE_PARAMS_C1.json, computed from the recorded entry alone."""
    cl, p, seeds = entry['classification'], entry['predictions'], entry['seeds']
    a = dict(
        A1=bool(cl.get('label') == 'MAGNITUDE (SHRINKAGE)' and cl.get('classes') == ['MAGNITUDE (SHRINKAGE)'] and cl.get('retrospective_only') is False),
        A2=bool(all(p[x] == 'SUPPORTED' for x in ('P0', 'P3', 'PM', 'PS', 'P5')) and p['P1'] == 'NOT SUPPORTED'),
        A3=bool(entry['source'] == dict(forward='CONFIRMED', reverse='CONFIRMED')),
        A4=bool(len(seeds) == 3 and all(0 < s['sstar']['ci_low'] and s['sstar']['ci_high'] < 1 for s in seeds.values())),
        A5=bool(cl.get('label') not in ('CONTROL-FAILED', 'EVIDENCE-HOLD')))
    a['passed'] = all(a.values())
    return a


def attempt_f8(path=LEDGER):
    """Evaluate F8 exactly once and record the outcome. Refuses if a ledger exists (no second attempt). Binds the code and parameter digests."""
    path = Path(path)
    if path.exists():
        raise SystemExit('REFUSED: the single F8 attempt is already recorded; no second attempt')
    here = Path(__file__).resolve().parent
    res, ev = run_fixture('F8')
    entry = fixture_entry('F8', res, ev)
    acc = f8_acceptance(entry)
    sha = lambda p: hashlib.sha256((here / p).read_bytes()).hexdigest()
    led = dict(attempt_number=1, fixture='F8', entry=entry, acceptance=acc, accepted=acc['passed'],
               driver_sha256=sha('mini010.py'), fixtures_sha256=sha('fixtures010.py'), params_c1_sha256=sha('FIXTURE_PARAMS_C1.json'),
               environment=M.versions(), note='single attempt; result recorded whatever it is; no adjustment, no second attempt')
    led['ledger_digest'] = hashlib.sha256(canon({k: v for k, v in led.items() if k != 'ledger_digest'}).encode()).hexdigest()
    path.write_text(json.dumps(led, indent=2, sort_keys=True, default=float) + '\n')
    return led


if __name__ == '__main__':
    import sys
    if sys.argv[1:] == ['--attempt-f8']:
        led = attempt_f8()
        print(json.dumps(dict(accepted=led['accepted'], acceptance=led['acceptance'], label=led['entry']['classification']['label']), indent=1))
    else:
        raise SystemExit('usage: python fixtures010.py --attempt-f8   (single attempt; refuses if F8_ATTEMPT.json exists)')
