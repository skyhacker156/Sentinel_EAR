"""Read-only tabulation of TRX-001-MINI-007 outputs (no fitting). Usage: python tabulate.py RUN_DIR"""
import json, sys
from pathlib import Path
import numpy as np
run = Path(sys.argv[1])
TAUS = [15, 30, 60, 120, 240]; ARMS = ['d00', 'd30', 'd60', 'nat']
S = {f'{w}{k}': json.loads((run / f'seed_{w}{k}.json').read_text()) for w in 'ABC' for k in (1, 2, 3) if (run / f'seed_{w}{k}.json').is_file()}
print('completed', sorted(S), '| status', json.loads((run / 'summary.json').read_text())['status'])
print('reuse check all True:', {s: all(v.values()) for s, v in ((s, j['reuse_check_vs_mini006']) for s, j in S.items())})
def C(j, n): return next(c for c in j['comparisons'] if c['comparison'] == n)
def fmt(vals, f='{:+.3f}'):
    v = [x for x in vals if x is not None]
    return 'NA' if not v else (f.format(min(v)) if len(set(v)) == 1 else f.format(min(v)) + '..' + f.format(max(v)))
def grid(title, getter, f='{:+.3f}', world=None):
    ks = [s for s in S if s[0] == world]
    print(f'\n[{world}] {title}  (rows tau, cols ' + ' | '.join(ARMS) + f'; range over {len(ks)} seeds)')
    for tau in TAUS:
        print(f'  tau{tau:>3}: ' + ' | '.join(f'{fmt([getter(S[s], tau, a) for s in ks], f):>15}' for a in ARMS))
for w in 'ABC':
    if not any(s[0] == w for s in S): continue
    grid('delta vs SBA_H (world level)', lambda j, t, a: C(j, f'RH{t}@{a}_vs_H')['delta'], world=w)
    ks = [s for s in S if s[0] == w]
    print(f'\n[{w}] sign map vs SBA_H: + sig pos / - sig neg / 0 n.s. (seeds concatenated)')
    for tau in TAUS:
        row = []
        for a in ARMS:
            sgn = ''.join('+' if C(S[s], f'RH{tau}@{a}_vs_H')['statistically_positive'] else ('-' if C(S[s], f'RH{tau}@{a}_vs_H')['statistically_negative'] else '0') for s in ks)
            row.append(f'{sgn:>15}')
        print(f'  tau{tau:>3}: ' + ' | '.join(row))
    grid('delta vs tau120 at same latency (positive = better than tau120)',
         lambda j, t, a: (C(j, f'RH{t}@{a}_vs_RH120@{a}')['delta'] if t != 120 else 0.0), world=w)
    print(f'  interaction contrasts IC_d (world-level):')
    for a in ARMS[:-1]:
        n = f'INTERACTION[(15-240)@{a} - (15-240)@nat]'
        print(f'    {a}: ' + '  '.join(f"{s}:{C(S[s], n)['delta']:+.3f}[{C(S[s], n)['ci_low']:+.3f},{C(S[s], n)['ci_high']:+.3f}]" for s in ks))
    print('  latency effect d00 vs nat at fixed tau:')
    for tau in TAUS:
        n = f'LATENCY_EFFECT[{tau}: d00 vs nat]'
        print(f'    tau{tau}: ' + '  '.join(f"{s}:{C(S[s], n)['delta']:+.3f}" for s in ks))
    if w == 'C':
        D = lambda j: j['diagnostics']
        grid('pre-change benefit (delta vs H, pre bin)', lambda j, t, a: D(j)['pre_change_benefit'][f'RH{t}@{a}'], world=w)
        grid('pre-change alignment rho(RH,u)', lambda j, t, a: D(j)['pre_change_alignment_rho'][f'RH{t}@{a}'], '{:+.2f}', world=w)
        grid('inversion magnitude (min post-change rho)', lambda j, t, a: D(j)['inversion_magnitude_min_post_rho'][f'RH{t}@{a}'], '{:+.2f}', world=w)
        print('\n[C] inversion end bin per seed')
        for tau in TAUS:
            print(f'  tau{tau:>3}: ' + ' | '.join(f"{a}:{','.join(D(S[s])['inversion_end_bin'][f'RH{tau}@{a}'] for s in ks)}" for a in ARMS))
        print('\n[C] recovery bin (first post bin delta>=0) per seed')
        for tau in TAUS:
            print(f'  tau{tau:>3}: ' + ' | '.join(f"{a}:{','.join(D(S[s])['recovery_first_post_bin_delta_ge_0'][f'RH{tau}@{a}'] for s in ks)}" for a in ARMS))
        grid('cumulative excess first 240 min per event (mean)', lambda j, t, a: D(j)['events']['cumulative_excess_first_240'][f'RH{t}@{a}']['mean'], '{:+.1f}', world=w)
        print('\n[C] cum240 sign per seed (+ harmful / - beneficial)')
        for tau in TAUS:
            print(f'  tau{tau:>3}: ' + ' | '.join(f"{''.join('+' if D(S[s])['events']['cumulative_excess_first_240'][f'RH{tau}@{a}']['mean'] > 0 else '-' for s in ks):>6}" for a in ARMS))
        print('\n[C] event-level interaction contrasts (mean over events)')
        for a in ARMS[:-1]:
            n = f'INTERACTION_cum240[(15-240)@{a} - (15-240)@nat]'
            print(f'    {a}: ' + '  '.join(f"{s}:{D(S[s])['events']['interaction_contrasts'][n]['mean']:+.1f}" for s in ks))
        print('\n[C] since-bin delta vs H for selected memories (range over seeds)')
        for b in ('0-30', '30-60', '60-120', '120-240', '240+'):
            for tau in (15, 60, 240):
                print(f'  {b:8} tau{tau:>3}: ' + ' | '.join(f"{a}:{fmt([D(S[s])['since_change'][b]['delta_vs_H'][f'RH{tau}@{a}'] for s in ks], '{:+.2f}')}" for a in ARMS))
        print('\n[C] association across 20 cells (descriptive):')
        for s in ks:
            print('   ', s, {k: round(v, 2) for k, v in D(S[s])['association_pre_alignment_across_cells'].items() if k != 'note'})
print('\ncost:')
for s, j in sorted(S.items()):
    print(' ', s, {k: round(v, 1) for k, v in j.items() if k in ('build_s', 'feature_s', 'fit_s_total', 'score_s', 'child_s')}, 'peakMB', round(j['peak_rss_bytes'] / 1e6))
