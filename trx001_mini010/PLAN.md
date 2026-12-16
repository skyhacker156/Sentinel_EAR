# TRX-001-MINI-010-I — Mechanism-decomposition protocol (P-C1 amended; two documentary corrections marked [I-corrected])

Author: Claude (design lead). Amends `ba38f677d975d28e090185463bdaa2727e3db912` (MINI-010-P). **Design amendment only. No implementation, no execution, no seed consumed, no code run.** See `DELTA.md` for the change list.
Basis: MINI-009-R assessment `86180df30d5dfe8e4fffc5ef9d20f39a93861005`; MINI-009 results `28c73138…` (read-only).
Holds: HFX-001 STOP preserved. Activation NONE. No optimization, no historical acquisition. Implementation and execution each need separate founder authorization.

## 1. Question and hypotheses

MINI-009 showed that a pipeline trained at P120 loses its observer benefit at other persistences, and at P480 the frozen RH15 observer is worse than the frozen baseline (B = −0.18 to −0.23 min). MINI-009-R proposed that the observer's learned response has the wrong sign at P480, but did not isolate it. MINI-010 asks: **is the P480 transfer harm attributable to a learned-response sign mismatch, or to other pipeline changes?**

| ID | Hypothesis | What is changing |
|---|---|---|
| H1 | Sign mismatch | The relationship between RH and the target residual has reversed. The frozen response (slope ≈ −0.2 min per RH unit) now points the wrong way. |
| H4 | Magnitude mismatch (shrinkage) | The relationship has the same sign but is weaker. The frozen response is too large, with no sign flip. |
| H2 | Other-pipeline drift | The non-RH terms, level or stage-1 representation drift, and the RH response is not the main cost. |
| H3 | Information-distribution shift | The RH input marginal moved, and the unchanged relationship is applied to a different input distribution. |

H1 and H4 are changes in the predictive relationship P(y | RH, x). H3 is a change in the information distribution P(RH, x). H2 is everything else. The design separates them by intervention (§3) and by non-interventional diagnostics (§5), and it states in advance what would falsify each (§7).

Evidence that motivated this design came from MINI-009's fresh-seed results (ρ(RH,u) flipped from −0.17 at P120 to +0.38 at P480; RH SD +5% to +8%; mean shift < 0.1). That makes H1 the leading hypothesis but not a blind one. The fresh seeds test it. They do not make the prior disappear.

## 2. Worlds, seeds and matched controls

- **Generator and pipeline:** unchanged from MINI-009 (extracted MINI-008 generator, STATE terms, SBA_H, RH15@nat, τ = 15, natural availability, fold 0 = test). No scientific definition changes.
- **Fresh seeds:** three paired seeds, k = 1..3, from new labels `TRX-001-MINI-010|world|P|{k}` (literal "P" shared across worlds for common random numbers) and `TRX-001-MINI-010|boot|{k}`; further labels `…|perm|{k}`. The isolation check must show these distinct from MINI-008 CRN seeds, MINI-009 experimental seeds, and all MINI-009 and MINI-010 fixture seeds. **No MINI-008 or MINI-009 experimental seed is reused.**
- **Worlds per seed:** P120 and P480 only (6 worlds). P60 and P240 are out of scope.
- **Frozen artefacts per seed:** F120 (trained at P120) and F480 (trained at P480), each in the MINI-009 byte format with digests anchored by the supervisor before any destination scoring (the B1 lesson).

### 2.1 Mandatory controls (amended in C1)

**Every control below is mandatory. There are no tiers.** The forward and reverse directions share one code path, one supervisor and one seed set, so a reverse-direction failure is evidence about the instrument as a whole. A FAIL of any control makes the run CONTROL-FAILED (§7.2), and **no positive mechanism classification may then be issued, whatever the prediction outcomes.**

| ID | Control | PASS requires | FAIL when |
|---|---|---|---|
| C1 | **Evidence integrity** (MINI-009 `verify_evidence` analogue): all 6 world records, anchors, pins, digests, no guard events, no unverified or corrupt record | complete verified set | any missing or unverified item. This returns EVIDENCE-HOLD, which sits above CONTROL-FAILED (§7.2) |
| C2 | **Anchors and identity:** frozen artefact digests equal the supervisor-held anchors; each frozen artefact scored on its own world's fold 0 reproduces the matched predictions bit for bit (F120 on P120, F480 on P480) | all digests and hashes equal | any mismatch |
| C3 | **Matched references (M1)** R_M, H_M at P480 and at P120 are produced, finite, and meet the inherited solver tolerance (relative objective gap ≤ 1e-9) | finite, within tolerance, same test keys and days as the arm worlds | nonfinite value, gap above tolerance, or key/day mismatch |
| C4 | **Source confirmation (strict, inherited, §2.2)** | CONFIRMED in all 3 seeds, forward and reverse | WEAK or UNCONFIRMED in any seed (classified by §7.2 step 3, which overrides exactly as CONTROL-FAILED does) |
| C5 | **Source-world arm behaviour (M3):** arms B, C and the s\* estimate on F120 → P120 fold 0 | no contradiction (below) | in any seed, Gain_C at P120 has lower bound > 0 (C clearly beats A), or s\* at P120 has upper bound < 0 (response clearly reversed at source) |
| C6 | **Leakage and information challenges (M5):** the A1 challenge on both frozen directions; the D pair (§6); the Q grid anchor; the Z permutation validity check | every challenge passes | any challenge fails |
| C7 | **Common random numbers and key alignment:** identical ordered test keys and days across P120 and P480 worlds of a seed, and across the bootstrap draw | identical | any difference |
| C8 | **Diagnostic isolation (§3.2):** the isolation challenge on retrospective diagnostics | arms A–D and Z byte-identical when the diagnostic outputs are perturbed or removed | any change |
| C9 | **Fixture and code gate:** the §8 fixtures and decision-logic tests passed on the very code SHA the supervisor runs (SHA pinned in the run authorization) | pass, same SHA | any failure or SHA difference |

C5 can fail only on a clear contradiction, since power at P120 is low. That is deliberate: C4 supplies the positive evidence that the response helps at source, and C5 guards against an arm that behaves wrongly there.

### 2.2 Source confirmation (inherited without change)

The MINI-009 `source_pattern` rule is reused verbatim, per seed and then across seeds:
- **Forward (F120 on P120 fold 0):** B = H_F − R_F has a **lower 95% bound > 0** in every seed, and the raw Spearman(RH, u) is **negative** in every seed. Both are required for CONFIRMED. Point-positive B with a lower bound ≤ 0 is WEAK. Anything else is UNCONFIRMED.
- **Reverse (F480 on P480 fold 0):** the exact mirror: B = H_F − R_F lower bound > 0 in every seed and raw Spearman(RH, u) **positive** in every seed (MINI-009 observed +0.36 to +0.39 at P480 with matched benefit +0.17 to +0.22).

**Disclosed risk.** The MINI-009 forward lower bounds were thin: +0.008, +0.010 and +0.023 min, from point estimates of +0.03 to +0.04 min. A rough calculation (true B near +0.035, interval half-width near 0.022, world-to-world variation ignored) gives about 0.88 per seed to clear the bound, so **roughly a one-in-three chance** that at least one of three fresh seeds returns WEAK and voids the run. The amendment preserves the strict rule as instructed. A SOURCE-UNCONFIRMED result is an informative outcome about the source benefit. It is not a design failure, costs about 9 minutes, and any follow-up needs separate authorization with new seeds.

## 3. Arms A–E (definitions)

Notation. For a frozen artefact F scored on destination fold-0 rows: p_A is the frozen RH15 prediction (MINI-009's score_frozen, unchanged). The RH block is the four frozen terms with feature RH (`RH`, `RH:0`, `RH:1`, `RH:2`). The pivot RH\* is the stored `sign_centre` (median of source-train available RH). The centred response is

ĝ(RH) = Σ_c β_c · (col_c(RH) − col_c(RH\*)), summed over RH-block terms, with frozen mean/SD scaling and spline knots.

Rows with RH unavailable (≈ 4.2% to 4.4%) are held **exactly as frozen in every arm**. For available rows, p0 = p_A − ĝ(RH) (the frozen prediction with the response removed at the pivot). Nothing below refits stage-1, SBA_H, the non-RH terms or any transform.

| Arm | Prediction (available rows) | Changes | What it isolates |
|---|---|---|---|
| **A** | p_A | nothing | Frozen reference (R_F) |
| **B** | p0 | RH response removed | The frozen observer's net contribution. Gain_B = MAE_A − MAE_B. B is **not** H_F, because the non-RH terms were fitted jointly with RH. B − H_F is reported as the joint-fit coupling |
| **C** | p0 − ĝ(RH) | response sign reversed, same magnitude | Direct test of H1. Sensitivity S1: reflect about RH = 0 instead of RH\*, to show the verdict is not an artefact of the pivot |
| **D** | p0 + ĝ_D(RH) | The 4 centred RH columns refitted by LAD (same HiGHS settings) on **destination training rows only**, available rows, target y − p0, no free intercept, frozen scaling and knots | Response recalibration alone. Everything else, including stage-1 and the RH construction from frozen stage-1 residuals, stays frozen |
| **E** | arms A–D, s\* and Z mirrored: F480 scored on P120 fold 0 | train and deploy persistence swapped | Transfer asymmetry and whether the harm reverses direction |

Additional control arms (needed for the information-vs-relationship split, §5):

| Arm | Prediction | Intervention |
|---|---|---|
| **Z** (permutation null) | p0 + ĝ(RH^perm), mean of 5 permutations | RH values permuted across days within carrier×hour cell among available test rows. **The RH marginal is preserved exactly** and the RH–y relationship is destroyed |
| **Q** (marginal match; RETROSPECTIVE) | p0 + ĝ(Q(RH)) | Rank-preserving map of destination test RH onto the source-train RH quantile function (1,001-point grid, tails clamped). **The relationship ordering is preserved and the marginal is removed as a source of difference.** It uses test RH values only (label-free, transductive), so it is a diagnostic and not deployable |
| **s\*** (RETROSPECTIVE) | p0 + s\*·ĝ(RH) | s\* is the exact LAD solution of one regressor without intercept (a weighted median) on destination test rows. It is the realised relationship expressed in units of the learned response: 1 means the learned response is right, 0 means no relationship, negative means reversed. A descriptive MAE(s) ladder at s ∈ {−2, −1.5, …, 2} is also reported |

s\* and Q are **retrospective diagnostics** (§3.1, §3.2): they use destination test information, are isolated from every other arm, and are **never used to select or tune any arm, parameter or threshold**. Arms A to D and Z contain no destination test-label fitting. D uses destination training labels only.

### 3.1 Arm classes and information sets (amended in C1)

| Class | Arms | Information used | Role |
|---|---|---|---|
| **DEPLOYABLE** (information-deployable interventions) | A, B, C, D, and their E mirrors | frozen artefact, destination inputs available at prediction time, and (D only) destination **training** rows. No destination test label, no test-set marginal | Evidence about interventions. C is a fixed a-priori rule (s = −1), not tuned |
| **NULL CONTROL** | Z | permutes test RH values (a synthetic null built from the RH inputs) | A reference construction. It is never presented as an intervention |
| **RETROSPECTIVE DIAGNOSTIC** | s\*, the MAE(s) ladder, Q | destination **test** labels (s\*, ladder) or the test RH marginal (Q) | Interpretation of mechanism only. **Never an intervention, never a recommendation** |

### 3.2 Isolation rules for retrospective diagnostics (amended in C1)

1. **One-way data flow.** Arms A–D and Z are computed and written before any retrospective diagnostic runs. The diagnostics take read-only copies of their outputs. No diagnostic result, parameter or intermediate is passed to any DEPLOYABLE or NULL arm, including as a pivot, scale, threshold, grid or random seed.
2. **Separate records.** The evidence record has three sections, `deployable`, `null_control` and `retrospective`. Every retrospective field carries `retrospective:true` and the test information it used.
3. **Isolation challenge (control C8).** Re-run the DEPLOYABLE and NULL arms with the retrospective outputs (a) deleted and (b) replaced by perturbed values. All arm predictions must be byte-identical. Static check: the arm code imports nothing from the diagnostics module.
4. **No remedy claims from diagnostics.** Statements about what *could be done* (recalibration, reversal, marginal correction) cite DEPLOYABLE arms only. A retrospective diagnostic may support a statement about *mechanism* and must be labelled so. Q and s\* are never described as methods.
5. **Verdict layers.** Every mechanism prediction carries a layer tag (§7.1). A verdict resting only on retrospective predictions is labelled RETROSPECTIVE-ONLY, and one whose layers disagree is classified UNRESOLVED-MECHANISM (LAYER-DISAGREEMENT, §7.3).

## 4. Estimands and contrasts

All contrasts are paired per pair. Positive means the first term is better (lower MAE). Intervals use the MINI-009 stationary day-block bootstrap (mean block 7, 2,000 replicates) with one shared index draw per seed (label above).

- Total = R_F − R_M. Harm = −B = R_F − H_F.
- Gain_X = MAE_A − MAE_X for X ∈ {B, C, D, Q}.
- Remainder = MAE_D − R_M (the non-response part of the transfer cost). Consistency reference: baseline_shift = H_F − H_M.
- **Share_resp = Gain_D / Total** (reported as a point value per seed). Decisions use the linear forms P4a to P4c (§7.1), defined only when PT (Total > 0) is SUPPORTED.
- **Information-vs-relationship decomposition** (identity, per world):
  MAE_A − MAE_B = (MAE_Z − MAE_B) + (MAE_A − MAE_Z).
  The first term is the cost of injecting a response with this learned amplitude and this RH marginal, whatever the relationship. The second is the effect of the actual relationship. Their change between P120 (arm behaviour in M3) and P480 gives: **marginal-related change = Δ(Z − B)** and **relationship change = Δ(A − Z)**.
- s\* with its bootstrap interval (weighted median per replicate), per world.
- Descriptive: ρ(RH, y − p0) and decile-binned conditional medians of y − p0 against RH (ten values, test rows).

**Practical margins (amended in C1).**
- **Primary: δ = 0.5 min, adopted unchanged.** It supplies the inherited MINI-008 practical labels (benefit, harm, equivalence, inconclusive) for every Gain and Total contrast.
- **Secondary, exploratory: δ₂ = 0.10 min** (fixed; ≈ 2% of the MINI-009 P480 matched-baseline MAE of about 5.08), adopted as an **exploratory** margin. Its labels are written to a separate `exploratory` block. **δ₂ never enters any prediction, control, gate or verdict.** Rationale as before: it resolves the observed effect scale (about 3 times the MINI-009 half-width), whereas δ = 0.5 min cannot return anything except equivalence for effects of this size. It is not an economic threshold, it is informed by MINI-009 results, and it is never revised after results.
- **The primary margin will probably again label every Gain "practical equivalence."** That outcome is expected and does not weaken a mechanism verdict. Mechanism verdicts rest on direction and interval rules (§7) and not on practical labels. A mechanism verdict therefore says nothing about practical importance.

## 5. Information distribution versus predictive relationship

Three independent lines of evidence, each with a different failure mode.

1. **Non-interventional diagnostics** (descriptive gates, computed on destination fold-0 test rows against source-train):
   - *Information side:* RH SD ratio, mean shift in source SD units, Wasserstein-1 distance over source SD, KS statistic, RH availability fraction, frozen stage-1 residual MAD ratio.
   - *Relationship side:* s\*, ρ(RH, y − p0), decile conditional-median curve against the frozen ĝ curve.
   - "Information essentially unchanged" gate: SD ratio in [0.90, 1.10], |mean shift| < 0.10 SD, W1/SD < 0.10. These thresholds are consistent with the MINI-009 observations (SD +5% to +8%, mean shift < 0.02 SD) and were set with those values in view. They are descriptive gates (P7 in §7.1, with an INFORMATION-SHIFTED class), not discriminating predictions, and never a verdict input.
2. **Intervention on the information side:** Q (marginal removed) and Z (relationship removed, marginal kept).
3. **Intervention on the relationship side:** C (reversed), D (recalibrated), s\*.

The mechanism is read from the pattern: a relationship change moves s\*, C and D and leaves Q near A. A marginal change moves Q and Δ(Z − B) and leaves s\* near 1. Planted fixtures (§8) show that the instrument tells these apart.

## 6. Leakage and information controls

- **Frozen scoring (A, B, C, Z, Q, s\* ladder):** the MINI-009 A1 challenge. Destination *training* rows are perturbed at the post-construction feature-matrix and label level; the frozen scorer, run in a clean `python -I` process against the supervisor-held digest, must return byte-identical predictions. Run on the P480 destination of each seed (forward) and the P120 destination (reverse).
- **D:** two challenges. (a) Perturb destination **test** labels (and the test-row features that are not the legitimately earlier-trip residuals): D's fitted coefficients must be byte-identical. (b) Perturb destination **training** labels: the coefficients must change (positive control that D is live to its data). Test labels may enter only through the RH of *later* test trips, as in MINI-009 (earlier completed trips are known at prediction time).
- **Q:** the quantile grid is computed from source-train RH (stored in an anchored auxiliary artefact with its own digest) and from destination test RH values. No destination label is used for the map.
- **Z:** permutation seed from the fixed label. Tolerance check that each permuted RH vector is an exact permutation of the original within its cell.
- Each arm declares its information set in the evidence record. The retrospective diagnostics (s\*, Q, the MAE(s) ladder) carry a `retrospective:true` tag (§3.2).
- Verdict gating, anchors and process-group deadlines follow the MINI-009 I-C1 corrections: no verdict is issued from an incomplete or unverified evidence set.
- **Retrospective isolation (C8)** and the separation of records are specified in §3.2.

## 7. Decision protocol (amended in C1)

### 7.0 Inherited statistical verdicts (unchanged)

Every prediction below is written as an **oriented quantity** T, a per-pair contrast (or per-seed estimate) for which positive supports the prediction. Its outcome is decided by the inherited MINI-009 rule, with the inherited labels and nothing else:

- **SUPPORTED:** all 3 seeds have a 95% interval with lower bound > 0.
- **NOT SUPPORTED:** any seed has an interval with upper bound < 0 (clearly on the wrong side).
- **MIXED/UNRESOLVED:** anything else, including every case where an interval merely includes 0, or fewer than 3 seeds completed.

"Falsified" in this protocol means NOT SUPPORTED, and nothing weaker. An interval that includes the null is never a rejection. Share and fraction thresholds are written as linear forms of per-pair contrasts, so they use the shared day-block bootstrap draws and need no ratio of random quantities. Practical labels (δ) and the exploratory block (δ₂) are reported next to outcomes but never change them.

### 7.1 Predictions (all at P480, forward, on fresh seeds, unless stated)

Notation: Harm = MAE_{R_F} − MAE_{H_F}; Total = R_F − R_M; Rem = Remainder = MAE_D − R_M; Gain_X = MAE_A − MAE_X. Layer: **D** = DEPLOYABLE-arm evidence, **R** = retrospective diagnostic, **N** = null-control construction.

| # | Prediction | Oriented T (positive supports) | Layer |
|---|---|---|---|
| P0 | Premise: the transfer harm replicates | Harm | D |
| PT | Total transfer cost is positive (the share predictions need it) | Total | D |
| P1 | The realised response scale is negative (sign reversed) | −s\* | R |
| P2 | Reversing the learned response helps | Gain_C | D |
| P3 | Removing the learned response helps | Gain_B | D |
| P4a | Response recalibration recovers more than half of Total (Share_resp > 0.5) | Gain_D − Rem | D |
| P4b | …more than a quarter (Share_resp > 0.25) | 3·Gain_D − Rem | D |
| P4c | …less than a quarter (Share_resp < 0.25) | Rem − 3·Gain_D | D |
| P5 | Marginal matching does **not** remove the harm | 0.5·Harm − Gain_Q | R |
| P5′ | Marginal matching removes at least half the harm (H3) | Gain_Q − 0.5·Harm | R |
| PS | The realised scale lies strictly inside (0, 1) (shrinkage) | two parts: s\* and 1 − s\*, **both** needing the SUPPORTED rule | R |
| PM | Removal beats reversal: Gain_B − Gain_C > 0 (the magnitude hypothesis predicts reversal is no better than removal; used only by MAGNITUDE) **[I-corrected wording; expression unchanged]** | Gain_B − Gain_C | D |

P4a to P4c are defined only if PT is SUPPORTED. Otherwise each is MIXED/UNRESOLVED by rule.

**Informational predictions (reported, outcomes follow §7.0, never used by any verdict):**
- **P6 relationship shift:** Δ(A − Z) = (MAE_A − MAE_Z)_P480 − (MAE_A − MAE_Z)_P120, per pair on shared keys, oriented so that positive means "the relationship went from helpful to harmful" (layer N). With P7 the companion Δ(Z − B), exploratory block only.
- **P7 information gate** (descriptive, three classes per seed, no interval): INFORMATION-UNCHANGED if SD ratio in [0.90, 1.10], |mean shift| < 0.10 SD and W1/SD < 0.10; INFORMATION-SHIFTED if any of SD ratio outside [0.75, 1.33], |mean shift| ≥ 0.25 SD or W1/SD ≥ 0.25; otherwise BORDERLINE. Thresholds were set with MINI-009 values in view.
- **P8 consistency check:** Rem ≈ baseline_shift (H_F − H_M). Two-sided, exploratory (δ₂ block only).
- **P9 reverse (E):** T = −B_rev (reverse harm) and −s\*_rev. Expected MIXED/UNRESOLVED (low power). Asymmetry of magnitude carries no prediction.

**Not predictions:** the former P9 (source-world behaviour) is now control C5. The MAE ordering C < B < A is descriptive only, since it follows from s\* < −0.5 and not from H1 alone.

### 7.2 Precedence (terminal, in order)

1. **EVIDENCE-HOLD:** control C1 fails. No verdicts are issued and nothing is reported as a result.
2. **CONTROL-FAILED:** C1 passes and any of C2, C3, C5, C6, C7, C8 or C9 fails. All predictions are reported descriptively under "unclassified". **No mechanism classification of any kind is issued.** This holds even if the predictions would otherwise support one.
3. **SOURCE-WEAK / SOURCE-UNCONFIRMED:** C2, C3 and C5 to C9 pass, but the source pattern (C4) is not CONFIRMED in all 3 seeds in either direction. The label records which: SOURCE-WEAK (the benefit lower bound ≤ 0 but point estimates positive and ρ of the right sign in all seeds) or SOURCE-UNCONFIRMED (anything else). Treated as CONTROL-FAILED for classification: nothing positive is issued.
4. **PREMISE-NOT-REPLICATED:** all controls pass but P0 is not SUPPORTED. The label records NOT SUPPORTED (harm absent or reversed) versus MIXED/UNRESOLVED. Mechanism predictions are reported descriptively. No mechanism classification is issued.
5. **Mechanism classification** (§7.3), reached only if steps 1 to 4 are all clear.

Steps 2 and 3 override: a verdict condition in §7.3 is never evaluated once a prior step has stopped the sequence.

### 7.3 Mechanism classes

Each class is a conjunction of prediction outcomes from §7.1.

| Class | Condition | Layers |
|---|---|---|
| **SIGN-MISMATCH DOMINANT** | P1, P2, P3, P4a, P5 all SUPPORTED | D and R |
| **SIGN-MISMATCH, SHARE UNRESOLVED** | P1, P2, P3, P4b, P5 SUPPORTED and P4a MIXED/UNRESOLVED | D and R |
| **SIGN-MISMATCH CONTRIBUTORY** | P1, P2, P3, P4b, P5 SUPPORTED and P4a NOT SUPPORTED | D and R |
| **MAGNITUDE (SHRINKAGE)** | PS, P3, PM, P5 all SUPPORTED | D and R |
| **OTHER-PIPELINE DOMINANT** | P4c and P5 SUPPORTED | D and R |
| **MARGINAL-SHIFT DOMINANT** | P5′ SUPPORTED | **R only: label RETROSPECTIVE-ONLY** |

**Exhaustive rule.** Let S be the set of classes whose condition holds.
- |S| = 1: that class is the classification.
- |S| = 0: **UNRESOLVED-MECHANISM** (below).
- |S| > 1: **COMPOSITE**, listing the classes. The only overlap possible by construction is MAGNITUDE with OTHER-PIPELINE (both can hold). Every other pair is mutually exclusive (P1 versus PS on the sign of s\*; P5 versus P5′; P4a/P4b versus P4c on the share).

**UNRESOLVED-MECHANISM subtypes** (first match wins):
1. **LAYER-DISAGREEMENT:** the D-layer predictions of some class are all SUPPORTED but its R-layer predictions are not (or the reverse).
2. **REJECTIONS-PRESENT:** at least one of P1 to P5′, PS, PM is NOT SUPPORTED, and no class holds. The list of rejected predictions is reported, and any hypothesis whose defining prediction is NOT SUPPORTED is reported as rejected on this evidence.
3. **UNDERPOWERED:** otherwise (all key predictions MIXED/UNRESOLVED).

A SUPPORTED class is a statement about a synthetic world's mechanism. It is not a remedy claim (§3.2 rule 4), and it carries the practical label from δ = 0.5 min next to it.

### 7.4 Non-binding expected magnitudes

From MINI-009 arithmetic, only so a reviewer can spot an implausible result: Total 0.54 to 0.72; Gain_B ≈ 0.15 to 0.30; Gain_C ≈ 0.1 to 0.5; Gain_D ≈ 0.35 to 0.55; Share_resp 0.55 to 0.75.

## 8. Instrument validation (before any experimental seed; control C9)

**Planted-mechanism fixtures.** Synthetic fixtures built from fixture seeds only. The destination labels are constructed from a known base plus s_true · ĝ(RH), with a planted harm where stated. The arms, diagnostics and classifier must recover the planted truth.

| Fixture | Plant | Must return |
|---|---|---|
| F1 null | s_true = 1, marginal unchanged | s\* interval includes 1, Gain_C < 0, no harm, so **PREMISE-NOT-REPLICATED**; no mechanism class |
| F2 sign reversal | s_true = −1 (planted harm), marginal unchanged | s\* upper bound < 0, Gain_C > 0, **SIGN-MISMATCH DOMINANT** (or SHARE UNRESOLVED only if the fixture's power is deliberately reduced) |
| F3 attenuation | s_true = 0.4 (planted harm), marginal unchanged | s\* interval strictly inside (0, 1), **MAGNITUDE (SHRINKAGE)** |
| F4 marginal-only | RH scaled ×1.4, y built from the same ĝ in observed units (relationship intact) | s\* ≈ 1, Gain_C < 0, information gate **INFORMATION-SHIFTED**, no SIGN or MAGNITUDE class |
| F5 control override | F2 with, in turn, each of C2 to C8 individually injected as a failure | **CONTROL-FAILED** every time. SIGN-MISMATCH must never be issued |
| F6 source override | F2 with the P120 benefit lower bound pushed to ≤ 0 (point benefit still positive), and again with ρ(RH, u) ≥ 0 | **SOURCE-WEAK** and **SOURCE-UNCONFIRMED** respectively, never a mechanism class |
| F7 power | F2 with the primary evaluation set reduced to **every 120th destination test row (stride 120, offset 0, in key order)**; fixture seeds, noise labels and all other parameters fixed in `FIXTURE_PARAMS.json` **before any F7 outcome was evaluated**; no outcome-driven adjustment **[I-corrected: size and seed predetermined]** | Expected UNRESOLVED-MECHANISM (UNDERPOWERED) per the original wording. **Predetermined acceptance (I-refinement, see IMPLEMENTATION.md D2):** no positive mechanism class is issued AND the label is PREMISE-NOT-REPLICATED (MIXED/UNRESOLVED) or UNRESOLVED-MECHANISM. The UNDERPOWERED subtype itself is tested by the truth table |

**Decision-logic truth-table test.** The classifier is exercised on a synthetic table of oriented-interval patterns (no data): every SUPPORTED / NOT SUPPORTED / MIXED/UNRESOLVED combination of P0, PT, P1 to P5′, PS, PM, with control and source flags. Required: (i) an interval that includes 0 returns MIXED/UNRESOLVED and never NOT SUPPORTED; (ii) steps 1 to 4 of §7.2 always dominate §7.3; (iii) every input maps to exactly one outcome (the |S| rule); (iv) the MAGNITUDE + OTHER-PIPELINE case returns COMPOSITE.

**Implementation identities.** s = 1 reproduces A exactly, s = 0 reproduces B, p0 + ĝ = p_A to 1e-12, Z preserves per-cell multisets, Q on an identical marginal is the identity, the MINI-009 test suite still passes, and arm A is bit-identical to MINI-009's `score_frozen` on its fixtures. A fixture or truth-table failure blocks execution.

## 9. Compute and resource estimate (estimate only; nothing was run)

Basis: MINI-009 artefact timings (author-reported): world build ≈ 13 s; P60/P240 worlds with 6 fits ≈ 27 to 30 s; P120 ≈ 59 s and P480 ≈ 60 s with fidelity or leakage controls included; total 575 s for 12 worlds; peak RSS 587 MB.

| Item (per seed) | Estimate |
|---|---|
| 2 worlds (P120, P480), each build + 6 fits | ≈ 56 s |
| Frozen scoring of F120 → P480 and F480 → P120, plus arms B, C, Z (5 permutations), Q | ≈ 10 s |
| D refits (forward and reverse; 4 columns, ≈ 57k rows) | ≈ 5 s |
| s\* and ladder with 2,000-replicate bootstrap (3 estimates) | ≈ 15 s |
| Fidelity re-check on the P120 world | ≈ 29 s |
| Leakage challenges (forward and reverse, plus D pair) | ≈ 60 s |
| **Per seed** | **≈ 175 s** |
| **Three seeds + aggregation** | **≈ 530 s (range 450 to 650 s)** |

This is about the same as MINI-009 (575 s) with half the worlds and more controls. Ceilings unchanged from MINI-009: 1,200 s total budget, 1,080 s child deadline, 1,170 s kill, 3.2 GB memory cap, serial, one thread, CPU affinity 0, pinned CPython 3.12.16 / numpy 2.3.5 / scipy 1.17.0 / HiGHS 1.8.0 / psutil 7.2.2. Fixture validation (§8) is a few minutes on fixture seeds. Estimated total for MINI-010-I fixture tests is about the same as MINI-009-I-C1 (≈ 80 s).

**C1 amendment:** no new fits or worlds. The added controls (reverse source confirmation, isolation challenge, classifier tests) change the estimate by a few seconds, so the estimate and ceilings above stand.

## 10. Scope limits, optional extensions and non-claims

- **Not in scope:** P60 and P240 (descriptive extension only if the founder authorizes it after the result), any new generator family, optimization of a response form, any real or historical data.
- **Known limits that remain:** one generator family; fold 0 only; paired seeds share random numbers and are not independent samples; persistence is confounded with switch rate, dwell regularity and feedback delay; LAD optimum non-uniqueness is uncontrolled (the fixed solver and tolerances are inherited); s\* is a retrospective estimate on the test rows; the frozen RH response is close to linear, so a nonlinear relationship change would appear as a mix of s\* and Share_resp.
- **Non-claims:** a SIGN-MISMATCH verdict would explain the synthetic transfer harm only. It does not show that real operational data behave this way, and it does not touch HFX-001 STOP or Activation NONE.

## 11. Proposed sequence (each step needs its own authorization)

1. **MINI-010-P-V** (optional): independent design verification by Codex.
2. **MINI-010-I:** implementation as `mini010.py` importing the SHA-pinned `mini009.py`, with the §8 fixtures and tests. No experimental seeds.
3. **MINI-010-I-V:** independent verification of the candidate.
4. **MINI-010-E:** one founder-authorized serial run with the supervisor pin, on the §2 seeds.
5. **MINI-010-R:** research assessment.

## 12. Decisions (settled in C1)

Adopted by the founder in the C1 dispatch: primary margin 0.5 min; exploratory secondary margin 0.10 min; three fresh seeds; P120 and P480 only; retrospective diagnostics s\* and Q kept isolated. No open decision remains before MINI-010-I except one risk to note: the strict source confirmation (§2.2) carries roughly a one-in-three chance of a SOURCE-WEAK result on fresh seeds.
