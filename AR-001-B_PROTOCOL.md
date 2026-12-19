# AR-001-B — Frozen-candidate protocol: early-trajectory selection on LCBench (Claude)

Sentinel Labs / Subutai / AR-001-B · 18 December 2026. **Design only.** No benchmark acquisition, implementation, paid resources or execution. All existing STOP decisions preserved. Activation NONE.

- AR-001-A bounded-feasibility ADMIT accepted.
- This document becomes **frozen** only when the founder adopts it, at which point its SHA-256 becomes the protocol pin.

**Question.** Under matched epoch budgets, does adding early-trajectory characteristics to current-performance ranking (C) lower final selection regret relative to current-performance ranking alone (B)?

**Prior art (not a novelty claim).** Arm B is the successive-halving / Hyperband promotion rule. Learning-curve extrapolation and freeze-thaw methods already use trajectory information on LCBench. This study measures engineering value under one simple, fixed rule.

## 1. Benchmark facts and items still to verify at I1
| Item | Status |
|---|---|
| Content | 2,000 configurations × 35 OpenML datasets × 50 epochs (automl/LCBench README). Funnel MLPs trained with momentum SGD; 7 hyperparameters. |
| Release | `data_2k_lw` (lightweight). Source used by Syne Tune: `https://figshare.com/ndownloader/files/21188598`. |
| Code licence | Apache-2.0 (GitHub automl/LCBench). **Data-file licence on figshare: UNVERIFIED.** Must be confirmed before acquisition; if it is not permissive, STOP. |
| Indexing | Published descriptions disagree: 50, 51 or 52 steps per curve. **Frozen rule:** the loader must show that each curve has the documented length. Index 0 is taken as the pre-training evaluation if its value is consistent with untrained performance; epochs 1–50 are then used, and any trailing terminal duplicate is dropped. Any mismatch is **STOP_INDEXING**, with no guessing. |
| Metrics | Validation accuracy is the **selection signal**; test accuracy is the **evaluation signal**. The test metric's presence and name must be verified at I1. **If no per-configuration final test metric exists, STOP_METRIC**, so selection and evaluation are never scored on the same signal. |
| Storage and compute | The zipped JSON is expected to be hundreds of MB (unverified; the Syne Tune converted objective array is about 98 MB). Analysis is seconds of CPU; no GPU. |

## 2. Parameters: challenge and resolution (before freeze)
| Parameter | Proposed | Challenge | Frozen value |
|---|---|---|---|
| Cutoff | Epoch 20 (40% of curve) | Late cutoffs leave little headroom: current rank is already highly correlated with final rank, so a true benefit could be invisible (ceiling). Matched cost would be 2,600 of 5,000 epochs (52%), which is weak acceleration. | **Primary epoch 10** (cost 100×10 + 20×40 = 1,800 epochs, 36%). **Epoch 20 kept as the single pre-registered secondary**, with Holm correction across the two. |
| Group size | 100 | Fine. 2,000 configurations make exactly 20 disjoint groups per dataset. Groups inside one dataset are **not** independent. | 100; 20 groups per dataset by a fixed permutation (§3). |
| Retained | 20 | Fine (top 20%, the SH halving-class ratio of about 1/5). | 20 |
| Trajectory window | not given | A window of at least 5 epochs is needed for differences. At cutoff 10, w = 5 uses epochs 5–10. | w = 5 |
| Dataset split | not given | 35 datasets give at most 35 independent units; power lives in the held-out count. | 10 development / 25 held-out (§3) |

## 3. Splits (deterministic; set before data access)
- **Datasets:** sort the 35 dataset names by SHA-256 of the UTF-8 name, ascending. The first 10 are **development**, the remaining 25 are **held-out**. Dataset names come from the README list, not from the data.
- **Groups:** within each dataset, sort configuration ids 0–1999 by SHA-256 of `f"AR001|{config_id}"`; consecutive blocks of 100 form groups 1–20. The same partition applies to every dataset.
- **Use of the development split:** pipeline validation, indexing checks and runtime only. **No tuning of any formula, weight, window, cutoff or threshold.** Development outcomes may be reported, but they cannot change §4–§6.

## 4. Arms and exact formulas
For group G, cutoff t (10 primary, 20 secondary), window w = 5, and the validation-accuracy curve v_e (epochs 1–50):
- **A (reference):** every configuration trained to epoch 50; the choice is the configuration with the highest v_50. Cost is 5,000 epochs.
- **B:** retain the 20 highest v_t.
- **C:** compute within-group ranks (rank 1 = best; average ranks for ties) of:
  - current performance V = v_t (higher is better);
  - stability S = −pstdev(Δv_{t−w+1}, …, Δv_t), where Δv_e = v_e − v_{e−1} (higher is better);
  - persistence P = (1/w) Σ 1[Δv_e > 0] over the same window (higher is better);
  - rank displacement D = rank_G(v_{t−w}) − rank_G(v_t), within-group ranks (higher means improving).
  - **Score = 0.5·r(V) + (1/6)·(r(S) + r(P) + r(D))** (lower is better); retain the 20 lowest. The weights are fixed a priori (equal weight for current performance versus trajectory as a block), **not tuned**.
- **Ties:** in B, C and the final choice, ties are broken by ascending configuration id.
- **After retention (B and C):** retained configurations continue to epoch 50, and the final choice is the highest v_50 among them. Matched cost is 100·t + 20·(50 − t) epochs, the same for B and C.
- **Concealment:**
  - the ranking function receives arrays truncated to epochs ≤ t;
  - its retained-id list is written and hashed before the evaluator loads epochs > t or any test metric;
  - a test asserts that the ranking code cannot reach the full arrays.

## 5. Outcomes
- **Selection regret** for an arm: R = test(A's choice) − test(arm's choice). This can be negative, because A selects on validation and is not a test-accuracy oracle. Accuracy is in percentage points.
- **Primary statistic:** per held-out dataset d, ΔR_d = mean over its 20 groups of (R_B − R_C). Positive means C is better. The headline figure is the mean of ΔR_d over the 25 held-out datasets.
- **Uncertainty:** a dataset-level bootstrap (datasets resampled with replacement, groups kept within dataset), 10,000 replicates, NumPy PCG64 seed 20261218, percentile 95% CI. Also reported: the number of datasets with ΔR_d > 0 and an exact two-sided sign test.
- **False exclusion (FE):** A's choice is not among the arm's 20 retained configurations. FE rate = share of groups.
  - **Ceiling:** C's FE rate must not exceed B's by more than **2 percentage points** across held-out groups (non-inferiority; at most about 10 of 500 groups).
  - **Justification:** a rule that loses the eventual winner more often is a cost even when regret averages out. 2 pp is the smallest margin that the 500 held-out groups can resolve at roughly one standard error for FE rates near 10–20%.
- **Overhead:** epochs for every arm (B = C by construction); LCBench's recorded per-epoch wall time, if the field is present (verified at I1), as a secondary budget; CPU seconds spent computing the C features (expected to be negligible, reported).

## 6. Mechanical decision (primary cutoff; secondary is Holm-adjusted and confirmatory only)
- Practical threshold δ = **0.10 pp** test accuracy (pre-set).
- **PASS:** bootstrap 95% CI lower bound of mean ΔR > 0, **and** mean ΔR ≥ δ, **and** the FE non-inferiority holds.
- **STOP:** the CI upper bound is below δ (a practically useful benefit is excluded), **or** FE non-inferiority fails, **or** any STOP_INDEXING, STOP_METRIC or licence failure.
- **INCONCLUSIVE:** anything else.
- **Fixed now:** no reanalysis, no alternative weights, windows or cutoffs, and no dataset exclusion after unblinding, except datasets with non-finite curves. That exclusion rule is applied before unblinding and its count is reported.

## 7. Stages (each separately authorized)
- **I1:**
  - acquire LCBench and verify the licence, indexing, metric names and time fields;
  - implement against synthetic curves;
  - run independent verification;
  - report development-split integrity only.
- **E1:** a single held-out run and the hashed result, with no reruns.
- **Resources:** about 0.1–1 GB storage and seconds to minutes of CPU, at $0.
