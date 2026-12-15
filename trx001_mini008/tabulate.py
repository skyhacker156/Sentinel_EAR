"""Tabulate MINI-008 run outputs (read-only; no new statistics beyond those declared)."""
import json, sys
from pathlib import Path
R = Path(sys.argv[1] if len(sys.argv) > 1 else 'run')
P = [30, 60, 120, 240, 480]; TAUS = [15, 60, 240]; ARMS = ['d00', 'd60', 'nat']
S = {}
for p in P:
    for k in (1, 2, 3):
        f = R / f'seed_P{p}{k}.json'
        if f.is_file(): S[(p, k)] = json.loads(f.read_text())
agg = json.loads((R / 'aggregate.json').read_text()) if (R / 'aggregate.json').is_file() else None
summ = json.loads((R / 'summary.json').read_text()) if (R / 'summary.json').is_file() else {}
o = []
w = o.append
w(f"status: {summ.get('status')} | aggregate: {summ.get('aggregate')} | wall {summ.get('aggregate_s', 0):.1f}s | completed {len(S)}/15")
def comp(p, k, name):
    return next(c for c in S[(p, k)]['comparisons'] if c['comparison'] == name)
def rng(vals, fmt='{:+.3f}'):
    vals = [v for v in vals if v is not None]
    if not vals: return 'n/a'
    return fmt.format(min(vals)) if len(vals) == 1 or min(vals) == max(vals) else (fmt.format(min(vals)) + '..' + fmt.format(max(vals)))
def ks(p): return [k for k in (1, 2, 3) if (p, k) in S]
def grid(title, getter, fmt='{:+.3f}', width=16):
    w(f'\n{title}  (rows tau x latency, cols P30..P480; range over seeds)')
    w('  ' + ' ' * 11 + ' | '.join(f'P{p:<{width - 1}}' for p in P))
    for tau in TAUS:
        for d in ARMS:
            key = f'RH{tau}@{d}'
            w(f'  {key:<11}' + ' | '.join(f'{rng([getter(p, k, key) for k in ks(p)], fmt):<{width}}' for p in P))
grid('[1] whole-period delta vs SBA_H', lambda p, k, key: comp(p, k, f'{key}_vs_H')['delta'])
def sgn(p, k, key):
    c = comp(p, k, f'{key}_vs_H'); return '+' if c['statistically_positive'] else ('-' if c['statistically_negative'] else '0')
w('\n[7] sign map vs SBA_H (+ sig pos / - sig neg / 0 n.s.; seeds k1k2k3) and consistency')
w('  ' + ' ' * 11 + ' | '.join(f'P{p:<7}' for p in P))
for tau in TAUS:
    for d in ARMS:
        key = f'RH{tau}@{d}'
        cells = []
        for p in P:
            s = ''.join(sgn(p, k, key) for k in ks(p)); cells.append(f'{s:<4}{"C" if len(set(s)) == 1 else "x":<4}')
        w(f'  {key:<11}' + ' | '.join(cells))
labs = sorted({comp(p, k, f'RH{t}@{d}_vs_H')['label'] for (p, k) in S for t in TAUS for d in ARMS})
w(f'  labels used: {labs}')
D = lambda p, k, key: S[(p, k)]['diagnostics']['cells'][key]
grid('[2] fraction of time directionally inverted', lambda p, k, key: D(p, k, key)['frac_inverted'], '{:.3f}')
grid('[2b] Spearman(RH, u) on test pairs', lambda p, k, key: D(p, k, key)['rho_RH_u'], '{:+.3f}')
grid('[3] cumulative net excess error per test day (min; negative = benefit)', lambda p, k, key: D(p, k, key)['cum_excess_per_test_day'], '{:+.1f}')
grid('[3b] mean segment excess per event (min)', lambda p, k, key: D(p, k, key)['events']['segment_excess_mean'], '{:+.2f}')
grid('[3c] fraction of segments harmful', lambda p, k, key: D(p, k, key)['events']['frac_segments_harmful'], '{:.2f}')
grid('[4] fraction recovered before segment end', lambda p, k, key: D(p, k, key)['events']['frac_recovered'], '{:.2f}')
grid('[4b] fraction censored by next change', lambda p, k, key: D(p, k, key)['events']['frac_censored_next_change'], '{:.2f}')
grid('[4c] fraction aligned at entry', lambda p, k, key: D(p, k, key)['events']['frac_aligned_at_entry'], '{:.2f}')
grid('[4d] KM median recovery time (min since change; n/a = not reached)', lambda p, k, key: D(p, k, key)['events']['km_median_recovery'], '{:.0f}')
grid('[4e] KM still unrecovered at 60 min', lambda p, k, key: D(p, k, key)['events']['km_unrecovered_at_60'], '{:.2f}')
A = lambda p, k, key: D(p, k, key)['accidental_realignment']
grid('[5] P(entry aligned | previous unrecovered)', lambda p, k, key: A(p, k, key)['frac_entry_aligned_given_prev_unrecovered'], '{:.2f}')
grid('[5b] P(entry aligned | previous recovered)', lambda p, k, key: A(p, k, key)['frac_entry_aligned_given_prev_recovered'], '{:.2f}')
grid('[5c] excess/pair: prev unrecovered & entry aligned', lambda p, k, key: A(p, k, key)['excess_per_pair_prev_unrecovered_entry_aligned'], '{:+.3f}')
grid('[5d] excess/pair: prev unrecovered & entry inverted', lambda p, k, key: A(p, k, key)['excess_per_pair_prev_unrecovered_entry_inverted'], '{:+.3f}')
grid('[5e] excess/pair: prev recovered', lambda p, k, key: A(p, k, key)['excess_per_pair_prev_recovered'], '{:+.3f}')
w('\n[5f] events: n per seed (prev unrecovered / prev recovered for RH15@d00 and RH240@nat)')
for p in P:
    w(f'  P{p}: ' + '  '.join(f"k{k}: n={S[(p,k)]['diagnostics']['n_events']} "
      f"[{A(p,k,'RH15@d00')['n_prev_unrecovered']}/{A(p,k,'RH15@d00')['n_prev_recovered']}; {A(p,k,'RH240@nat')['n_prev_unrecovered']}/{A(p,k,'RH240@nat')['n_prev_recovered']}]" for k in ks(p)))
w('\n[6] within-world contrasts (delta [CI])')
for name in ['INTERACTION[(15-240)@d00 - (15-240)@nat]', 'INTERACTION[(15-240)@d60 - (15-240)@nat]',
             'LATENCY_EFFECT[15: d00 vs nat]', 'LATENCY_EFFECT[60: d00 vs nat]', 'LATENCY_EFFECT[240: d00 vs nat]'] + \
            [f'RH{t}@{d}_vs_RH60@{d}' for t in (15, 240) for d in ARMS]:
    w(f'  {name}')
    for p in P:
        w(f'    P{p:<4}' + '  '.join(f"k{k}:{c['delta']:+.3f}[{c['ci_low']:+.3f},{c['ci_high']:+.3f}]" for k in ks(p) for c in [comp(p, k, name)]))
if agg:
    w('\n[6b] cross-persistence paired contrasts (delta [CI] label)')
    for c in agg['cross_persistence']:
        w(f"  k{c['k']} {c['comparison']:<38} {c['delta']:+.3f} [{c['ci_low']:+.3f},{c['ci_high']:+.3f}] {c['label']}")
    w('\n[6c] descriptive Spearman(P, delta) per cell and seed')
    for key in [f'RH{t}@{d}' for t in TAUS for d in ARMS]:
        w(f'  {key:<11}' + '  '.join(f"k{k}:{agg['monotonicity_descriptive'].get(f'{key}|k{k}', {}).get('spearman_P_vs_delta', float('nan')):+.2f}" for k in (1, 2, 3)))
    w('\n[controls reused from MINI-007] delta vs SBA_H (range over 3 seeds; label set)')
    for W in 'ABC':
        for t in TAUS:
            row = []
            for d in ARMS:
                key = f'RH{t}@{d}'
                v = [agg['controls_from_mini007'][f'{W}{k}']['cells'][key] for k in (1, 2, 3)]
                row.append(f"{rng([x['delta'] for x in v])} {''.join('+' if x['ci_low'] > 0 else ('-' if x['ci_high'] < 0 else '0') for x in v)}")
            w(f'  {W} {key.split("@")[0]:<6}' + ' | '.join(row))
    w('\n[benchmark] idealized exponential memory: corr / sign-mismatch / closed-form corr (descriptive)')
    iv = agg['idealized_benchmark']['values']
    for t in TAUS:
        for dn in ('d00', 'd60', 'nat~90'):
            w(f'  RH{t}@{dn:<7}' + ' | '.join(f"P{p}:{iv[f'P{p}|RH{t}|{dn}']['corr']:+.2f}/{iv[f'P{p}|RH{t}|{dn}']['frac_sign_mismatch']:.2f}/{iv[f'P{p}|RH{t}|{dn}']['corr_exponential_dwell_closed_form']:+.2f}" for p in P))
w('\n[cost] child wall s / fit_s_total / peak RSS MB / max rel_obj_gap')
for (p, k), s in sorted(S.items()):
    w(f"  P{p}k{k}: {s['child_s']:.1f} / {s['fit_s_total']:.1f} / {s['peak_rss_bytes'] / 2**20:.0f} / "
      f"{max(m['rel_obj_gap'] for m in list(s['models'].values()) + list(s['stage1'].values())):.1e} changes/day {s['diagnostics']['changes_per_day_mean']:.1f}")
print('\n'.join(o))
