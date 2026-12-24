# FRONTIER-001-C | Finite-horizon lower bounds for confidence-sequence width

Sentinel Labs / Subutai / FRONTIER-001-C · Claude · 23 December 2026

Candidate: finite-horizon lower bounds for anytime-valid confidence sequences under composite bounded-mean observation
classes. Prior disposition: HOLD — NOVELTY NOT ESTABLISHED.

## Disposition: STOP — ESTABLISHED RESULTS SUFFICIENT

The primary question was whether a nontrivial finite-horizon lower bound on achievable width can be established across
all valid procedures, not only within a betting family. Established results answer it, at the level of rates.

1. **Every procedure is covered already.** Each confidence sequence (CS) is, at each fixed time, a fixed-time
   confidence interval. So the fixed-time lower bound, of order √(log(1/α)/t), applies to every valid procedure, not
   only to betting constructions.
2. **The extra cost of simultaneous coverage is also established for all procedures.** That cost is the √(log log)
   factor, and it holds for all estimators with time-uniform coverage. Farrell proved it for one-parameter
   exponential families via power-one tests ([Farrell 1964](https://doi.org/10.1214/aoms/1177703731), not read in
   full). Duchi and Haque gave an information-theoretic proof that needs only a KL bound on pairs of hypotheses
   ([Duchi & Haque 2024](https://doi.org/10.48550/arXiv.2402.08794), read in part).
3. **The bounded-mean class inherits both bounds.** It contains i.i.d. Bernoulli(μ) sequences, so every lower bound
   proved for that subclass transfers.
4. **The finite-horizon form is a direct corollary of published lemmas, not a new theorem.** See §5. It matches the
   known upper bound of order √(log(log N/α)/t) ([Howard et al. 2021](https://doi.org/10.1214/20-AOS1991), not read
   in full) up to constant factors.

**What remains open**
- **The sharp constant at finite N.** This is an unresolved numerical constant.
- **The expected-width version of the problem.** This is an unexamined special case.

Neither is an unresolved theorem of the kind the candidate claimed. Both are in §9.

No implementation, simulation or solver execution. Compute was limited to DOI checks. Previous STOP decisions are
preserved. Activation NONE.

## 1. The minimax problem (objectives 1–2)

Fix a horizon N ≥ 2 and α ∈ (0, 1).

- **Observations.** X = (X₁, …, X_N) takes values in [0, 1]ᴺ. U ~ Uniform(0, 1) is independent of X and allows
  external randomization.
- **Filtration.** F₀ = σ(U) and F_t = σ(U, X₁, …, X_t).
- **Observation class.** For μ ∈ [0, 1], Q_μ is the set of laws P with E_P[X_t | F_{t−1}] = μ a.s. for t = 1, …, N.
  This is the composite class with constant conditional mean. It contains every i.i.d. law with mean μ, including
  Bernoulli(μ)^{⊗N}.
- **Admissible procedures.** A procedure is C = (C_t), t = 1, …, N, with C_t = [L_t, R_t] ⊆ [0, 1] and L_t, R_t
  F_t-measurable.
- **Coverage.** The procedure must satisfy inf_μ inf_{P∈Q_μ} P(μ ∈ C_t for all t ≤ N) ≥ 1 − α.
- **Width functional.** w = (w₁, …, w_N) is a deterministic width envelope, and C is w-bounded if R_t − L_t ≤ w_t a.s.
  for every t and every P ∈ ∪_μ Q_μ.

The problem is

  **V_N(α) = inf { max_{1≤t≤N} √t · w_t : some valid C is w-bounded }.**

Deterministic envelopes are the standard way CS widths are stated and compared, for example in
[Howard et al. 2021](https://doi.org/10.1214/20-AOS1991) (not read in full). The expected-width alternative is
discussed in §9.

## 2. Does simultaneous coverage matter? (objective 3)

Yes. The objective takes a maximum over all t ≤ N, so a procedure cannot make the sets trivial except at one time.
- If width were scored at a single time t₀, one could set C_t = [0, 1] for t ≠ t₀. The problem would then reduce
  exactly to a fixed-time interval at t₀.
- With the maximum, V_N(α) is bounded below by the fixed-time value at every t, which is of order √(log(1/α)).
- Its order is √(log(log N/α)) (§5). For fixed α and growing N this is strictly larger, so the problem does not
  reduce to fixed-time optimality.
- For small N the difference is only a constant factor.

## 3. Reductions to established theory (objective 4)

- **Sequential testing duality.** A level-α CS is equivalent to a family, indexed by μ, of level-α sequential tests
  of H_μ: P ∈ Q_μ ([Ramdas et al. 2023](https://doi.org/10.1214/23-STS894), not read in full).
  - Every admissible CS, anytime p-value or e-process is built from nonnegative (super)martingales
    ([Ramdas, Ruf, Larsson & Koolen 2020](https://doi.org/10.48550/arXiv.2009.03167), not read in full; abstract only,
    in an anytime setting without a fixed horizon).
  - For bounded means, such procedures are betting constructions
    ([Waudby-Smith & Ramdas 2023](https://doi.org/10.1093/jrsssb/qkad009), not read in full).
  - So "all valid procedures versus the betting family" is not a real gap, at least for admissible procedures in the
    anytime setting. Whether the admissibility theorem holds verbatim at a finite horizon N is not checked here. It is
    not needed for the lower bound, because §5 already covers all procedures.
- **Statistical decision theory and optimal intervals.** Fixed-time results apply at each t and give only the
  √(log(1/α)) part: Pratt's identity for expected length ([Pratt 1961](https://doi.org/10.1080/01621459.1961.10480644),
  not read in full) and Wald–Wolfowitz SPRT optimality for simple hypotheses
  ([Wald & Wolfowitz 1948](https://doi.org/10.1214/aoms/1177730197), not read in full).
- **Information-theoretic lower bounds.** Duchi and Haque reduce time-uniform estimation to a growing sequence of
  testing problems and use Le Cam-type bounds. Their argument needs only KL(P_v ‖ P_{v′}) ≤ Δ_k for pairs at stage
  k, according to the parts I read.
- **Finite-horizon games.** The game-theoretic formulation recasts validity as a betting game
  ([Ramdas et al. 2023](https://doi.org/10.1214/23-STS894)). It supplies no lower bound of its own beyond the testing
  duality.
- **Historical upper side.** The classical CS constructions establish the log log scale from above:
  [Darling & Robbins 1967](https://doi.org/10.1073/pnas.58.1.66),
  [Robbins 1970](https://doi.org/10.1214/aoms/1177696786) and [Lai 1976](https://doi.org/10.1214/aos/1176343406)
  (none read in full).

## 4. Smallest nontrivial instance (objective 5), and finite-support adversaries (objective 6)

**Smallest instance.** At N = 1 the problem is a fixed-time interval. The smallest case with simultaneous coverage is
N = 2 with the Bernoulli subclass.
- That case is a finite problem: four outcome histories, plus the randomization.
- It is not informative about the open part. The log log effect needs many dyadic scales, which means N of order
  e^{e^k}. The phenomenon is asymptotic in the number of scales, so no small instance exhibits it.

**Finite-support adversaries.** Yes, two-point adversaries suffice for the lower bound.
- Bernoulli(1/2 ± δ) laws have KL divergence of order δ².
- That is exactly the pairwise-KL hypothesis of the Duchi–Haque reduction, so finite-support laws give the full
  rate.
- Finite support cannot settle the sharp constant, because the worst case in the martingale class Q_μ may be
  adaptive (§7).

## 5. The finite-horizon lower bound (from published lemmas)

In the parts of [Duchi & Haque 2024](https://doi.org/10.48550/arXiv.2402.08794) that I read, two results appear.
- **Lemma 9** holds for every finite number of stages ℓ. It bounds the sum over k ≤ ℓ of the stage-k conditional
  errors below by (1/4) Σ_{k≤ℓ} exp(−Δ_k n_k/(1−α)).
- **Lemma 10** bounds the total conditional error above by α/(1−α).

Together these give

  Σ_{k≤ℓ} exp(−Δ_k n_k/(1−α)) ≤ 4α/(1−α).

Hence some k ≤ ℓ satisfies Δ_k n_k ≥ (1−α)·log((1−α)ℓ/(4α)).

With ℓ ≍ log N dyadic scales n_k ≤ N, and with Δ_k ≍ δ_k² for Bernoulli pairs, the radius at some n ≤ N must be of
order √(log(log N/α)/n). The rate holds jointly in N and α and matches the stitched upper bound up to constants.

**Status of this step.** It is my reading of two lemmas. Duchi and Haque state their main corollary for infinitely many
k, not for a fixed horizon. The scale construction (δ_k, n_k) must be taken from their §3, which I did not see. This
corollary is the one claim here that a check of the full paper should confirm.

## 6. Precise obstruction to a sharp bound (objective 7)

The obstruction is matching constants, not a missing rate.
- **Upper side.** Mixture and stitching constructions reach the iterated-logarithm constant asymptotically.
- **Lower side.** The testing reduction loses fixed factors: 1/4, the (1−α) factors, and the slack in Le Cam
  arguments.
- **Exact finite-N value.** Even for the Bernoulli subclass, this is the value of a finite-horizon sequential game
  between the procedure and an adaptive choice of law in Q_μ. Its Gaussian analogue is an optimal-boundary problem for
  random-walk crossing, which has no known closed form.

## 7. Analytical entry point (objective 8)

- **For the rate:** yes, via §5, without numerical optimization. The rate is already settled up to constants.
- **For the sharp constant:** no analytical entry point is visible. It is a finite-horizon game value and would need
  extensive numerical optimization, which is excluded here.

## 8. Novelty and tractability challenge

- **Novelty.** The candidate's distinctive features do not hold up:
  - "across all valid procedures": already true of the fixed-time bound and of Duchi–Haque;
  - "finite horizon": a corollary of their finite-stage lemmas;
  - "composite bounded-mean class": inherited from the Bernoulli subclass.
- **Tractability.** What is left is either a constant, which is not tractable analytically, or a variant functional
  (§9), whose interest is not established.

## 9. Theorem, constant or special case? (objective 9)

| Question | Status |
|---|---|
| Order √(log(1/α)/t) for all procedures | Established, fixed-time |
| Order √(log log n / n) cost for all procedures, infinitely often | Established theorem (Farrell 1964; Duchi & Haque 2024) |
| Finite-horizon order √(log(log N/α)/n) at some n ≤ N | Direct corollary of published lemmas (§5); confirm against the full paper |
| Sharp constant of V_N(α) | **Unresolved numerical constant** |
| Width scored as sup_P max_t √t·E_P[R_t − L_t] (expected width, random sets) | **Unexamined special case.** Deterministic-radius bounds do not transfer directly, because Markov's inequality does not hold uniformly over t. Its interest is not established, and nothing here bears on it. |

## Sources (DOIs resolved)

All cited DOIs resolve to the named papers. The two arXiv records are DataCite DOIs, and their retraction status was
not checked. Duchi and Haque was published at COLT 2024 (PMLR 247:1486–1500).
