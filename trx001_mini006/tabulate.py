"""Read-only tabulation of TRX-001-MINI-006 outputs (no fitting). Usage: python tabulate.py RUN_DIR > tables.txt"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
run = Path(sys.argv[1])
ARMS = ['d00', 'd15', 'd30', 'd60', 'd90', 'nat']
S = {f'{w}{k}': json.loads((run / f'seed_{w}{k}.json').read_text()) for w in 'ABC' for k in (1, 2, 3) if (run / f'seed_{w}{k}.json').is_file()}
print('completed', sorted(S)); print('natural-arm reproduction:', {s: all(v.values()) for s, v in ((s, j['natural_arm_reproduces_mini005']) for s, j in S.items())})
def comp(j, name):
    return next(c for c in j['comparisons'] if c['comparison'] == name)
def rng(vals, f='{:+.3f}'):
    v = [x for x in vals if x is not None]
    return 'NA' if not v else (f.format(min(v)) + '..' + f.format(max(v)))
def sp(vals):
    v = [(i, x) for i, x in enumerate(vals) if x is not None]
    return None if len(v) < 3 or len(set(x for _, x in v)) < 2 else round(float(spearmanr([i for i, _ in v], [x for _, x in v]).statistic), 2)
for w in 'ABC':
    ks = [s for s in S if s[0] == w]
    print(f'\n===== World {w} (seeds {ks}) : delta vs SBA_H [min..max over seeds] =====')
    for lab in ['RH@{}_vs_H', 'EST@{}_vs_H', 'MON_EST_M@{}_vs_H', 'MON_EST_O@{}_vs_H', 'MON_RH_M@{}_vs_H', 'MON_RH_O@{}_vs_H',
                'EST@{}_vs_RH30', 'MON_EST_M@{}_vs_RH30', 'MON_EST_O@{}_vs_RH30', 'MON_RH_O@{}_vs_RH30']:
        cells = []
        for a in ARMS:
            name = lab.format(a)
            if '_O@nat' in name: name = name.replace('_O@nat', '_M@nat')
            vals = [comp(S[s], name)['delta'] for s in ks]
            sig = sum(1 for s in ks if comp(S[s], name)['statistically_positive']) - sum(1 for s in ks if comp(S[s], name)['statistically_negative'])
            cells.append(f'{a}:{rng(vals)}({sig:+d})')
        print(f'  {lab.format("*"):22}', '  '.join(cells))
    print('  RH30_vs_H', rng([comp(S[s], 'RH30_vs_H')['delta'] for s in ks]))
    print('  fallback rate:', {key: rng([S[s]['diagnostics']['fallback_rate'][f'{key}@{a}'] for s in ks for a in [a]], '{:.2f}')
                               for key in ('MON_EST_M', 'MON_EST_O', 'MON_RH_O') for a in ['x']} if False else '')
    for key in ('MON_EST_M', 'MON_EST_O', 'MON_RH_M', 'MON_RH_O'):
        row = []; rhos = []
        for s in ks:
            vals = [S[s]['diagnostics']['fallback_rate'][f'{key}@{a}'] for a in ARMS]
            rhos.append(sp(vals))
        for a in ARMS:
            row.append(f"{a}:{rng([S[s]['diagnostics']['fallback_rate'][f'{key}@{a}'] for s in ks], '{:.2f}')}")
        print(f'  fallback {key:10}', '  '.join(row), ' spearman(arm order, rate) per seed:', rhos)
    if w == 'C':
        print('\n  -- C events: cumulative excess error per event, first 240 min (mean over events) --')
        for mm in ['SBA_H_RH30'] + [f'SBA_H_EST@{a}' for a in ARMS] + [f'SBA_H_RH@{a}' for a in ARMS]:
            print(f'   {mm:16}', rng([S[s]['diagnostics']['events']['cumulative_excess_error_first_240min_per_event'][mm]['mean'] for s in ks], '{:+.1f}'))
        for key in ('MON_EST_M', 'MON_EST_O', 'MON_RH_M', 'MON_RH_O'):
            cells = [f"{a}:{rng([S[s]['diagnostics']['events']['cumulative_excess_error_first_240min_per_event'][f'{key}@{a}']['mean'] for s in ks], '{:+.1f}')}" for a in ARMS]
            rh = [sp([S[s]['diagnostics']['events']['cumulative_excess_error_first_240min_per_event'][f'{key}@{a}']['mean'] for a in ARMS]) for s in ks]
            print(f'   {key:16}', '  '.join(cells), ' spearman:', rh)
        rh = [sp([S[s]['diagnostics']['events']['cumulative_excess_error_first_240min_per_event'][f'SBA_H_EST@{a}']['mean'] for a in ARMS]) for s in ks]
        print('   spearman(arm order, EST_d cumulative excess) per seed:', rh)
        print('\n  -- C detection latency (median detected min | censored median | undetected | share<240) --')
        for key in ('MON_EST_M', 'MON_EST_O', 'MON_RH_M', 'MON_RH_O'):
            cells = []
            for a in ARMS:
                L = [S[s]['diagnostics']['events']['detection_latency_min'][f'{key}@{a}'] for s in ks]
                cells.append(f"{a}:{rng([l['median_detected'] for l in L], '{:.0f}')}|{rng([l['median_censored'] for l in L], '{:.0f}')}|{rng([l['undetected'] for l in L], '{:.0f}')}|{rng([l['share_within_240'] for l in L], '{:.2f}')}")
            rh = [sp([S[s]['diagnostics']['events']['detection_latency_min'][f'{key}@{a}']['median_detected'] for a in ARMS]) for s in ks]
            print(f'   {key:10}', '  '.join(cells), ' spearman(med detected):', rh)
        print('\n  -- C switch-back median (min) | never --')
        for key in ('MON_EST_M', 'MON_EST_O', 'MON_RH_O'):
            print(f'   {key:10}', '  '.join(f"{a}:{rng([S[s]['diagnostics']['events']['switch_back_min'][f'{key}@{a}']['median'] for s in ks], '{:.0f}')}|{rng([S[s]['diagnostics']['events']['switch_back_min'][f'{key}@{a}']['never'] for s in ks], '{:.0f}')}" for a in ARMS))
        print('\n  -- C inversion end bin (first post bin rho(feature,u_cur)>0) per seed --')
        for f in ('theta', 'RH'):
            print(f'   {f:6}', '  '.join(f"{a}:{[S[s]['diagnostics']['inversion_end_bin'][f'{f}@{a}'] for s in ks]}" for a in ARMS))
        print('\n  -- C rho(theta_d, u_cur) by since bin [min..max] --')
        for b in ('pre', '0-30', '30-60', '60-120', '120-240', '240+'):
            print(f'   {b:8}', '  '.join(f"{a}:{rng([S[s]['diagnostics']['since_change'][b]['rho_theta_ucur'][a] for s in ks], '{:+.2f}')}" for a in ARMS))
        print('  -- C rho(RH_d, u_cur) by since bin --')
        for b in ('pre', '0-30', '30-60', '60-120', '120-240', '240+'):
            print(f'   {b:8}', '  '.join(f"{a}:{rng([S[s]['diagnostics']['since_change'][b]['rho_RH_ucur'][a] for s in ks], '{:+.2f}')}" for a in ARMS))
        print('\n  -- C recovery: first post bin delta>=0 per seed --')
        for mm in ['SBA_H_RH30'] + [f'SBA_H_EST@{a}' for a in ARMS] + [f'SBA_H_RH@{a}' for a in ARMS] + [f'MON_EST_M@{a}' for a in ARMS] + [f'MON_EST_O@{a}' for a in ARMS]:
            print(f'   {mm:16}', [S[s]['diagnostics']['recovery_first_post_bin_delta_ge_0'][mm] for s in ks])
        print('\n  -- C since-bin delta vs H (min..max) for EST_d, MON_EST_O, MON_EST_M --')
        for b in ('0-30', '30-60', '60-120', '120-240', '240+'):
            for fam in ('SBA_H_EST', 'MON_EST_O', 'MON_EST_M'):
                print(f'   {b:8} {fam:10}', '  '.join(f"{a}:{rng([S[s]['diagnostics']['since_change'][b]['delta_vs_H'][f'{fam}@{a}'] for s in ks], '{:+.2f}')}" for a in ARMS))
print('\n===== cost =====')
for s, j in sorted(S.items()):
    print(s, {k: round(v, 1) for k, v in j.items() if k in ('build_s', 'feature_s', 'fit_s_total', 'monitor_s', 'score_s', 'child_s')}, 'peakMB', round(j['peak_rss_bytes'] / 1e6))
