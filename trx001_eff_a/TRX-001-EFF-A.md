# TRX-001-EFF-A: computational efficiency assessment | Verdict: ADMIT (one bounded benchmark, EFF-B1)

Claude, 2026-12-14. Founder-direct dispatch "SUBUTAI — TRX-001-EFF-A". Documentary and mathematical assessment only. No V1, no production modification, no acquisition, no financial execution. HFX-001 STOP preserved. Activation NONE.

**Compute used:** one toy script (`dual_check.py`) on synthetic 6,000 × 34 problems in the locked versions (NumPy 2.3.5, SciPy 1.17.0). Its output is in `dual_check_output.txt`. It is a mathematical sanity check, not a benchmark, and it certifies nothing about full-size performance.

## 0. Inputs checked

- **V0 @ e5708424128d6b20f055a14c396bb9d7061d9f17** (`codex/trx-001-v0`): `sha256sum -c SHA256SUMS` passes for all 9 files.
- **Facts taken from V0's published JSON, README and v0.py:**
  - fit = `linprog(method="highs")`, default options, on the primal: [X, I, −I], 59,840 equality rows × 119,965 variables, 2,319,819 non-zeros;
  - 81,691 iterations (a simplex-scale count);
  - fits of 470.1 s and 466.9 s; peak 0.718 GB;
  - byte-identical predictions across the two runs;
  - thread variables pinned to 1.
- **Freeze record** (FREEZE.md in V0): seed 987431620 is reserved for V0 alone and is "excluded from every evaluation and future experiment". **Any efficiency benchmark therefore needs a new dedicated seed and cannot reuse the V0 world or byte-compare to V0's predictions.**

## 1. Central finding: the median-regression solution is not unique in this design

FC §8.5 defines out-of-fold predictions as "X_test β, as produced by this exact formulation and environment." That pin is load-bearing. The toy check shows two things:

1. **Same optimum, different coefficients.** The primal formulation (frozen) and the dual formulation reach the **same training objective to the last printed digit**. Yet their coefficient vectors differ by up to 0.166, and test predictions by up to 0.20 min.
2. **The difference is genuine non-uniqueness, not tolerance.** The midpoint of the two coefficient vectors has exactly the same objective (`rel_gap_mid = 0`). The optimal set is a face, not a point.

This happens even with continuous noise. With integer covariates and indicator columns, the subgradient sums Σ sign(rᵢ)xᵢ take discrete values, so the optimality condition holds with equality with positive probability (Koenker and Bassett 1978's characterization; cited from memory). The TRX design has exactly this structure: integer B, R, A and D, the C1_thin indicator, fixed-effect indicators, and integer DEP_DELAY.

**Consequences:**
- Any change to the formulation, solver algorithm, options or warm start can move out-of-fold predictions **within the optimal set**. That changes MAE and Δ even though the estimator class is unchanged. Every such change is a **formal amendment**, not an implementation detail.
- On the toy, test-MAE differences between optimal solutions were 2e-5 to 8e-4 min. That is about 1/600 of δ = 0.5 or less, and it suggests non-uniqueness is practically immaterial for the labels. It does not show it. Full-size materiality must be measured (§6, criterion E5).

## 2. Assessment of the six levers

| # | Lever | Mathematics and expected effect | Estimand and controls | Freeze status |
|---|---|---|---|---|
| 1 | **Dual LAD** | The primal min ‖y − Xβ‖₁ has dual max yᵀd s.t. Xᵀd = 0, −1 ≤ d ≤ 1. The simplex basis shrinks from 59,840 to 285. Variables halve (59,840 bounded) and non-zeros fall to about 2.20M, with no identity blocks. β is recovered as **−(equality marginals)** in SciPy's convention, verified on the toy by the recomputed objective matching exactly. Toy: dual simplex took 70–84 iterations against ~6,050, and was 15–20× faster. | Same estimator class and same optimal value. The selected optimal point may differ (§1). | **Amendment** |
| 2 | Other exact sparse LPs | (a) The bounded-variable dual above is the compact exact form. (b) Merging duplicate rows is exact only for identical x, which is rare because H is continuous: negligible. (c) Presolve variants are solver options. Nothing beats (a). | Same as 1 | Amendment if adopted |
| 3 | **HiGHS algorithm** | The default `highs` picked simplex on the primal in V0. On the dual: `highs-ds` (dual simplex) or `highs-ipm` (interior point; crossover returns a basic solution). Interior-point methods suit large n with modest p (Portnoy and Koenker 1997, below). Each iteration needs a p × p = 285² system: trivial. Toy: 15–16 iterations. | Same as 1. Interior point without crossover tends toward an interior point of the optimal face, which is not canonical at tolerance: **not recommended**. | **Amendment** |
| 4 | **Independent parallel execution** | The 1,816 fits are independent. With thread variables at 1, each fit is deterministic whatever the scheduling. Memory is ~0.72 GB per worker (V0). On the 10.45 GB V0 host, ≤ 8 workers with a ≥ 2 GB system reserve and per-worker address-space guards. Speedup ≈ min(cores, 8). The V0 core count is unreported and must be recorded. | Unchanged: identical fits, results assembled in canonical order | **Compatible** (orchestration only) |
| 5 | **Safe reuse** | (a) Build one column superset per (world, host, fold) and slice per model. Knots, scaling and zero-variance drops are per-column training-fold quantities, identical across models. Saves only build time (~10 s per host build), so it is minor. It must be byte-verified against per-model builds on one case. (b) Warm-starting M4 from M3's basis is valid in the primal (M3's optimum is feasible for M4) but changes the vertex selected and couples models: **not recommended**. (c) The bootstrap already reuses fixed errors. | (a) Unchanged. (b) Changes selection. | (a) **Compatible**; (b) amendment, rejected |
| 6 | **Redundant fitting** | Plan: SV5–6 1,440 + SV7 160 + SV10 216 = 1,816. (a) SV10's first run can be one of the gate worlds, extended to all 27 fits per fold: saves 36 fits (~2%) if that run is itself a complete clean-process pipeline run. (b) "Lazy" gating (skipping the M4p, M3x, M4x, LGA and DEN fits when BOS is EQUIVALENT or DETERIORATION) could save up to ~560 fits in SV5. It is **rejected**: it reduces exercised coverage of the placebo, robustness and replication paths under the null, which the dispatch protects. No other duplicate fits exist; SV7 already reuses SV5 panels. | (a) Unchanged | (a) Compatible, with Codex procedural concurrence; (b) rejected |

**Projection (planning only):**
- Frozen formulation with 8 workers: about 236.7 h ÷ 8 ≈ 30 h wall time, if ≥ 8 cores are available. With 2 cores (this Claude sandbox's count; the V0 host is unknown): about 118 h.
- Dual formulation: if the toy's ≥ 15× ratio held at full size, about 16 h serial and about 2 h with 8 workers. This is a **hypothesis for EFF-B1**, not a claim. Simplex iteration counts and pricing costs do not scale linearly from n = 6,000.

## 3. Non-uniqueness, tolerances, memory, reproducibility

- **Non-uniqueness.** The protocol's estimand is already defined as the pinned solver's point on the optimal face (FC §8.5). Re-pinning before any V1 or real data keeps that definition well posed. It must happen once, apply uniformly to SV and the real run, and be ratified before V1. No canonical-selection rule (secondary LP, analytic centre) is proposed. That would be a larger amendment and is reserved for the case where E5 fails.
- **Prediction equivalence.** Bitwise equivalence across formulations is neither expected nor required. What matters is:
  - optimality (E2);
  - determinism within a formulation (E1);
  - materiality of within-face variation for MAE and Δ (E5).
- **Tolerances.**
  - HiGHS uses default primal and dual feasibility tolerances (1e-7). Optimality is checked by recomputing Σ|y − Xβ| in float64 from the returned β, never by trusting the LP objective.
  - Recovered-β objective check: relative gap ≤ 1e-9 to the reference optimum.
  - Labels use inclusive thresholds at ±0.5 (FC §9.2). Floating differences of order 1e-9 matter only at exact boundary ties, which the frozen inequalities already resolve.
- **Memory.** The dual removes the two 59,840-wide identity blocks and the 119,965-variable bound vector. Peak should be at or below V0's 0.72 GB; E4 measures it. Interior point adds only a dense 285 × 285 normal matrix.
- **Reproducibility.**
  - Single-threaded HiGHS: thread variables at 1, and no `parallel`, `threads` or `simplex_strategy` overrides.
  - Locked versions.
  - Two clean-process runs per arm.
  - Byte-identity is required within an arm and environment, never across arms.

## 4. Separation of changes

**Compatible with the existing freeze (no amendment):**
- independent parallel execution of single-threaded fits, with canonical-order assembly, per-worker memory guards and the core count recorded;
- design-superset construction with per-model column slicing, after a one-case byte check against per-model builds;
- SV10 run 1 drawn from a gate world (Codex procedural concurrence);
- orchestration, I/O and logging.

**Requires a formal amendment to FC §8.5 (pre-V1, uniform):**
- changing the LP formulation (primal → bounded dual), with β recovered as −eqlin marginals;
- choosing `highs-ds` or `highs-ipm` explicitly, or any HiGHS option;
- warm starts, presolve changes or crossover control;
- lazy gate evaluation (rejected).

**Unchanged by any option here:** δ = 0.5, all SV thresholds, models, splines, encoding, folds, bootstrap, isolation and the TMI bound.

## 5. Verdict: ADMIT

**Rationale.** V0's cost is dominated by simplex on a primal LP whose basis dimension equals the training n (59,840) when the problem has only p = 285 parameters. The bounded dual reduces the basis to p, leaves the optimal value exactly unchanged, and, on the toy, cut iterations by about 70× and wall time by about 15–20×. Parallel execution is an amendment-free fallback that alone brings V1 to roughly a day and a half of wall time on 8 cores. The single risk is non-uniqueness, which must be quantified at full size before any re-pin. EFF-B1 does that.

## 6. The single bounded benchmark: EFF-B1

- **Authorization:** separate founder authorization. It grants nothing for V1 or the real run.
- **World:** one synthetic BOS world from the V0 generator code (pinned at V0's v0.py hash), with a **new dedicated seed** declared before running, excluded from every evaluation and future experiment. The V0 seed may not be reused.
- **Fold and models:** fold 0. Models **M3, M4 and M4x**, giving the timing reference (M4x) and a fold-0 Δ_H = MAE(M3) − MAE(M4) for materiality.
- **Arms:**

| Arm | Formulation | Method | Runs |
|---|---|---|---|
| A (reference) | Primal [X, I, −I] (frozen) | `highs` default | 1 per model (V0 already established its determinism) |
| B | Bounded dual | `highs-ds` | 2 clean processes |
| C | Bounded dual | `highs-ipm` (default crossover) | 2 clean processes |
| D (diagnostic) | Primal | `highs-ipm` | 1 (separates formulation from algorithm) |

- **Limits:** V0's hard limits per fit (12 GB ceiling under the host guard, 45 min). Arm A's three fits are expected to take about 25 min in total.
- **Recorded per fit:**
  - wall time, peak RSS, HiGHS status, iterations, LP objective;
  - the float64 recomputed training objective;
  - number of zero residuals versus p, and the number of those with |d| < 1;
  - the prediction-byte hash;
  - fold-0 test MAE per model, and Δ_H per arm.

**Acceptance criteria for recommending a re-pin to arm B or C (all required):**

| ID | Criterion |
|---|---|
| E1 | Status optimal in both runs; byte-identical predictions across the two runs |
| E2 | Recomputed training objective within relative 1e-9 of arm A's, for each model |
| E3 | Median M4x fit ≤ 47 s (V1 serial projection ≤ 24 h at 1,816 fits) **and** ≥ 10× faster than arm A on the same host |
| E4 | Peak RSS ≤ 1.0 GB |
| E5 | Across all optimal solutions obtained (arms A–D, all runs): spread of fold-0 test MAE ≤ 0.01 min per model, **and** spread of fold-0 Δ_H ≤ 0.02 min (4% of δ) |

**Outcomes:**
- **B or C passes E1–E5:** propose a FC §8.5 amendment re-pinning to that arm, choosing the faster if both pass. GPT and the founder ratify it before V1. Codex re-checks the amendment delta only, and V1 runs under it with parallel execution.
- **E5 fails:** HOLD. Within-face variation is material, so a canonical-solution amendment would be needed whatever the speed. That is outside this dispatch.
- **E1–E4 fail but E5 passes:** keep the frozen formulation and use compatible parallel execution only.

**EFF-B1 cost:** about 25 min (arm A) + 4 × 3 fits (B and C, if each is ≤ 1 min) + 3 fits (D, unknown, capped at 45 min each). That is bounded below about 3 h even in the worst case, and well under one V1 percent.

## 7. Status

ADMIT, limited to the EFF-B1 benchmark. Founder decisions:
1. Authorize EFF-B1 with a new dedicated seed.
2. Optionally pre-approve compatible parallel execution for V1. It needs no amendment, but it does need the V1 authorization itself.

No V1, production change, acquisition or financial activity. HFX-001 STOP preserved. Activation NONE.

**Sources:** Portnoy and Koenker (1997), *Statistical Science* 12(4):279–296, on interior-point methods for ℓ₁ regression (abstract read). Koenker and Bassett (1978), *Econometrica*, cited from memory and not re-verified this session.
