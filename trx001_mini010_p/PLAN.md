# TRX-001-MINI-010-P — Mechanism-decomposition design

Author: Claude (design lead for this step). **Design only. No execution, no seed consumed, no code run.**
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
- **Worlds per seed:** P120 and P480 only (6 worlds). P60 and P240 are dropped, since MINI-009 already shows the gradient. They are an optional extension (§10).
- **Frozen artefacts per seed:** F120 (trained at P120) and F480 (trained at P480), each in the MINI-009 byte format with digests anchored by the supervisor before any destination scoring (the B1 lesson).

Matched controls (all required before verdicts):

| ID | Control | Purpose |
|---|---|---|
| M1 | **Matched-destination references** R_M, H_M at P480 (for the forward direction) and at P120 (for the reverse direction), as in MINI-009 | Defines the total transfer cost R_F − R_M and the benefit available to the destination |
| M2 | **Identity controls:** each frozen artefact scored on its own world's fold 0 reproduces that world's matched predictions bit for bit | Confirms freezing and scoring lose nothing |
| M3 | **Source-world arm behaviour:** arms B, C, Z, the s* estimate and D run on F120 → P120 fold 0 | Shows how every arm behaves where the response is correct. Without it, a P480 gain for C could be generic noise |
| M4 | **Source-pattern gate** per seed: P120 B > 0 and raw Spearman(RH, u) < 0 | If it fails in any seed, the mechanism verdict is capped at UNRESOLVED (the response was not beneficial at source, so "mismatch" is undefined) |
| M5 | **A1-style leakage challenges** (§6) for scoring-only arms and a separate one for D | Information restrictions |
| M6 | **Planted-mechanism fixtures** (§8) | The instrument must recover known truths before it is used on the fresh seeds |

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
| **Q** (marginal match, oracle) | p0 + ĝ(Q(RH)) | Rank-preserving map of destination test RH onto the source-train RH quantile function (1,001-point grid, tails clamped). **The relationship ordering is preserved and the marginal is removed as a source of difference.** It uses test RH values only (label-free, transductive), so it is a diagnostic and not deployable |
| **s\*** (oracle) | p0 + s\*·ĝ(RH) | s\* is the exact LAD solution of one regressor without intercept (a weighted median) on destination test rows. It is the realised relationship expressed in units of the learned response: 1 means the learned response is right, 0 means no relationship, negative means reversed. A descriptive MAE(s) ladder at s ∈ {−2, −1.5, …, 2} is also reported |

s\* and Q use destination test information. They are **never used to select or tune any other arm, parameter or threshold**. Arms A to D and Z contain no destination test-label fitting. D uses destination training labels only.

## 4. Estimands and contrasts

All contrasts are paired per pair. Positive means the first term is better (lower MAE). Intervals use the MINI-009 stationary day-block bootstrap (mean block 7, 2,000 replicates) with one shared index draw per seed (label above).

- Total = R_F − R_M. Harm = −B = R_F − H_F.
- Gain_X = MAE_A − MAE_X for X ∈ {B, C, D, Q}.
- Remainder = MAE_D − R_M (the non-response part of the transfer cost). Consistency reference: baseline_shift = H_F − H_M.
- **Share_resp = Gain_D / Total.** Defined only when the Total interval's lower bound exceeds 0.2 min. Otherwise it is UNDEFINED and the dependent rules return UNRESOLVED.
- **Information-vs-relationship decomposition** (identity, per world):
  MAE_A − MAE_B = (MAE_Z − MAE_B) + (MAE_A − MAE_Z).
  The first term is the cost of injecting a response with this learned amplitude and this RH marginal, whatever the relationship. The second is the effect of the actual relationship. Their change between P120 (arm behaviour in M3) and P480 gives: **marginal-related change = Δ(Z − B)** and **relationship change = Δ(A − Z)**.
- s\* with its bootstrap interval (weighted median per replicate), per world.
- Descriptive: ρ(RH, y − p0) and decile-binned conditional medians of y − p0 against RH (ten values, test rows).

**Practical margins.** All Gain labels follow MINI-008's practical rule (benefit, harm, equivalence, inconclusive) at two margins, both fixed now:
- **Primary: δ = 0.5 min, preserved unchanged.**
- **Secondary: δ₂ = 0.10 min** (a fixed absolute value, ≈ 2% of the MINI-009 P480 matched-baseline MAE of about 5.08).

Justification for δ₂: (i) it is about 3 times the MINI-009 interval half-width (≈ 0.03), so a label can actually resolve; (ii) it sits between the MINI-009 P240 harm (≈ 0.08) and P480 harm (≈ 0.21), so it separates the gradient already observed; (iii) δ = 0.5 min is ≈ 10% of MAE and about 2.3 times the largest effect seen, so it cannot return anything except equivalence. Limits: δ₂ is not an economic or operational threshold (none exists), it is informed by MINI-009 results, and it is a design choice that the founder may overrule before execution. It is never revised after seeing results. **Mechanism verdicts (§7) are driven by direction and interval rules, not by practical labels.** The primary margin will probably label every Gain "practical equivalence" again, and that outcome is expected and does not weaken a mechanism verdict.

## 5. Information distribution versus predictive relationship

Three independent lines of evidence, each with a different failure mode.

1. **Non-interventional diagnostics** (descriptive gates, computed on destination fold-0 test rows against source-train):
   - *Information side:* RH SD ratio, mean shift in source SD units, Wasserstein-1 distance over source SD, KS statistic, RH availability fraction, frozen stage-1 residual MAD ratio.
   - *Relationship side:* s\*, ρ(RH, y − p0), decile conditional-median curve against the frozen ĝ curve.
   - "Information essentially unchanged" gate: SD ratio in [0.90, 1.10], |mean shift| < 0.10 SD, W1/SD < 0.10. These thresholds are consistent with the MINI-009 observations (SD +5% to +8%, mean shift < 0.02 SD) and were set with those values in view. They are gates for reading the diagnostics, not discriminating predictions.
2. **Intervention on the information side:** Q (marginal removed) and Z (relationship removed, marginal kept).
3. **Intervention on the relationship side:** C (reversed), D (recalibrated), s\*.

The mechanism is read from the pattern: a relationship change moves s\*, C and D and leaves Q near A. A marginal change moves Q and Δ(Z − B) and leaves s\* near 1. Planted fixtures (§8) show that the instrument tells these apart.

## 6. Leakage and information controls

- **Frozen scoring (A, B, C, Z, Q, s\* ladder):** the MINI-009 A1 challenge. Destination *training* rows are perturbed at the post-construction feature-matrix and label level; the frozen scorer, run in a clean `python -I` process against the supervisor-held digest, must return byte-identical predictions. Run on the P480 destination of each seed (forward) and the P120 destination (reverse).
- **D:** two challenges. (a) Perturb destination **test** labels (and the test-row features that are not the legitimately earlier-trip residuals): D's fitted coefficients must be byte-identical. (b) Perturb destination **training** labels: the coefficients must change (positive control that D is live to its data). Test labels may enter only through the RH of *later* test trips, as in MINI-009 (earlier completed trips are known at prediction time).
- **Q:** the quantile grid is computed from source-train RH (stored in an anchored auxiliary artefact with its own digest) and from destination test RH values. No destination label is used for the map.
- **Z:** permutation seed from the fixed label. Tolerance check that each permuted RH vector is an exact permutation of the original within its cell.
- Each arm declares its information set in the evidence record. The oracle diagnostics (s\*, Q) carry an `oracle:true` tag.
- Verdict gating, anchors and process-group deadlines follow the MINI-009 I-C1 corrections: no verdict is issued from an incomplete or unverified evidence set.

## 7. Preregistered predictions, falsification and decision rules

All predictions are on fresh seeds at P480 forward unless stated. Unanimity across 3 seeds is required for SUPPORTED, as in MINI-009. Intervals are 95% day-block bootstrap.

**Predictions registered under H1 (sign mismatch dominant):**

| # | Prediction | Falsified if |
|---|---|---|
| P1 | s\* < 0: the upper bound of its interval is below 0 in 3/3 seeds | any seed's interval includes 0 or lies above it |
| P2 | Gain_C > 0 with the interval excluding 0, in 3/3 seeds | any seed's Gain_C interval includes 0 or is negative |
| P3 | Gain_B > 0 in 3/3 seeds, and the MAE ordering C < B < A in every seed | Gain_B ≤ 0 in any seed |
| P4 | Share_resp ≥ 0.5 in 3/3 seeds (expected 0.55 to 0.75 from the MINI-009 arithmetic) | Share_resp < 0.5 in any seed |
| P5 | Remainder is explained mostly by baseline drift: \|Remainder − (H_F − H_M)\| < δ₂ in 3/3 seeds | a gap ≥ δ₂ in any seed (other non-response change exists) |
| P6 | Q does not remove the harm: Gain_Q < 0.5 × Harm in 3/3 seeds | Gain_Q ≥ 0.5 × Harm in all 3 seeds (H3 supported) |
| P7 | Information gate (§5.1) passes in 3/3 seeds | gate fails in any seed (information shift is then not negligible) |
| P8 | Δ(A − Z) = (A − Z)\_P480 − (A − Z)\_P120 ≥ +δ₂ (MAE_A − MAE_Z is negative where the relationship helps and positive where it hurts, so this is a shift from helpful to harmful) and \|Δ(Z − B)\| < δ₂ | either condition fails in any seed |
| P9 (controls, M3) | At P120: Gain_C ≤ 0 (C no better than A) in 3/3 seeds, and s\* > 0 in 3/3 | C beats A at P120 with an interval excluding 0 (the response is not beneficial at source, so the P480 inference is voided) |
| P10 (reverse, E) | B_rev < 0 as a point estimate in 3/3 seeds, with s\*_rev < 0 in the point estimate | B_rev > 0 with lower bound > 0 in any seed (harm is not symmetric, which weakens the general sign-mismatch story) |

E is low-powered, since the P120 relationship is weak (|ρ| ≈ 0.17). P10 is therefore directional only. **Asymmetry in magnitude (|harm_rev| versus |harm_fwd|) carries no prediction and is exploratory.**

**Verdict table (per cross-seed pattern):**

| Verdict | Condition |
|---|---|
| **SIGN-MISMATCH DOMINANT** | M4 CONFIRMED in 3/3 seeds, and P1, P2, P3, P4, P6 all hold |
| **SIGN-MISMATCH CONTRIBUTORY** | P1 and P2 hold, and Share_resp in [0.25, 0.5) in 3/3 seeds |
| **MAGNITUDE (SHRINKAGE), no sign flip** | s\* interval strictly inside (0, 1) in 3/3 seeds, with Gain_B > 0 and Gain_C ≤ Gain_B |
| **OTHER-PIPELINE DOMINANT** | Share_resp < 0.25 in 3/3 seeds |
| **MARGINAL-SHIFT DOMINANT** | Gain_Q ≥ 0.5 × Harm in 3/3 seeds |
| **UNRESOLVED** | none of the above, M4 not CONFIRMED in 3/3, any control (M2, M3) failing, or Share_resp UNDEFINED |

The verdicts are checked in that priority order. More than one of them can hold in part, and the report lists every prediction's outcome regardless of the verdict. A prediction counts as SUPPORTED / NOT SUPPORTED / MIXED by the MINI-009 prediction_verdict rule.

**Non-binding expected magnitudes** (from MINI-009 arithmetic, given so a reviewer can spot an implausible result and not to pass or fail anything): Total 0.54 to 0.72; Gain_B ≈ 0.15 to 0.30; Gain_C ≈ 0.1 to 0.5; Gain_D ≈ 0.35 to 0.55.

## 8. Instrument validation: planted-mechanism fixtures (before any experimental seed)

Synthetic fixtures built from fixture seeds only. The destination labels are constructed from a known base plus s_true · ĝ(RH); the analysis code, the arms and the verdict logic must recover the planted truth.

| Fixture | Plant | Must return |
|---|---|---|
| F1 null | s_true = 1, marginal unchanged | s\* ≈ 1 (interval includes 1), Gain_C < 0, Share_resp ≈ 0, information gate passes, verdict is none of the mechanism verdicts |
| F2 sign reversal | s_true = −1, marginal unchanged | s\* interval excludes 0 and 1 and lies below 0, Gain_C > 0, verdict SIGN-MISMATCH (Gain_D recovers the planted gap) |
| F3 attenuation | s_true = 0.4, marginal unchanged | s\* interval strictly inside (0, 1), verdict MAGNITUDE |
| F4 marginal-only | RH scaled ×1.4, y built from the same ĝ in observed units (relationship intact) | s\* ≈ 1, Gain_C < 0, the information gate **fails** (SD ratio ≈ 1.4), no SIGN or MAGNITUDE verdict |

Plus implementation identities: s = 1 reproduces A exactly, s = 0 reproduces B, p0 + ĝ = p_A to 1e-12, Z preserves per-cell multisets, Q on an identical marginal is the identity, the MINI-009 test suite still passes, and arm A is bit-identical to MINI-009's `score_frozen` on its fixtures. A fixture failure blocks execution.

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

## 10. Scope limits, optional extensions and non-claims

- **Not in scope:** P60 and P240 (descriptive extension only if the founder authorizes it after the result), any new generator family, optimization of a response form, any real or historical data.
- **Known limits that remain:** one generator family; fold 0 only; paired seeds share random numbers and are not independent samples; persistence is confounded with switch rate, dwell regularity and feedback delay; LAD optimum non-uniqueness is uncontrolled (the fixed solver and tolerances are inherited); s\* is an oracle estimate on the test rows; the frozen RH response is close to linear, so a nonlinear relationship change would appear as a mix of s\* and Share_resp.
- **Non-claims:** a SIGN-MISMATCH verdict would explain the synthetic transfer harm only. It does not show that real operational data behave this way, and it does not touch HFX-001 STOP or Activation NONE.

## 11. Proposed sequence (each step needs its own authorization)

1. **MINI-010-P-V** (optional): independent design verification by Codex.
2. **MINI-010-I:** implementation as `mini010.py` importing the SHA-pinned `mini009.py`, with the §8 fixtures and tests. No experimental seeds.
3. **MINI-010-I-V:** independent verification of the candidate.
4. **MINI-010-E:** one founder-authorized serial run with the supervisor pin, on the §2 seeds.
5. **MINI-010-R:** research assessment.

## 12. Decisions for the founder (before MINI-010-I)

1. Confirm δ₂ = 0.10 min as the secondary margin, or replace it. The primary δ = 0.5 stays either way.
2. Confirm 3 fresh seeds and worlds P120 and P480 only.
3. Confirm that oracle diagnostics (s\*, Q) are acceptable as clearly tagged, non-deployable arms.
