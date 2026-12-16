# TRX-001-MINI-009-P-C1 | Does a correction survive a change in persistence?

2026-12-15 · Proposed exploratory design only · Implementation and execution on hold. Activation NONE. Preserve HFX-001 STOP, all holds and V1 isolation. No historical acquisition, financial activity, optimization or production changes.

Amendment C1 addresses [Claude review 06331a9](https://github.com/skyhacker156/Sentinel_EAR/commit/06331a95cff69da7c8cff3192aaff403e1ae3be7). Pending independent diff review.

## Evidence and scope

[MINI-008 plan](https://github.com/skyhacker156/Sentinel_EAR/blob/d840e920186e4c1106fa311cdd2e21e105e9515c/trx001_mini008/PLAN.md) · [Results and code](https://github.com/skyhacker156/Sentinel_EAR/tree/9d2a52114d83551e6bd7fb94e134843b7de5176a/trx001_mini008)

One synthetic generator, fold 0, three paired seeds across five worlds. At P120, RH15 with natural feedback had Spearman −0.174 to −0.150 and reduced mean absolute error (MAE) by 0.027–0.043 against SBA_H. This is small relative to the inherited 0.5 practical margin. P480 correlation was +0.364 to +0.388. The report attributes compensation to a reversed fitted response. Matched training alone cannot establish whether matching is necessary. No independent reproduction claimed.

## Primary question and predictions before data

P is mean dwell time in minutes. Train at P120 and freeze the complete fitted pipeline. On P480 test days, does RH15 with natural feedback increase MAE relative to the equally frozen P120 SBA_H? Predict negative transfer benefit and a positive loss of observer benefit relative to matched training at P480. No prediction of practically large harm. P120 is the identity control, expected to show a small positive benefit and negative raw correlation. Secondary P60 and P240 transfers are expected to show less benefit than matched P120. Report contrary and mixed outcomes. This tests whole-pipeline transfer across stationary worlds, not online change detection or a causal explanation of coefficient signs.

## Locked comparisons proposed for review

- Inherit MINI-008 generator, features, solver, fold assignment, cross-fitting, day boundaries and ground truth restrictions. Use fresh k = 1, 2, 3 with MINI-008 derived() on TRX-001-MINI-009|world|P|{k}, literal P shared across worlds. Check seed isolation. Keep shared schedules and noise. Hash ordered pair keys, folds and test days across worlds. Never pool paired worlds as independent samples.
- Fit once per (P,k) for P in 120, 480, 60, 240. Train only on folds other than 0. Four stage-1 fits, SBA_H and RH15@nat per world. Keep training residuals cross-fitted. Freeze all learned transforms, feature order, stage-1 outer model and final coefficients before scoring. Record hashes, solver diagnostics and versions. Preserve LAD non-uniqueness and near-zero sign caveats.
- For each destination score the frozen P120 pair and destination-trained pair on identical destination fold-0 observations. Use each pipeline's own outer stage-1 predictions for destination residuals. Reset observer each service day. Only resolved same-day j ≠ i with natural availability g_j ≤ t_i − 1 can contribute, weighted exp(−(t_i − g_j)/15). No privileged feedback, future outcomes, true state, change times or persistence labels in prediction. No destination fitting or recalibration of transferred models. The destination-trained pair is a separate reference. No history shared across worlds.
- At P120 compare native and transfer scoring paths using the same fitted objects. Require identical predictions and errors. Stop on mismatched keys, leakage, failed solver checks, mutated fits, nonfinite values, missing cells or resource overrun. Preserve partial records, no retries or replacements.

## R1 and R2. Freeze and challenge the transfer path

For each k fit P120 first. Separate fit_transform(training rows) from apply(saved parameters, rows) for each model. Retain the outer stage-1 model shared by both pipelines and both final fits. Serialize per-column means and population SDs, scaling flags, spline knots, included and skipped constant masks, C1 thin rule, missing indicators, categorical levels and references (cell, weekday, month), exact column order and β = −eqlin.marginals. Hash and reload these bytes for every transfer including identity. Use apply only on destination test rows. Stop on unseen categories, schema mismatch or hash drift. Matched fits remain isolated. Alternative LAD optima can transfer differently even with identical training objectives.

All checks below are mandatory for each fresh k. On mismatch stop with HOLD. Hash ordered predictions as little-endian float64 bytes, checking outer stage 1 and both final models.

1. Retain P120 native versus transfer identity above.
2. Challenge P480 transfer in a clean scoring process with caches cleared. Before feature construction change only destination training rows, deterministically shifting continuous feature values and labels while preserving keys and folds. Require changed training input hashes and unchanged fold-0 inputs. Verify a training-derived feature mean actually changes as a positive control in an isolated diagnostic. Replay from frozen P120 bytes. All P480 fold-0 prediction hashes must remain identical. A mere row permutation can preserve fitted statistics. This test targets leakage but cannot exclude every possible leak.
3. For matched P120 and P480 compare refactored native predictions with the pinned MINI-008 fit_predict on the same generated inputs, folds and solver settings. Use original design and fit routines throughout the reference path including inner fits, restricting final cells to SBA_H and RH15@nat. Require prediction hash equality including inner stage-1 outputs.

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

## R3. Prediction verdicts

Orient each prediction to positive using the following contrasts. Reverse and negate interval endpoints for negative directions.

- Primary harm at P480 uses −B(P480).
- Additional observer benefit from matching at P480 uses (H_M − R_M) − B. A positive difference alone cannot establish necessity. R_F − R_M measures whole-pipeline retraining only.
- Descriptive P60 and P240 predictions each use B(P120) − B(destination).

For each oriented prediction, SUPPORTED requires all three lower bounds > 0. Any upper bound < 0 gives NOT SUPPORTED. All remaining outcomes are MIXED/UNRESOLVED, including intervals touching zero without a contrary interval. Report all seed intervals. A contrary seed defeats unanimity without establishing the opposite across seeds. Practical labels require unanimity separately, otherwise mixed. Equivalence at margin 0.5 gives little assurance about small losses near 0.03. No safety inference.

Source pattern CONFIRMED requires all three P120 lower bounds for B > 0 and all three raw Spearman estimates < 0. If only the signs of all point estimates agree with predictions, label WEAK. Otherwise UNCONFIRMED. Unless CONFIRMED withhold interpretation as transfer of inversion compensation. Report all valid contrasts regardless. Secondary comparisons are descriptive without multiplicity adjustment. No generalization beyond tested worlds.

Shared bootstrap draws per k intentionally replace MINI-008 comparison-specific draws. Assert identical ordered test days before sampling. For frozen inversion use the P120 training median of available RH throughout. Use raw available RH ranks for Spearman, which needs no centering. Preserve MINI-008 availability and tie rules. Log frozen RH linear, spline and RH_none coefficients including exclusions, plus available RH mean and population SD for source training and each destination under frozen stage 1. Descriptive only.

## Resources and next gate

12 world-seed combinations × 6 fits = 72 main fits plus 6 matched fidelity references × 6 fits = 108 total planned fits. MINI-008 took 769 seconds for 210 fits. Simple fit scaling gives about 395 seconds, while per-world scaling gives about 615 seconds before extra fidelity checks and transfer scoring. Neither is a benchmark. Propose a 1,200-second wall cap, serial worlds, one solver thread, no sweep. Start no new world at or after 1,080 seconds. Terminate unfinished computation at 1,170 seconds with HOLD and preserve partial records within the cap. Preserve per-seed summaries, paired errors with day keys, bootstrap seeds, prediction and coefficient hashes, timings and checksums.

Next gate is review of this design, then separately authorized implementation and synthetic control checks. Pin reviewed code and environment before any separately authorized experiment. No results generated here.
