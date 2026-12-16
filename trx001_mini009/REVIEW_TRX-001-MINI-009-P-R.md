# TRX-001-MINI-009-P-R | Claude design review of the MINI-009-P persistence-transfer plan

2026-12-15 · Claude, founder-direct "SUBUTAI — TRX-001-MINI-009-P-R". **Design review only. No code was written or run. No data was generated.** HFX-001 STOP and all holds are preserved. Activation NONE.

**Reviewed pin:** `codex/trx-001-mini-009-p` @ `39aed15b6ee0ef9bed5e164e2e4c7eb9140bef07` (`trx001_mini009/PLAN.md`, 42 lines). It was read against the inherited code `trx001_mini008/mini008.py` @ `9d2a521`.

**Evidence basis:** static reading of PLAN.md and mini008.py only. The resource arithmetic was rechecked: 769/15 × 12 ≈ 615 s and 769 × 72/210 ≈ 264 s, matching the plan.

## Verdict: **HOLD (narrow)** for implementation

The question, the comparisons, the seed design and the decision rules are sound and well bounded. One implementation gap is material: as written, the inherited code would leak destination information into the "frozen" pipeline, and the plan's only equivalence check cannot detect that leak (B1). Two smaller items, B2 and B3, make the primary predictions unscorable or confounded.

These need a short amendment to PLAN.md, not a redesign. Once R1–R3 are committed, a diff check of that amendment is sufficient to convert this to PASS. A full re-review is not needed.

## Strengths (no change needed)

- **Fresh seeds.** The seeds use the label `TRX-001-MINI-009|world|P|{k}`, with the literal "P" shared across worlds (as in MINI-008). The P120 source pattern is therefore *re-tested on data that did not motivate the hypothesis*. The source-pattern gate that withholds transfer claims if P120 does not reproduce is a good guard.
- **Common random numbers.** These give identical pair keys, folds and test days across worlds. Paired cross-world contrasts are legitimate, and pooling paired worlds is correctly forbidden.
- **Fold structure.** `fold = week % 4`, so every same-day observer source j for a fold-0 test row is itself fold-0. Destination RH therefore needs only the frozen *outer* stage-1, and inner cross-fitting matters for training only. The plan's wording is consistent with this.
- **Observer rules.** These are unchanged from MINI-006/007/008: natural availability g_j ≤ t_i − 1, j ≠ i, a daily reset, and no privileged information.
- **The contrast table.** It separates the observer effect, the baseline shift and the retraining advantage. The plan states honestly that the expected effect (~0.03) is small against δ = 0.5.

## Material blockers

**B1. The frozen pipeline is not frozen under the inherited code, and the identity check cannot detect this.**

In `mini008.py`, `design(feats, fit_rows)` recomputes all of the following from whichever world's `x` it is given:

- standardization mean and SD;
- spline knots (quantiles);
- the skipped-constant-column set;
- the C1 `thin` handling;
- the cell, weekday and month level sets and their reference levels.

`fit_predict` also returns only predictions, not β. Calling the inherited path with "P120 fit rows" on P480 `x` would therefore build the transform from **P480 training-fold features**. That is destination fitting, and it violates the plan's own rule.

The proposed check is "native vs transfer path at P120 with identical predictions". It runs where source = destination, so it passes whether or not this leak exists.

**B2. The primary prediction has no scoring map.**

PLAN.md states predictions and says to "report contrary and mixed outcomes". It does not say which interval outcomes make a prediction SUPPORTED, NOT SUPPORTED or MIXED. MINI-008 had such a mapping. Without it, the primary result can be read post hoc.

**B3. The matched-retraining prediction is attached to a confounded contrast.**

"Positive advantage for matched retraining" maps most naturally to R_F − R_M. That contrast includes the baseline/whole-pipeline shift (H_F − H_M), so it can be positive even if the observer contributes nothing. The observer-specific question ("is matching necessary for the observer's benefit?") belongs to the loss contrast (H_M − R_M) − B.

## Required amendments (to commit before implementation)

**R1. Explicit frozen-transform specification.**

- Split `design` into `fit_transform(source training rows)` and `apply(params, any rows)`. The stored params are:
  - per-feature mean and SD;
  - knots;
  - the included-column mask, including skipped constants;
  - the `thin` rule;
  - categorical level sets and the reference level;
  - column order;
  - β (= −eqlin.marginals).
- Store both the stage-1 outer model and the final model for SBA_H and RH15@nat.
- Destination rows pass only through `apply`.
- If a destination categorical level is unseen in the source, stop. Do not zero-fill silently. (Under CRN this should not happen; assert it.)

**R2. A leakage test that can fail.** Add both checks as stop conditions.

- **(a) Invariance test.** Frozen-P120 predictions on P480 fold-0 must be byte-identical (`pred_sha256`) after the P480 *training-fold* rows are altered (for example, permuted features and labels). This proves that no destination training data enters the transfer path.
- **(b) Refactor fidelity.** On the fresh seeds, the refactored native path's predictions for the matched P120 and P480 models must equal the unrefactored MINI-008 `fit_predict` predictions (hash match).

The plan's existing P120 native-vs-transfer identity check stays as a third check.

**R3. Prediction scoring map and contrast attachment.**

- **Primary (B at P480 < 0):**

  | Seed intervals | Verdict |
  |---|---|
  | All 3 have upper bound < 0 | SUPPORTED |
  | Any has lower bound > 0 | NOT SUPPORTED |
  | Anything else | MIXED/UNRESOLVED |

- **"Matching necessary for the observer"** is scored on the loss contrast (H_M − R_M) − B > 0, with the same map. R_F − R_M is reported as a whole-pipeline contrast and is not used for the observer claim.
- **P60 and P240 secondary predictions:** score them the same way, labelled descriptive.

## Recommended amendments (non-blocking)

- **N1. Inversion under transfer.** State that the sign centre for frozen-pipeline inversion and raw Spearman is the **source P120 training median** of RH. The destination median would be destination fitting.
- **N2. Bootstrap deviation.** MINI-008 seeded each comparison separately (`derived('…|boot|' + world|k|name)`). The plan's shared per-k draws (`TRX-001-MINI-009|boot|{k}`) are the better choice for the paired cross-world contrasts. Declare this as an intentional deviation, and assert an identical day set across worlds before drawing.
- **N3. Source-pattern gate strength.** Call it "confirmed" only if B(P120) has a lower bound > 0 in all 3 seeds and raw Spearman < 0 in all 3. If it holds on point estimates only, label it "weak".
  - MINI-008's own P120 benefit was +0.027..+0.043 with CIs excluding 0. The CI bar is therefore achievable and comparable.
- **N4. Descriptive mechanism log, no causal claim.** Record:
  - the frozen RH-block coefficients (linear term plus spline terms) and the RH_none coefficient;
  - the mean and SD of destination RH under the frozen stage-1, against the source training values.

  The cost is small, and it separates "sign-flipped response" from "residual-level shift" descriptively.
- **N5. Execution order.**
  - For each k, fit P120 first.
  - Serialize the frozen objects, record their hashes, and *reload from the serialized bytes* for all destination scoring. This proves the pipeline is frozen.
  - Run worlds serially with one solver thread.
  - Start no new world after 1,080 s, and kill at 1,170 s with HOLD and partial publication, as in MINI-008.
- **N6. Practical labels.** Pre-state that, at an effect scale of ~0.03 against δ = 0.5, PRACTICAL EQUIVALENCE is near-certain and non-informative. It must not be read as "transfer is safe".
- **N7. LAD non-uniqueness.** The transferred predictions depend on the specific optimal vertex highs-ipm returns. An alternative optimum with the same source objective could transfer differently. State this as a caveat; no fix is required.

## Assessment by criterion

| Criterion | Assessment |
|---|---|
| **Methodological validity** | Sound. The question is narrow, the identity control and source gate are good, CRN pairing is correct and no pooling is allowed. The B3 contrast attachment needs fixing. |
| **Implementation feasibility** | Feasible. It needs the R1 refactor (design → fit/apply, β retention). The ~615 s estimate under a 1,200 s cap is plausible serially, because transfer scoring is a sparse product plus one extra RH pass. |
| **Transfer isolation** | Correct in intent: no destination fitting or recalibration, a separate matched reference and no shared history. As implemented by inheritance, it is **not** isolated (B1). |
| **Leakage controls** | Feature-level rules are good: no u, change times, persistence labels or future outcomes. The only proposed check cannot detect the transform leak (R2). |
| **Statistical interpretation** | Per-seed unanimity, raw intervals kept, direction separated from practical labels and secondaries descriptive: all appropriate. The scoring map is missing (B2), and N3 and N6 are needed so that a null cannot be over-read. |

## Next gate

Founder/GPT decide whether to adopt R1–R3, with N1–N7 at their discretion, as a PLAN.md amendment on `codex/trx-001-mini-009-p`. Claude then performs a diff check against this review. If R1–R3 are present, the verdict is **PASS** for separately authorized implementation and synthetic control checks.

No implementation, execution, acquisition or optimization is authorized by this review. Codex's branch is unchanged.
