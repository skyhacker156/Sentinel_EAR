# AR-MINI-002-B-C2 — Amended prospective crossover protocol (Claude, amendment candidate)

Sentinel Labs / Subutai / AR-MINI-002-I1-C3 · 21 December 2026.
- **Amends** AR-MINI-002-B-C1 (`566e725d6bf4c3f8d4e3b4b3c8b74f95f090988c`, SHA-256 `5397c223b87e8bbec2d9e76ae093aabd85f5b3d905a7fda1174268c1ade49431`) under the founder ruling AMEND FIRST.
- **Scope:** adds §9, terminal execution records. §§1–8 below are byte-identical to B-C1, and §9 governs only what is recorded when execution fails.
- **Unchanged:** scientific definitions, generators, seeds, thresholds, statistical methods, scoring rules and decision precedence.
- No calibration or experimental stage had been run when this amendment was written. AR-MINI-001-E1 is unchanged.
- Synthetic only. Holds preserved. Activation NONE.

## 1. Arms (unchanged)
**Shared settings:** 100 configurations per group, 50 epochs, retain 20, window w = 5, doubled midranks, ties broken by the lowest id.

**Arms:**
- **A:** the highest v_50.
- **B:** the top 20 by v_t.
- **C:** score = `3·R(V) + R(S) + R(P) + R(D)`.
- **D:** score = `w_t·R(V) + R(S) + R(P) + R(D)`, with w_t from {1, 2, 3, 4, 6, 9, 15, ∞}.
  - Selection: the w maximizing development mean[test(D) − test(B)], pooled equally across F1–F5. Ties go to the larger w.
  - **Exact structural identities:** w = ∞ means D ≡ B, and w = 3 means D ≡ C. Contrasts that are zero by identity are exact and are **not evidence**.

**Final choice:** the highest v_50 among the retained configurations. Ties go to the lowest id, except in N2-30 (§6).

**Matched cost:** 100·t + 20·(50 − t) epochs.

## 2. Generators and seeds (constants unchanged; frozen details made explicit)
**F1–F5:** as in AR-MINI-001-A-C1 §3.

**H1** (held out; frozen as specified below):
- **Latent stream:** `uniform(0.70, 0.90, 100)` gives a; lnτ ~ `uniform(ln 1, ln 10, 100)`; β ~ `uniform(0.5, 1.5, 100)`; s ~ `uniform(0, 0.04, 100)`, in this order.
- **Curve:** m_e = a − (a − 0.10)(1 + e/τ)^(−β), plus 1[e ≥ 25]·s·(1 − exp(−(e − 24)/3)).
- **Validation:** v_e = clip(m_e + σ_e·z_e, 0, 1), with σ_e = 0.002 + 0.01·exp(−e/8) and z from stream [2] as `normal(0, 1, (100, 50))`.
- **Test:** m_50 + η, with η from stream [3] as `normal(0, 0.005, 100)`. Gains are reported in percentage points (×100).

**N1-30 and N2-30 controls:**
- **Common curve:** c(e) from stream [1], exactly as in the earlier N1/N2.
- **N1-30:** v_e = clip(c(e), 0, 1) for e ≤ 30, with no noise.
- **N2-30:** v_e = clip(c(e) + 0.01·z_e, 0, 1) for e ≤ 30.
- **Both, for e > 30:** m_e = c(30) + base_i(e) − base_i(30), and v = clip(m + 0.002·z, 0, 1).
- **Test value:** m_50 + η.

**Seeds and streams:**
- **Seed integer:** first 8 bytes of SHA-256(`{P}|{family}|{g}`), read big-endian.
- **Streams:** `SeedSequence(seed).spawn(5)`. Children 0–3 keep the existing roles. Child 4 is used **only** in N2-30, for the final-tie order: `permutation(100)`.
- **Disjoint prefixes:** `AR2DEV` (5 × 100), `AR2CONF` (5 × 200), `AR2HOLD` (H1 × 200), `AR2CTRL` (N1-30 and N2-30 × 200), `AR2FIX` (tests only).
- **Groups:** independent by seed construction. Every group is evaluated at all checkpoints {6, 10, 12, 15, 18, 20, 30}; primary checkpoints are 10 and 20.

## 3. Estimands (confirmation set, F1–F5, equal family weight)
**Per-group gains:** G_X(t) = test(X_t) − test(B_t), in percentage points.

**Primary quantities:**
- Δ_C = mean[G_C(20) − G_C(10)];
- Ḡ_C(10) and Ḡ_C(20);
- M20 = mean[G_D(20) − G_C(20)].

**False exclusion (FE):** FE_X(t) is the share of groups in which X drops A's choice. FE differences are paired and expressed as fractions.

## 4. Inference (finding 1)
**Paired stratified percentile bootstrap** (approximate coverage):
- **Indices:** `Generator(PCG64(SeedSequence(20261219).spawn(1)[0])).integers(0, 200, (10000, 5, 200))`, indexed [replicate, family in the order F1…F5, group].
- **Reuse:** each draw is used across all arms, checkpoints and FE quantities.
- **Pooling:** family means are averaged equally.
- **Quantiles:** linear (NumPy default).

**Four primary tests**, Bonferroni-controlled with nominal 5% family-wise error. No independence is assumed, and finite-sample coverage is **not** guaranteed.
- **T1:** Δ_C, upper 0.9875 quantile < 0.
- **T2:** Ḡ_C(10), lower 0.0125 quantile > 0.
- **T3:** Ḡ_C(20), upper 0.9875 quantile < 0.
- **T4:** M20, lower 0.0125 quantile > 0.

**Not used:** sign-flip and permutation requirements are removed.

**Degenerate intervals:** an unexplained degenerate interval (all replicates equal) makes that test **UNRESOLVED**. Structural identities (§1) are treated as exact.

## 5. Decisions (finding 3)
These run after the controls in §6 have passed, and the first match applies.
1. **CROSSOVER CONFIRMED:** T1 + T2 + T3, **and** the C10 FE gate passes.
2. **DECLINE CONFIRMED, REVERSAL UNRESOLVED:** T1 + T2 and **not** T3, **and** the C10 FE gate passes.
3. **INCONCLUSIVE:** anything else. If T1 + T2 hold but the gate fails, the outcome is reported as *"INCONCLUSIVE — FE gate blocked"*.

**No absence-of-reversal claim.** The protocol makes no claim that a reversal is absent.

**Descriptive flag `SMALL_CHANGE_MARGIN`:** set when the two-sided 95% lower bound of Δ_C is above −0.10 pp. **It is not a falsification**, because a small genuine decline can still meet it.

**C10 FE gate.** This is a marginal risk bound, outside the four-test family:
- **Gate:** the 0.95 quantile of the bootstrap mean of [FE_C(10) − FE_B(10)] must be **≤ 0.02** (inclusive).
- **Reporting:** absolute FE rates, the observed difference, and whether a failure is an **observed breach** (point estimate > 0.02) or an **uncertain bound** (point ≤ 0.02 < upper bound).
- **Scope:** it qualifies the early selection claim only. It does not imply absolute protection or late-stage safety.
- **D at t = 20:** any claim that D is acceptable at t = 20 needs its own gate, FE_D(20) − FE_B(20), 0.95 quantile ≤ 0.02.

**Selected-rule interpretation** (exploratory; conditional on the sealed choice w_20; finding 2). The first matching case applies.
1. **w_20 = ∞:** reported as *"baseline selected on development"*. T4 is not interpreted, since M20 ≡ −Ḡ_C(20). No information-loss claim is made.
2. **w_20 = 3:** D ≡ C, so T4 is structurally zero and not interpreted.
3. **Otherwise:**
   - T4 passing means *"the selected weight w_20 outperforms C at t = 20"*.
   - Separately, Ḡ_D(20) is reported with a two-sided 95% interval:
     - a lower bound ≥ −0.10 pp means *"the selected rule is non-inferior to B within 0.10 pp"*;
     - an upper bound < 0 means *"the selected rule underperforms B"*.
   - These statements may coexist.
   - A T4 failure supports no claim.

**Exploratory, not claims:** the non-primary checkpoints, the mechanism diagnostics and H1.

## 6. Controls and ties (finding 4)
**N1-30 is deterministic** and runs first.
- **Requirement:** at all seven checkpoints, B, C and D each retain exactly ids 0–19, with gain exactly 0. Common clipping preserves the identity.
- **On failure:** **INVALID_PIPELINE** and a halt, with no rerun.

**N2-30 repair (control only).** Final validation ties, among A's choice and every restricted final choice, are broken by the group's child-4 random permutation order. Everything else, including retention ties, uses the lowest id.

**Justification of the 0.80 null:** conditional on the common curve, the prefix noise and the iid continuation are independent. Future final rankings are therefore exchangeable across ids, and random final-tie order makes A's winner uniform and independent of any fixed retained set of 20. So FE = 0.80 and the expected gain is 0.

**N2-30 checks at t = 10 and t = 20 (8 checks):**
- **Gains for C and D:** each must have a 99.375% interval covering 0. The interval comes from a separate paired group bootstrap: `PCG64(SeedSequence(20261221).spawn(1)[0]).integers(0, 200, (10000, 200))`, with two-sided quantiles 0.003125 and 0.996875.
- **FE for B and C:** an **exact two-sided binomial test** against p = 0.80 (minimum-likelihood method) must not reject at α = 0.00625 per check.

**How N2 failures are handled:**
- Bonferroni across the 8 checks tolerates dependence; the percentile intervals remain approximate.
- If w_t = ∞, D's gain is structurally zero: the check is recorded as passing by identity and is **not** evidence.
- **On failure:** **CONTROL_REJECTED**. §5 is reported descriptively only, with no rerun.

**Tie diagnostics** (per arm, family and checkpoint):
- retention-boundary ties (20th and 21st scores equal);
- final-choice boundary ties (equal v_50 at the top);
- clipped values, inside and outside the prefix;
- distinct values in V, S, P and D;
- score SD and the number of distinct scores.

If retention-boundary ties occur in more than 5% of groups at a primary checkpoint, the flag `TIE_SENSITIVE` is set. This is a diagnostic only, not a correction.

## 7. H1 transfer (finding 5)
- **Prerequisite:** H1 is evaluated only if §5 returned outcome 1 or 2 and the controls passed. Otherwise the result is **UNRESOLVED**.
- **Statistics:** a paired two-sided 95% bootstrap on H1's Δ_C, using `PCG64(SeedSequence(20261222).spawn(1)[0]).integers(0, 200, (10000, 200))`, plus H1's C10 FE gate (0.95 quantile ≤ 0.02).
- **Classification:**
  - **AGREES:** upper bound < 0 **and** the gate passes;
  - **DISAGREES:** lower bound > 0;
  - **UNRESOLVED:** otherwise.
- **Reporting:** FE failures are reported separately.
- **Scope:** direction of decline only, not replication of both checkpoint signs.

## 8. Isolation and stages (finding 6)
**Frozen before CAL:** the protocol, generators, scoring, calibration arithmetic and tie order.

**CAL stage.**
- **Inputs:** `AR2DEV` seeds only, plus the code and protocol hashes.
- **Output:** a seal file containing the 7 weights, the code SHA, the protocol SHA and a development manifest (the hash of the group-level development records).
- **Sealing:**
  - the seal digest is **committed to Git and recorded by the founder before any E1 seed is derived**;
  - CAL reserves its own single-use marker;
  - **recalibration is prohibited**.

**E1 stage.** It runs these steps in order:
1. Verify the externally committed CAL digest; refuse if it is missing or changed.
2. Reserve the durable single-use marker before generating anything.
3. Run N1-30 first.
4. For each group, seal every arm's retention lists at every checkpoint, each computed from an independent prefix copy, **before** reading final or test values.
5. Write and hash the confirmation decisions **before** generating H1.
6. Then evaluate H1.

**Prohibited:** tuning, substitutions and reruns.

**Overhead** is reported separately: generation; C and D scoring per checkpoint (`perf_counter` and `process_time`, timed around scoring alone); calibration; and bootstrap and evaluation bookkeeping.

**Resources:** unchanged, under 60 s on CPU.

**Stages, each separately authorized:** I1 (fixture tests, `AR2FIX`), then CAL, then E1.

**Freeze:** the founder adopts this file by its SHA-256.

## 9. Terminal execution records (amendment)
**Purpose.** A run that has reserved its single-use marker and then fails must leave evidence of the failure. An execution failure is a fact about the run, not about the hypothesis.

**Status `EXECUTION_FAILURE`.** It applies when CAL or E1 raises a catchable error after its marker is reserved, including an operator interrupt (Ctrl-C).
- It is **not** a scientific outcome. It must not be reported as INCONCLUSIVE, CONTROL_REJECTED, UNRESOLVED or any other §5–§7 result, and it supports no claim.
- The one exception is the N1-30 stage. An ordinary error there stays **INVALID_PIPELINE** (§6), with the error recorded in its detail. That is also not a scientific outcome. An operator interrupt during N1-30 is an `EXECUTION_FAILURE`.

**Completion.** A stage is complete once its last result is published. A later error, such as losing the console, is not an execution failure.

**Record.** `AR2_TERMINAL_ERROR.json` and its SHA-256 sidecar, in the run's output directory. It holds:
- the stage, phase, error type, message and code location;
- the protocol, code and (for E1) calibration seal hashes;
- the marker name;
- every result file already published, with its hash and whether its sidecar matches.

Partial scientific values from the failed step are not recorded.

**Fallback.** If the output directory was not created or cannot be written, the record goes beside the marker. If that also fails, the record and its digest are printed.

**Publication of results.** A result file appears under its final name only after its content and sidecar have been completely written. A sidecar without its result file is not a result.

**Earlier results stand.** A failure never alters or removes a result already published.
- If E1 fails after the confirmation file is sealed, that confirmation decision stands as sealed. H1 transfer is then reported as *"NOT AVAILABLE — EXECUTION_FAILURE"*, which is distinct from UNRESOLVED.
- If CAL fails, no seal is published, so there is no calibration and E1 cannot run.

**No retries.** The marker is kept in every case. The failed stage is not rerun, resumed or replaced. Marker identity stays bound to the B-C1 protocol hash, so this amendment opens no new execution allowance.

**Limits.** No record is guaranteed after:
- power loss, operating-system crash or hardware failure;
- forced termination (`kill -9`, Task Manager, closing the console, the out-of-memory killer) or an interpreter crash;
- failure of every storage location while standard output is also unavailable;
- a second interrupt while the record is being written, or an interrupt in the instant between creating the marker and entering protected execution.

In these cases, a reserved marker with neither a complete result nor a terminal record is itself treated as `EXECUTION_FAILURE` with unknown cause. The no-retry rule still applies. If power is lost, storage may also lose recently written files, including the marker. The founder's no-rerun commitment then governs.
