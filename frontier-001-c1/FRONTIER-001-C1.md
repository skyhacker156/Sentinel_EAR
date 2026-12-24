# FRONTIER-001-C1 | Reconciliation with Duchi & Haque (2024)

Sentinel Labs / Subutai / FRONTIER-001-C1 · Claude · 23 December 2026

| | |
|---|---|
| Predecessor | `frontier-001-c/FRONTIER-001-C.md`, commit `daa4b103da842cf5ad767d52e7dae22ffa48f9f8`, SHA-256 `e18e43583ef48e4aa90d000dbbfa3f5f73938d10b594ef72657a11649f72c4e5` (preserved unchanged) |
| Source | J. Duchi and S. Haque, *An information-theoretic lower bound in time-uniform estimation*, COLT 2024, PMLR 247:1486–1500; arXiv:2402.08794 ([doi:10.48550/arXiv.2402.08794](https://doi.org/10.48550/arXiv.2402.08794)) |

**How I read the source.** I read the full PDF through a fetch tool. That tool returns an account of the text with
quotes of at most 125 characters, not the text verbatim. The statements below are taken from that account. Anything
that depends on wording I could not see is marked **conditional**.

## Corrected closure: STOP — ESTABLISHED RESULTS SUFFICIENT (qualified)

**Rigorously established, for all procedures.** At each fixed n, the radius satisfies

  t(n) ≥ ½·√(log(1/(4α))/(Mn)),  for α < 1/4 (Prop. 12).

This is a nontrivial lower bound on width that holds for every valid procedure. It does not depend on simultaneous
coverage.

**Established for all procedures, infinitely often.** The radius satisfies

  t(n) ≥ √((1−α)/(8M))·√(log log n / n)  for infinitely many n (Prop. 11).

**Finite-horizon √(log log) bound: conditional.** It follows from the published argument provided the proof of
Lemma 10 uses only finite-k coverage events, which is how the account describes it (§1). I record it as conditional,
not as established.

**Sharp constant: open.** Determining the sharp value of V_N(α), or its sharp asymptotic constant, is an open
mathematical problem. The predecessor said that an unresolved constant is not an open theorem. That assertion is
**withdrawn**. I still see no credible analytical entry point to it.

**Withdrawn.** The predecessor said the admissibility results make the gap between "all procedures" and "betting
families" not real. That claim is not supported (§5).

## 1. Does the finite-horizon bound follow? (task 1)

**What the paper states**
- **Definitions.** Coverage is required for all n ∈ ℕ (Eq. 1). An (α, {n_k})-test must have
  P_v(V̂_k = v_k for all k ∈ ℕ) ≥ 1 − α (Definition 1). Both are infinite-horizon.
- **Theorem 3.** "for infinitely many k ∈ ℕ, n_k > (1−α)Δ_k⁻¹ log k."
- **Corollary 4.** t((1−α)Δ_k⁻¹ log k) ≥ δ_k/2 for infinitely many k.
- **Lemma 5.** For every k and every b ∈ {0,1}^{k−1}, the Uni_b-average of CondErr at stage k is at least
  ¼·exp(−Δ_k n_k/(1−α)). It uses only the stage-k test.
- **Lemma 9.** For every finite ℓ there is a b ∈ {0,1}^{ℓ−1} with ∫ Σ_{k≤ℓ} CondErr ≥ ¼·Σ_{k≤ℓ} exp(−Δ_k n_k/(1−α)).
  It is proved by induction on ℓ. It is a finite-stage statement.
- **Lemma 10.** Σ_{k=1}^∞ CondErr ≤ α/(1−α). Per the account, the proof uses P_v(V̂_{1:k} = v_{1:k}) ≥ 1 − α at each
  finite k and telescopes partial sums before letting k → ∞.

**Derivation under a horizon-K guarantee (conditional).** Assume coverage only for k ≤ K. Then:
- the partial-sum form of Lemma 10 gives Σ_{k≤K} CondErr ≤ α/(1−α);
- this bound holds pointwise in v, so it also bounds the Uni_b-integral;
- combining it with Lemma 9 at ℓ = K gives

  Σ_{k≤K} exp(−Δ_k n_k/(1−α)) ≤ 4α/(1−α).

Hence some k ≤ K has

  Δ_k n_k ≥ (1−α)·log((1−α)K/(4α)),

which is non-vacuous only when K > 4α/(1−α).

**Status: conditional.** The step needs exactly one property: Lemma 10's partial-sum bound must use only finite-k
coverage. The account reports this, but I did not see the verbatim proof. The paper itself states no finite-horizon
version.

## 2. Assumptions, constants, horizon and quantifiers (task 2)

**Proposition 11's assumptions**
- Θ is convex.
- D_kl(P_θ₀ ‖ P_{θ₀+δ}) ≤ Mδ² for δ ≤ r.

**Its construction**
- Cantor map θ(v) = θ₀ + 2r Σ v_i 3^{−i}.
- Separation δ_k = 3^{−k}r and closeness Δ_k = M·9^{−k}r².
- Evaluation times N_k = (1−α)Δ_k⁻¹ log k.

**Its conclusion.** t(n) ≥ √((1−α)/(8M))·√(log log n / n) for infinitely many n. The constant √(1/8) comes from
using log log N_k ≤ 2 log k for large k.

**Finite-horizon analogue (conditional on §1).** Use the same construction, with n_k = ⌈(1−α)Δ_k⁻¹L⌉ and
L = log((1−α)K/(4α)). Let K be the largest k with n_k ≤ N, so K ≍ ½·log₃ N. Then there exists n ≤ N with

  t(n) ≥ ½·√((1−α)L/(M n)), up to the rounding of n_k.

**Quantifiers**
- The bound holds at some n ≤ N, not at every n.
- It needs K > 4α/(1−α).
- It degrades as α → 1, through the (1−α) factor.

**α-dependence.** The pointwise bound of Prop. 12 (α < 1/4) supplies the log(1/α) dependence at every n.

**Upper side.** Doubling, in Prop. 16, matches the infinitely-often lower bound up to constants for sub-Gaussian
means.

## 3. Does it apply to the frozen deterministic-width objective? (task 3)

**Reduction.** Take a valid procedure C whose interval lengths are bounded by w_t. Let θ̂_t be the midpoint of C_t.
Then θ̂ is an estimator with radius w_t/2 on the horizon, for the i.i.d. Bernoulli subclass of Q_μ.

**Hypothesis check.** For Bernoulli(1/2 + δ) with |δ| ≤ r ≤ 1/4, the KL divergence is at most the χ² divergence,
which is at most (16/3)δ². So the hypothesis holds with M = 16/3, near θ₀ = 1/2.

**Consequences for V_N(α)**
- **Rigorous.** V_N(α) ≥ √(log(1/(4α))/M) for α < 1/4. This is Prop. 12 applied at every t.
- **Conditional on §1.** V_N(α) ≥ √((1−α)·log((1−α)K/(4α))/M), with K ≍ ½·log₃ N.

**Unchecked point.** The frozen objective allows external randomization U. In the account I read, the paper's
estimator is a function of X_{1:n}. Le Cam-type bounds normally extend to randomized tests, but I did not see this
stated.

## 4. Is the extension to expected width justified? (task 4)

No. The paper treats only a deterministic radius t(n) and does not address random-width sets. The predecessor made no
expected-width claim; it listed that version as unexamined. That status stands. Nothing here supports transferring the
bound to expected width.

## 5. Does admissibility remove the general-versus-betting distinction? (task 5)

No, on what has been read. The predecessor relied on the abstract of Ramdas, Ruf, Larsson and Koolen (arXiv:2009.03167)
in an anytime setting with no fixed horizon. That does not establish any of the following:
- that admissibility holds at a fixed horizon N;
- that every valid procedure is dominated by an admissible one, a completeness property that would be needed for the
  infimum over all procedures to equal the infimum over admissible ones;
- that any specified betting family attains that infimum.

**Withdrawn:** the predecessor's statement that this "is not a real gap".

The distinction does not affect the lower bounds. Propositions 11 and 12 hold for every estimator, betting or not.

## What is unchanged

- The minimax formulation of the predecessor's §1.
- The point that simultaneous coverage matters.
- The point that the smallest instance, N = 2, carries no information about the √(log log) factor.
- The remaining reductions, except as corrected above.

Activation NONE. No new research, implementation, simulation or solver execution.
