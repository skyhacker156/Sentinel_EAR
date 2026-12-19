# AR-MINI-001-A-C1 — Corrected synthetic feasibility protocol (Claude)

Sentinel Labs / Subutai / AR-MINI-001-A-C1 · 19 December 2026. **Documentary correction of `89ce951d6d0e500cd80482124e941d4c41aca6a1`; it supersedes AR-MINI-001-A.**
- No implementation or execution.
- Preserved unchanged: AR-001-B-C1 (`908143d`) and its licensing HOLD; all generator constants, scoring weights, sample sizes (200 groups × 100 configurations × 50 epochs) and the computational ceiling (under 60 s).
- No external-generalization or novelty claims. Activation NONE.

## 1. Arms (unchanged, from AR-001-B-C1 §3)
- **A:** the highest v_50.
- **B:** the top 20 by v_t.
- **C:** the 20 lowest of `3·R(V) + R(S) + R(P) + R(D)`, using doubled midranks and w = 5.
- **Ties:** the lowest configuration id, everywhere.
- **Final choice in B and C:** the highest v_50 among the retained configurations.
- **Cutoff:** **t = 10 primary; t = 20 descriptive only.**
- **Matched cost:** B = C = 1,800 epochs at t = 10.

## 2. Anti-circularity (unchanged)
- The C score was frozen before the generators.
- No generator parameter is defined through, or selected by, S, P or D.
- Constants are fixed, and any change is a new version.

## 3. Generator — exact formulas (constants unchanged)
**Notation.** Epochs e = 1…50. Configurations i = 0…99. LogU(lo, hi) = exp(U(ln lo, ln hi)).
**Base curve:** base_i(e) = a_i − (a_i − 0.10)·exp(−e/τ_i), with a_i ~ U(0.70, 0.90) and τ_i ~ LogU(2, 20).
**Validation value:** v_{i,e} = clip(m_{i,e} + ε_{i,e}, 0, 1), with ε ~ N(0, σ²).
**Test value:** test_i = m_{i,50} + η_i, with η ~ N(0, 0.005²).

| Family | Latent curve m_{i,e} | σ |
|---|---|---|
| F1 | base_i(e) | 0.002 |
| F2 | Flag f_i = 1 with probability 0.5; p_i ~ U{4..12}, L_i ~ U{5..15}. If f_i = 1: base_i(e) for e < p; base_i(p) for p ≤ e < p + L; base_i(e − L) for e ≥ p + L. Otherwise base_i(e). | 0.002 |
| F3 | Flag with probability 0.3; r_i ~ U{15..35}, d_i ~ U(0.02, 0.10). If flagged: base_i(e) for e < r; base_i(e) − d·(e − r + 1)/10 for r ≤ e < r + 10; base_i(e) − d for e ≥ r + 10. The decrement d is held relative to the base path. | 0.002 |
| F4 | Flag with probability 0.3. If flagged, τ_i ← LogU(20, 60) and a_i ← a_i + U(0.02, 0.08), then base. | 0.002 |
| F5 | base_i(e) | 0.020 |
| N1 | **Common curve** c(e) = a_c − (a_c − 0.10)·exp(−e/τ_c), with a_c ~ U(0.70, 0.90) and τ_c ~ LogU(2, 20) drawn once per group. For e ≤ 10: m_{i,e} = c(e) and **ε = 0 exactly**, so the prefix is identical across i. For e > 10: m_{i,e} = c(10) + base_i(e) − base_i(10), with ε ~ N(0, 0.002²). | 0 / 0.002 |
| N2 | Same common curve. For e ≤ 10: v_{i,e} = clip(c(e) + ξ_{i,e}, 0, 1), with ξ ~ N(0, 0.01²); no other noise. For e > 10: m_{i,e} = c(10) + base_i(e) − base_i(10), with ε ~ N(0, 0.002²). The final value is independent of ξ by construction. | 0.01 prefix / 0.002 |

**Seeds and streams.**
- **Seed integer:** `int.from_bytes(hashlib.sha256(f"ARMINI|{k}|{g}".encode("utf-8")).digest()[:8], "big")`. Here k is the literal label `F1`…`F5`, `N1` or `N2`, and g is the decimal group number 1…200.
- **Streams:** `np.random.SeedSequence(seed).spawn(4)` gives child streams, each wrapped as `Generator(PCG64(child))`:
  - **[0] latent:** draws in exactly this order, each a vector of size 100, **always drawn whatever the family** so that streams stay aligned. Calls are `uniform(lo, hi, 100)`, `integers(lo, hi, 100, endpoint=True)` and `random(100)`, with flag = `random(100) < prob`:
    1. a, then lnτ;
    2. F2: flag, p, L;
    3. F3: flag, r, d;
    4. F4: flag, lnτ′, Δa.
  - **[1] common curve:** a_c, then lnτ_c (scalars).
  - **[2] validation noise:** `normal(0, 1, (100, 50))` scaled by σ, and for N2 by 0.01 on columns 1–10.
  - **[3] test noise:** `normal(0, 0.005, 100)`.

## 4. Concealment (unchanged)
- The ranker receives only a copy of v_{·,1..t} and the ids.
- Its retention list is hashed before the evaluator reads v_{>t} or any test value.
- A unit test asserts that the ranker cannot reach the full arrays.

## 5. Outcomes and intervals (t = 10)
**Per group g:**
- gain G_g = test(C_choice) − test(B_choice), in percentage points;
- regret R_arm = test(A_choice) − test(arm_choice);
- false-exclusion indicators b_g and c_g (A's choice not retained by B, by C);
- paired difference Δ_g = c_g − b_g.

**Bootstrap (per family).** Index matrix: `np.random.SeedSequence(20261218).spawn(7)`, children in the order F1, F2, F3, F4, F5, N1, N2. Each family uses `Generator(PCG64(child)).integers(0, 200, (10000, 200))`. The **same** index matrix gives:
- mean G: two-sided 95% linear-percentile CI (0.025 and 0.975);
- mean Δ (the **paired FE CI**): two-sided 95% linear-percentile CI (0.025 and 0.975).

**Single-arm FE rates:** Wilson score intervals on the counts out of 200.

**Overhead:** epochs (B = C), and `time.perf_counter` CPU seconds for the C score alone.

## 6. Negative controls (t = 10 only; t = 20 is not used for validity)
**N1 is deterministic.**
- **Requirement:** in every one of the 200 groups, B's and C's retention sets are identical (ids 0–19 by tie-breaking) and G_g = 0 exactly.
- **On failure: `INVALID_PIPELINE`.**
  - This is a code or specification defect, not chance.
  - The run halts, and no F1–F5 verdict is issued.
  - **No rerun.** A fix is a new version that needs a new authorization.

**N2 is statistical, with a joint error control.** Three tests:
1. the G mean CI covers 0;
2. B's FE count is consistent with 0.80;
3. C's FE count is consistent with 0.80.

**Bonferroni** across the three: each uses a two-sided **98.33%** interval (bootstrap percentiles 0.00833 and 0.99167 for 1; Wilson at α = 0.0167 for 2 and 3). The family-wise false-rejection rate under a valid pipeline is therefore at most 0.05.

**On rejection: `NEGATIVE_CONTROL_REJECTED`.**
- F1–F5 verdicts are still computed but reported as **descriptive only, flagged**.
- No rerun and no reseeding.
- The flag cannot be cleared within this version.

## 7. Family verdicts (F1–F5, t = 10): mutually exclusive, evaluated in this order; the first match applies
1. **DEGRADES:** the G CI upper bound < 0, **or** the Δ CI lower bound > 0.02.
2. **IMPROVES:** the G CI lower bound > 0 **and** the Δ CI upper bound ≤ 0.02.
3. **PRACTICALLY EQUIVALENT:** the G CI lies within [−0.10, +0.10] pp **and** the Δ CI lies within [−0.02, +0.02].
4. **UNRESOLVED:** otherwise.

**How to read the verdicts.**
- IMPROVES with a point gain below 0.10 pp is still IMPROVES, but is annotated *"below practical tolerance"*.
- The verdicts describe where trajectory information improves, degrades or cannot be shown to differ from current ranking, **for these generators only**.

## 8. Multiplicity
- **Cross-family inference is exploratory.** The five F verdicts each use nominal 95% intervals, with **no multiplicity adjustment**. Up to about 5 × 0.05 expected false verdicts is accepted and disclosed.
- No aggregate claim is made across families.
- Only the N2 validity test is error-controlled (§6).
- t = 20 results are descriptive, receive no verdicts and cannot change any t = 10 verdict.

## 9. Resources and stages
- **Size and time:** 7 families × 200 × 100 × 50 = 7 million values, NumPy only. Target under 60 s on an ordinary CPU; if exceeded, report it and leave the design unchanged.
- **Stages, each separately authorized:**
  - **I1:** implementation plus tests, including stream-alignment and formula unit tests.
  - **E1:** one run with a hashed result and no reruns.
- **Freeze:** the founder adopts this file by its SHA-256.
