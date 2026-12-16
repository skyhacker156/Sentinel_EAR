# TRX-001-MINI-009-P-C1-V | Targeted amendment verification

2026-12-15 · Claude. Diff check only (`39aed15..51c8c48`, `trx001_mini009/PLAN.md`). No execution, no code written, no data generated. HFX-001 STOP preserved. Activation NONE.

**Amendment:** `codex/trx-001-mini-009-p` @ `51c8c48e1ad769687d00de15226289dd0782c463`
**Against review:** `claude/trx-001-mini-009-p-r` @ `06331a95cff69da7c8cff3192aaff403e1ae3be7`

## Verdict: **PASS** for separately authorized implementation and synthetic control checks

R1–R3 are closed at design level and N1–N7 are incorporated. One non-blocking implementation note (A1) is recorded below.

## Required items

| Item | Status | Where in the amendment |
|---|---|---|
| **R1** Frozen-transform spec | CLOSED | fit_transform/apply split; serialized means, population SDs, scaling flags, knots, constant masks, C1 thin rule, missing indicators, categorical levels and references, column order, β; outer stage-1 retained and shared; hash and reload for every transfer including identity; stop on unseen category, schema mismatch or hash drift. |
| **R2(a)** Invariance test that can fail | CLOSED | P480 destination training features and labels deterministically shifted, keys and folds preserved; changed training hashes and unchanged fold-0 input hashes required; positive control that a training-derived mean actually changes; clean process, caches cleared; all P480 fold-0 prediction hashes must be identical. The plan correctly notes that permutation alone can preserve fitted statistics and that the test cannot exclude every leak. |
| **R2(b)** Refactor fidelity | CLOSED | Matched P120 and P480 compared with pinned MINI-008 `fit_predict` and original design routines, including inner stage-1 fits, restricted to SBA_H and RH15@nat; hash equality required. The P120 native-vs-transfer identity check is retained. |
| **R3** Scoring map and contrast attachment | CLOSED | Prediction oriented to positive. SUPPORTED needs all three lower bounds > 0, any upper bound < 0 gives NOT SUPPORTED, everything else MIXED/UNRESOLVED. Primary harm uses −B(P480). The matching claim now rides on the loss contrast (H_M − R_M) − B, and R_F − R_M is stated as whole-pipeline only. P60 and P240 use B(P120) − B(destination), descriptive. Primary prediction text rewritten accordingly. |

## Recommended items

| Item | Status | Note |
|---|---|---|
| N1 | Incorporated | Frozen inversion uses the P120 training median of available RH. Spearman uses raw ranks. |
| N2 | Incorporated | Shared per-k bootstrap draws declared as an intentional change from MINI-008, with an assertion of identical ordered test days. |
| N3 | Incorporated | CONFIRMED needs all three P120 lower bounds for B > 0 and all three Spearman < 0. Sign-only agreement is WEAK, otherwise UNCONFIRMED. Interpretation withheld unless CONFIRMED. |
| N4 | Incorporated | Frozen RH linear, spline and RH_none coefficients logged, plus available-RH mean and population SD for source and each destination. Descriptive only. |
| N5 | Incorporated | P120 fitted first per k, serialized and reloaded. Serial worlds, one solver thread. No new world at or after 1,080 s, termination at 1,170 s with HOLD and partial records. |
| N6 | Incorporated | Equivalence at margin 0.5 gives little assurance about losses near 0.03. No safety inference. |
| N7 | Incorporated | LAD alternative optima caveat stated. |

Resource arithmetic rechecked: 72 main fits plus 6 matched fidelity references × 6 fits is 108 fits, and 769 × 108/210 ≈ 395 s, matching the plan.

## Non-blocking implementation note

**A1. Apply the R2(a) shift after feature construction, or expect a possible false stop.** In `mini008.py` the flow and H features come from event windows of −480 to +60 minutes around each turn, built from events across adjacent days. Fold-0 features near a week boundary can therefore depend on adjacent-week events, which are in other folds. If the shift is applied to labels before feature construction, fold-0 input hashes may change, and the plan's "unchanged fold-0 inputs" requirement would stop the run with HOLD. That stop would reflect existing generator cross-fold dependence, not a transfer leak. Shift at the feature-matrix and label level after construction, or first record whether such dependence exists. The plan's stop condition fails safe either way.

## Next gate

Founder/GPT authorization of implementation and synthetic control checks, with reviewed code and environment pinned before any experiment. This verification authorizes nothing, and Codex's branch is unchanged.
