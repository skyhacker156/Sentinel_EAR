# AR-MINI-001-A — Synthetic feasibility protocol: early trajectory selection (Claude)

Sentinel Labs / Subutai / AR-MINI-001-A · 18 December 2026. **Design only (frozen candidate).**
- AR-001-B-C1 (`908143d`) and its licensing HOLD are preserved. No external data.
- **No external generalization or novelty claims.** Results describe these generators only.
- Activation NONE.

## 1. Arms (imported unchanged from AR-001-B-C1 §3; not tuned here)
- **Shared settings:** groups of 100 configurations, 50 epochs, retain 20, cutoff **t = 10** (primary) and t = 20 (descriptive).
- **A:** the configuration with the highest v_50.
- **B:** retain the top 20 by v_t.
- **C:** retain the 20 lowest of `3·R(V) + R(S) + R(P) + R(D)`, using doubled midranks and window w = 5. Ties go to the lowest id.
- **Final choice in B and C:** the highest v_50 among the retained configurations.
- **Matched cost:** B = C = 100·t + 20·(50 − t) epochs, so 1,800 at t = 10, against 5,000 for A.

## 2. Anti-circularity rules
1. The C score was frozen in AR-001-B-C1 **before** these generators were written.
2. No generator parameter is defined through, or selected by, stability, persistence or rank displacement.
3. Every family is specified from a physical-style latent model, written down before any run:
   - asymptote a;
   - time constant τ;
   - plateau, reversal and delay events;
   - noise σ.
4. Families are chosen so that trajectory information could **help or hurt**. For example, plateaus lower persistence in configurations that eventually win, and noise lowers stability without being informative.
5. The generator constants below are fixed. **No reruns with changed constants.** Any change is a new protocol version.

## 3. Generator (epochs e = 1…50; validation v_e; latent clean curve m_e)
**Base:** m_e = a − (a − 0.10)·exp(−e/τ), with a ~ U(0.70, 0.90) and τ ~ LogU(2, 20).
**Validation value:** v_e = clip(m_e + ε_e, 0, 1), with ε iid N(0, σ²).

| Family | Definition (applies to each configuration independently) | σ |
|---|---|---|
| F1 smooth | Base. | 0.002 |
| F2 temporary plateau | With probability 0.5: m stays flat at m_p for e ∈ [p, p + L), with p ~ U{4..12} and L ~ U{5..15}. After the plateau the curve resumes the base path shifted by L epochs (m_e = base(e − L)). | 0.002 |
| F3 late reversal | With probability 0.3: from epoch r ~ U{15..35}, m declines linearly by d ~ U(0.02, 0.10) over 10 epochs, then holds. | 0.002 |
| F4 delayed improvement | With probability 0.3: τ ~ LogU(20, 60) and a ← a + U(0.02, 0.08) (late bloomers). | 0.002 |
| F5 noisy convergence | Base. | 0.020 |
| N1 identical prefix (negative control) | v_1…v_10 equal one common shared curve for every configuration in the group; afterwards, independent base curves with continuity enforced by an additive offset. | 0 before t, 0.002 after |
| N2 uninformative prefix (negative control) | v_1…v_10 = common curve + iid N(0, 0.01²); v_11…v_50 from independent base curves; the final value is independent of the prefix by construction. | 0.002 after |

**Test value:** test_i = m_50,i + η_i, with η iid N(0, 0.005²) and a stream independent of ε. Selection never sees the test value.

## 4. Seeds, concealment and replication
- **Seeds:** family k, group g (g = 1…200) uses a seed made of the first 8 bytes of SHA-256(`ARMINI|{k}|{g}`) for NumPy PCG64, with separate child streams (SeedSequence.spawn) for the latent parameters, ε and η. **200 independent groups per family.**
- **Concealment:**
  - the generator writes full arrays;
  - the ranker receives a **copy** of v_1…v_t and the ids only, and returns a retention list;
  - that list is hashed before the evaluator reads v_{>t} or the test values;
  - a unit test asserts that the ranker has no reference to the full arrays.

## 5. Outcomes per family (t = 10 primary)
- **Gain** g = test(C_choice) − test(B_choice) per group, in percentage points.
- **Regret** R_arm = test(A_choice) − test(arm_choice), reported for B and C.
- **False exclusion (FE):** A's choice is not retained. Rates for B and C, plus the paired difference.
- **Overhead:** epochs (B = C by construction), and CPU seconds for the C-score computation alone, measured with `time.perf_counter`.
- **Inference:** groups are independent by construction. The mean gain gets a 95% CI by group bootstrap: 10,000 replicates, PCG64 seed 20261218, linear percentiles. FE rates get Wilson 95% intervals.

## 6. Mechanical classification per family (applied to F1–F5)
- **IMPROVES:** CI lower bound > 0, **and** the paired FE difference (C − B) has a 95% upper bound ≤ 0.02.
- **DEGRADES:** CI upper bound < 0, **or** the paired FE difference has a 95% lower bound > 0.02.
- **CANNOT IMPROVE (equivalent):** CI entirely within ±0.10 pp.
- **UNRESOLVED:** otherwise.

**Negative-control validity (required before any family result is reported):**
- **N1:** every group must have identical B and C retention sets (all ranks tied, so ties go to the lowest id) and gain exactly 0. Anything else means **INVALID_PIPELINE**.
- **N2:** the gain's CI must include 0, and both arms' FE rates must be consistent with random retention: each rate's Wilson interval must contain 0.80, which is 1 − 20/100. Otherwise the result is **INVALID_PIPELINE**.

If either control fails, nothing from F1–F5 is reported as a finding.

## 7. Resources and execution
- **Size:** 7 families × 200 groups × 100 configurations × 50 epochs = 7 million values; NumPy only.
- **Expected runtime:** about 10–30 s on an ordinary CPU, excluding the bootstrap; the bootstrap adds under 10 s. Target is under 60 s; if exceeded, report it and do not change the design.
- **Freeze:** the founder adopts this file by its SHA-256.
- **Stages, each separately authorized:**
  - **I1:** implementation plus tests.
  - **E1:** one run with a hashed result and no reruns.
