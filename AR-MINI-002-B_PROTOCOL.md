# AR-MINI-002-B — Prospective crossover confirmation protocol (Claude, frozen candidate)

Sentinel Labs / Subutai / AR-MINI-002-B · 19 December 2026. **Design only.**
- No execution, implementation, tuning or acquisition.
- AR-MINI-001 (protocol `fc996b45…`, implementation `885def7…`, E1 record) is preserved **unchanged**. Its seeds (`ARMINI`, `FIXTURE`) are never reused.
- Synthetic generators only; no external-generalization or novelty claims.
- Holds preserved. Activation NONE.

**Question.** Does the incremental selection advantage of trajectory-aware ranking over current-performance ranking **decline, and possibly reverse,** from epoch 10 to epoch 20? Is any decline due to fixed-weight mismatch, ranking degradation or information loss?

## 1. Arms (B and C unchanged from AR-001-B-C1 / AR-MINI-001-A-C1)
**Shared settings:**
- 100 configurations per group, 50 epochs, retain 20, window w = 5.
- Doubled midranks; ties broken by the lowest id.
- Final choice: the highest v_50 among the retained configurations.

**Arms:**
- **A:** the highest v_50.
- **B:** the top 20 by v_t.
- **C:** score = `3·R(V) + R(S) + R(P) + R(D)`.
- **D (new):** score = `w_t·R(V) + R(S) + R(P) + R(D)`.
  - w_t is chosen **per checkpoint** from the fixed grid {1, 2, 3, 4, 6, 9, 15, ∞}, where ∞ means "use B".
  - C is w = 3, so D can recover both B and C.

**Calibration of D (development seeds only).**
- For each checkpoint t, pick the w that maximizes the development mean of test(D_choice) − test(B_choice), pooled equally across F1–F5.
- Ties go to the larger w, the more conservative choice.
- The frozen weight table is written and SHA-256 committed **before** any confirmation or held-out seed is generated. It is never revised.

**Matched cost at checkpoint t:** 100·t + 20·(50 − t) epochs, identical for B, C and D.

## 2. Generators, seeds and samples
- **F1–F5:** exactly the AR-MINI-001-A-C1 §3 formulas and constants.
- **H1 (held-out transfer, specified independently).** Power-law convergence plus a learning-rate step:
  - m_e = a − (a − 0.10)·(1 + e/τ)^(−β), with a ~ U(0.70, 0.90), τ ~ LogU(1, 10) and β ~ U(0.5, 1.5);
  - for e ≥ 25, a step-boost s·(1 − exp(−(e − 24)/3)) is added, with s ~ U(0, 0.04);
  - heteroscedastic noise: σ_e = 0.002 + 0.01·exp(−e/8).
  - H1 is never used in calibration.
- **Controls, extended so they cover every checkpoint up to 30:**
  - **N1-30:** one shared curve, identical with zero noise, through **epoch 30**; then the AR-MINI-001 continuation from c(30), with σ = 0.002.
  - **N2-30:** the shared curve plus iid N(0, 0.01²) through epoch 30; then continuation from c(30). The final value is independent of the prefix.
- **Seeds:** first 8 bytes of SHA-256(`{P}|{family}|{g}`), read big-endian, then SeedSequence.spawn(4) with stream roles as in AR-MINI-001-A-C1. The prefixes are **disjoint**:
  - `AR2DEV`: 5 families × 100 groups;
  - `AR2CONF`: 5 × 200 groups;
  - `AR2HOLD`: H1 × 200 groups;
  - `AR2CTRL`: N1-30 and N2-30 × 200 groups each.
- **Pairing:** every group is evaluated at **all** checkpoints {6, 10, 12, 15, 18, 20, 30}. Primary checkpoints are 10 and 20; the rest are descriptive.

## 3. Primary estimands (confirmation set, F1–F5 pooled with equal family weight)
- **Per-group gains** at checkpoint t: G_C(t) = test(C_t) − test(B_t) and G_D(t) = test(D_t) − test(B_t), in percentage points.
- **Primary quantities:**
  - **Δ_C** = mean[G_C(20) − G_C(10)], paired within each group: the early-to-late change;
  - **Ḡ_C(10)** and **Ḡ_C(20)**;
  - **M20** = mean[G_D(20) − G_C(20)]: the weight-mismatch contrast.
- **False exclusion:** FE_X(t) is the share of groups in which arm X drops A's choice. The FE gate is a 95% one-sided upper bound on the paired FE_X(t) − FE_B(t) of at most **0.02**.

## 4. Inference and family-wise error control
**Four primary tests, Bonferroni-controlled:** each one-sided at α = 0.0125 (family-wise rate ≤ 0.05).
- **T1:** Δ_C < 0.
- **T2:** Ḡ_C(10) > 0.
- **T3:** Ḡ_C(20) < 0.
- **T4:** M20 > 0.

**Each test needs both of the following to pass (conjunctive):**
- **Bootstrap:** stratified by family (200 groups resampled within each family), with **one shared index matrix** across all checkpoints and arms. 10,000 replicates; seed SeedSequence(20261219).spawn(1). One-sided percentile bound at 0.0125 / 0.9875.
- **Permutation control:**
  - T1: within-group **checkpoint-label sign flips** of the paired difference G_C(20) − G_C(10).
  - T2–T4: within-group **arm-label sign flips** of the paired difference.
  - 10,000 flips; seed SeedSequence(20261220).spawn(1); one-sided p ≤ 0.0125.

**Coverage is approximate**: percentile bootstrap and Monte-Carlo permutation p-values. Descriptive checkpoints, families and H1 are **unadjusted and exploratory**.

## 5. Mechanical decision (confirmation set)
These run only after the controls in §6 pass, and the first matching outcome applies.
1. **CROSSOVER CONFIRMED:** T1, T2 and T3 all pass, **and** the FE gate holds for C at t = 10.
2. **ATTENUATION CONFIRMED (no reversal):** T1 and T2 pass and T3 fails, **and** the FE gate holds for C at t = 10.
3. **DECLINE FALSIFIED:** the two-sided 95% bootstrap CI of Δ_C has its lower bound > −0.10 pp, which rules out a practically meaningful decline.
4. **INCONCLUSIVE:** anything else.

**Mechanism attribution at t = 20** (reported with any CONFIRMED outcome):
- **Fixed-weight mismatch:** T4 passes, **and** Ḡ_D(20) has a two-sided 95% CI lower bound ≥ −0.10 pp. The right weight removes the loss.
- **Ranking degradation:** T4 fails, **and** Ḡ_D(20) has a 95% CI upper bound < 0, with w_20 ≠ ∞. Trajectory terms hurt at every finite weight.
- **Information loss:** the calibrated w_20 = ∞ (D reverts to B). Trajectory adds nothing usable at t = 20.
- **Unattributed:** otherwise.

## 6. Controls and diagnostics (evaluated before §5)
**N1-30 is deterministic.** At every checkpoint ≤ 30, B, C and D must each retain exactly ids 0–19, with gain exactly 0. Failure means **INVALID_PIPELINE** and a halt: no reruns and no §5 outcome.

**N2-30 is statistical**, at t = 10 and t = 20, with Bonferroni across 2 checkpoints × 4 checks (α = 0.05/8 each):
- the Ḡ_C CI covers 0;
- the Ḡ_D CI covers 0;
- the FE_B Wilson interval contains 0.80;
- the FE_C Wilson interval contains 0.80.

Failure means **CONTROL_REJECTED**: §5 is reported descriptively only, with no rerun.

**Diagnostics** (reported per family and checkpoint, with no gates):
- the count of clipped values (v at 0 or 1), noting whether any fall inside the prefix;
- the number of distinct values and tied pairs in V, S, P and D;
- C and D score SD and the number of distinct scores;
- **retention-boundary ties**: the 20th and 21st scores equal, so the lowest-id rule decides membership. Their count and share must be reported. If they affect more than 5% of groups at a primary checkpoint, a flag `TIE_SENSITIVE` is attached to that checkpoint's results.

## 7. Transfer (H1, frozen weights, exploratory)
- The same statistics as §3, with unadjusted intervals.
- **Transfer agreement:** the sign of Δ_C in H1 matches the confirmation result, and C's FE gate holds in H1. Reported as AGREES, DISAGREES or UNRESOLVED; it does not affect §5.

## 8. Overhead accounting (reported separately)
- Generation time.
- C-score and D-score time per checkpoint: `perf_counter` and `process_time`, timed around scoring alone, after the prefix copy.
- Calibration time (development only).
- Evaluation and bookkeeping time (bootstrap and permutation).
- Epoch budgets per checkpoint (identical across B, C and D).

## 9. Resources and stages
- **Size:** about 2,100 groups × 7 checkpoints × 100 configurations. Expected under 60 s on CPU, NumPy only.
- **Stages, each separately authorized:**
  - **I1:** implementation and fixture tests, with fixture prefix `AR2FIX`.
  - **CAL:** the development calibration run, which commits the weight table.
  - **E1:** one confirmation, control and held-out run; hashed, no reruns, guarded by a single-execution marker.
- **Freeze:** the founder adopts this file by its SHA-256.
