# TRX-001-MINI-009-P | Does a correction survive a change in persistence?

2026-12-15 · Proposed exploratory design only · Implementation and execution on hold. Activation NONE. Preserve HFX-001 STOP, all holds and V1 isolation. No historical acquisition, financial activity, optimization or production changes.

## Evidence and scope

[MINI-008 plan](https://github.com/skyhacker156/Sentinel_EAR/blob/d840e920186e4c1106fa311cdd2e21e105e9515c/trx001_mini008/PLAN.md) · [Results and code](https://github.com/skyhacker156/Sentinel_EAR/tree/9d2a52114d83551e6bd7fb94e134843b7de5176a/trx001_mini008)

One synthetic generator, fold 0, three paired seeds across five worlds. At P120, RH15 with natural feedback had Spearman −0.174 to −0.150 and reduced mean absolute error (MAE) by 0.027–0.043 against SBA_H. This is small relative to the inherited 0.5 practical margin. P480 correlation was +0.364 to +0.388. The report attributes compensation to a reversed fitted response. Matched training alone cannot establish whether matching is necessary. No independent reproduction claimed.

## Primary question and predictions before data

P is mean dwell time in minutes. Train at P120 and freeze the complete fitted pipeline. On P480 test days, does RH15 with natural feedback increase MAE relative to the equally frozen P120 SBA_H? Predict negative transfer benefit and a positive advantage for matched retraining. No prediction of practically large harm. P120 is the identity control, expected to show a small positive benefit and negative raw correlation. Secondary P60 and P240 transfers are expected to show less benefit than matched P120. Report contrary and mixed outcomes. This tests whole-pipeline transfer across stationary worlds, not online change detection or a causal explanation of coefficient signs.

## Locked comparisons proposed for review

- Inherit MINI-008 generator, features, solver, fold assignment, cross-fitting, day boundaries and ground truth restrictions. Use fresh k = 1, 2, 3 with MINI-008 derived() on TRX-001-MINI-009|world|P|{k}, literal P shared across worlds. Check seed isolation. Keep shared schedules and noise. Hash ordered pair keys, folds and test days across worlds. Never pool paired worlds as independent samples.
- Fit once per (P,k) for P in 120, 480, 60, 240. Train only on folds other than 0. Four stage-1 fits, SBA_H and RH15@nat per world. Keep training residuals cross-fitted. Freeze all learned transforms, feature order, stage-1 outer model and final coefficients before scoring. Record hashes, solver diagnostics and versions. Preserve LAD non-uniqueness and near-zero sign caveats.
- For each destination score the frozen P120 pair and destination-trained pair on identical destination fold-0 observations. Use each pipeline's own outer stage-1 predictions for destination residuals. Reset observer each service day. Only resolved same-day j ≠ i with natural availability g_j ≤ t_i − 1 can contribute, weighted exp(−(t_i − g_j)/15). No privileged feedback, future outcomes, true state, change times or persistence labels in prediction. No destination fitting or recalibration of transferred models. The destination-trained pair is a separate reference. No history shared across worlds.
- At P120 compare native and transfer scoring paths using the same fitted objects. Require identical predictions and errors. Stop on mismatched keys, leakage, failed solver checks, mutated fits, nonfinite values, missing cells or resource overrun. Preserve partial records, no retries or replacements.

## Scoring and decisions

For each seed and destination on paired test rows, write H and R for absolute error of SBA_H and RH15 respectively. Subscript F denotes frozen P120 and M denotes matched training. Report all four MAEs.

| Contrast | Per-row difference averaged over pairs | Positive means |
|---|---|---|
| Frozen benefit B (primary at P480) | H_F − R_F | Frozen observer helps versus frozen baseline |
| Matched benefit | H_M − R_M | Matched observer helps versus matched baseline |
| Retraining advantage | R_F − R_M | Matched RH15 has lower error |
| Baseline shift | H_F − H_M | Matched baseline has lower error |
| Loss of observer benefit | (H_M − R_M) − B | Incremental benefit shrinks under transfer |

Use the same paired day draws for all contrasts and B(destination) − B(P120). Inherit stationary day-block bootstrap, mean block 7, 2,000 replicates, 95% intervals per seed, PCG64 via derived(TRX-001-MINI-009|boot|{k}). Preserve raw intervals. For B, lower bound > 0 supports benefit and upper bound < 0 supports harm, otherwise direction unresolved. Separately apply MINI-008 practical labels. Lower bound ≥ 0.5 gives practical benefit, upper bound ≤ −0.5 practical deterioration, interval strictly inside (−0.5, 0.5) practical equivalence, otherwise inconclusive. A small directional loss can coexist with practical equivalence.

Require all three seed intervals to agree for a common directional conclusion, otherwise report mixed or unresolved. Apply the same unanimity rule separately for practical labels. If P120 fails to show positive B and negative raw correlation in all three point estimates, flag source pattern unconfirmed and withhold claims about transfer of inversion compensation. Report all valid results regardless. Log raw Spearman and inversion rates separately using MINI-008 definitions. Secondary comparisons are descriptive, without multiplicity-adjusted claims. No claim of generalization beyond these worlds.

## Resources and next gate

12 world-seed combinations × 6 fits = 72 fits. MINI-008 took 769 seconds for 210 fits. Simple fit scaling gives about 264 seconds, while per-world scaling gives about 615 seconds before extra transfer scoring. Neither is a benchmark. Propose a 1,200-second wall cap, serial worlds, one solver thread, no sweep. Preserve per-seed summaries, paired errors with day keys, bootstrap seeds, prediction and coefficient hashes, timings and checksums.

Next gate is review of this design, then separately authorized implementation and synthetic control checks. Pin reviewed code and environment before any separately authorized experiment. No results generated here.
