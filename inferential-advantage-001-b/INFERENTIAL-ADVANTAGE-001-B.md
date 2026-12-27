# INFERENTIAL-ADVANTAGE-001-B | Direct functional estimation against full-state plug-in

Bounded mathematical and literature assessment, 26 December 2026, on the founder's chat dispatch. No implementation, simulation or data
acquisition. Computation was limited to an exact-fraction check of one identity and DOI lookups. Author's derivations, not independently
checked. **Activation NONE.**

**Provenance gap.** Gemini's reconnaissance and its "Candidate 1" are not in the repository. This return uses the dispatch text only.

## Verdict: STOP. Established theory is sufficient

1. **With the same model and information, the two architectures are identical, even when the model is wrong** (Proposition 1). Misspecification alone
   creates no boundary.
2. **A boundary appears only when the two use different restrictions.** Then it is the ordinary trade between bias and variance, with an exact formula
   (Proposition 2). That formula follows in one step from a 1983 theorem. The fixed-design version, with a test, dates from 1968-1972.
3. **The criterion depends on the unknown size of the misspecification.** It cannot be known before data. With data it can be estimated, but not
   consistently at the point where it matters (Section 5). The focused information criterion (2003) already does this for a chosen target.

No experiment is recommended. Its outcome would be predicted by Proposition 2.

## 1. Setup

State X in R^n, information Y, fixed nonzero c, target θ = cᵀX, squared error, all second moments finite.
- **Plug-in:** choose g(Y) to estimate X, report cᵀg(Y).
- **Direct:** choose h(Y) to estimate θ.
- P is the true law. Q is the law the designer assumes.

## 2. Proposition 1: when the two are equivalent

> **(a) Same model.** For every Q with E_Q|X| finite, right or wrong, E_Q[cᵀX | Y] = cᵀE_Q[X | Y]. Both designs give the same output, so the same error under P.
>
> **(b) Same class.** Let G be the allowed state estimators and H the allowed direct ones. If H = {cᵀg : g in G}, the best achievable target error is
> the same. If G is unrestricted, every direct h is a plug-in: take g = c·h/|c|², so that cᵀg = h.
>
> **(c) Same data, linear fitting.** If each coordinate of X is fitted from (Y, X) samples with one common linear smoother W, then cᵀ(fit of X) = fit of cᵀX.
> This covers least squares, and ridge with a common penalty.

*Proof.* (a) Linearity of conditional expectation under Q. (b) Substitution. (c) If the fitted values are WX, then (WX)c = W(Xc). ∎

**What breaks it.** Each item is a difference in restriction, not in architecture:

| Difference | Effect |
|---|---|
| Nonlinear target f | E[f(X) \| Y] ≠ f(E[X \| Y]). For xᵀMx the gap is exactly tr(M·Cov(X \| Y)). Fix: carry the covariance |
| Loss other than squared error | Medians and quantiles are not linear |
| Different assumed laws or data | Unequal information. Excluded by the dispatch |
| Penalty tuned for the whole state, not for c | A weak baseline (Section 4) |
| Different model classes | Proposition 2 |
| Computation too small for the full state | Section 6 |

**Consequence for requirement 3.** A full-state estimator that is free to be optimized for the target **is** the direct estimator, by (b). Requiring a strong
baseline removes the question rather than sharpening it.

## 3. Functional observability and nuisance conditioning

- **Dynamic systems.** cᵀx can be recovered without recovering x exactly when adding c to the observability matrix O does not raise its rank:
  rank[O; cᵀ] = rank O ([Zhang, Fernando & Darouach 2024](https://doi.org/10.48550/arXiv.2307.08923); concept from
  [Fernando, Trinh & Jennings 2010](https://doi.org/10.1109/TAC.2010.2042761) (not read in full)).
- **The plug-in survives this too.** Unobservable directions v satisfy cᵀv = 0, so whatever a full-state method puts there cancels in cᵀx̂.
- **Static case.** Y = AX + V, noise covariance R. Let s_i, u_i be the eigenvalues and eigenvectors of AᵀR⁻¹A. The generalized least squares plug-in has target
  variance Σ (cᵀu_i)²/s_i over s_i > 0. A badly conditioned direction matters only if c overlaps it, and then it hurts the direct estimator equally.
- **What remains is numerical.** Forming an ill-conditioned full state can lose precision. That is a matter of stable computation, not of inference.

## 4. Mismatch, variance and target-tuned regularization

For linear estimates kY of a centred target, with S = Cov(Y) and best gain k*, excess error is **exactly** (k − k*)S(k − k*)ᵀ. Every comparison is therefore a comparison of
two distances to k*. Under one assumed model both designs have the same k, so mismatch propagates identically.

**Ridge.** For the static model, the target error at penalty λ is

(λ Σ (cᵀu_i)(u_iᵀx)/(s_i + λ))² + Σ (cᵀu_i)² s_i/(s_i + λ)².

The best λ depends on c. Tuning it for total state error therefore handicaps the plug-in. Any "direct advantage" against such a baseline measures the tuning.

## 5. Proposition 2: the crossover, and whether it can be known in advance

**Model.** Training pairs (Y_i, θ_i), i = 1…N, jointly Gaussian and centred; dim Y = p; residual variance σ² given Y.
- **Direct:** unrestricted least squares, p coefficients.
- **Plug-in:** the structural model confines the gain to a q-dimensional linear subspace, q < p, fitted by least squares on the same data. Let b² be the smallest
  excess error in that subspace: the misspecification.

> **Proposition 2.** For N > p + 1, direct estimation has lower expected prediction error than the structural plug-in if and only if
>
> **b²/σ² > (p − q)/(N − p − 1),** equivalently **N > p + 1 + (p − q)·σ²/b².**
>
> If b² = 0 the plug-in is better at every such N.

*Proof.* By the Breiman-Freedman formula, expected prediction error is σ²(1 + p/(N − p − 1)) for the direct fit and (σ² + b²)(1 + q/(N − q − 1)) for the restricted fit.
The omitted part is independent of the retained regressors, by joint Gaussianity and orthogonality. The first minus the second equals
[(N − 1)/(N − q − 1)]·[σ²(p − q)/(N − p − 1) − b²]. ∎ (The identity was checked in exact fractions on 33,728 parameter combinations.)

**Scope.** A state-space model defines a curved set of gains, not a subspace. The result is then a local approximation. It covers average prediction error, not one fixed Y.

**Is it prospective?**

| Known in advance | Verdict |
|---|---|
| p, q, N only | **No.** The same design facts fit b² = 0 and b² large, and the answer reverses. No rule using them alone can be right in both cases |
| p, q, N and a trusted bound on b²/σ² | **Yes,** one-sided. If the bound is below the threshold, choose the plug-in. This moves the difficulty into justifying the bound |
| Training data | **Partly.** At the boundary, N·b²/σ² is about p − q. That is a fixed number of noise units, so for fixed p − q, error does not vanish as N grows. It can become reliable when p − q is large |

The third row is the standard local-misspecification result. The bias parameter is seen through a single noisy normal observation and cannot be consistently estimated
([Claeskens & Hjort 2026](https://doi.org/10.48550/arXiv.2608.01082)). Choosing by data also changes the risk of the final estimate
([Leeb & Pötscher 2005](https://doi.org/10.1017/S0266466605050036) (not read in full)).

## 6. Equal information, computation and latency

- **Information.** Held equal, Proposition 1 applies.
- **Training computation.** One target regression costs less than n of them. Under a hard budget that is a real saving, but it is arithmetic, not inference.
- **Running cost and latency.** A steady-state filter for one output is a single linear system from Y to θ̂. It can be reduced and run without the full state, whichever way it was
  designed. If the reduced order is below the minimum needed, error rises. Balanced truncation bounds the approximation error in advance from the Hankel singular values
  ([Qian et al. 2021](https://doi.org/10.48550/arXiv.2111.13246) (not read in full)).
- **So a computable boundary does exist here,** given an assumed model. It belongs to model reduction and reduced-order filtering, which are established fields.

## 7. Does existing theory already contain the criterion?

| Component | Established by |
|---|---|
| Exact finite-sample error, omitted terms against extra parameters; a data-based choice rule | [Breiman & Freedman 1983](https://doi.org/10.2307/2287119). Proposition 2 is one subtraction away |
| Restricted against unrestricted, fixed design: restricted wins in average prediction when noncentrality λ < m/2 for m restrictions, with a test | [Wallace 1972](https://doi.org/10.2307/1912962); strong form λ < 1/2, [Toro-Vizcarrondo & Wallace 1968](https://doi.org/10.1080/01621459.1968.11009275) (not read in full) |
| The same choice for **one chosen target** under local misspecification: narrow wins when \|ωᵀδ\| ≤ (ωᵀQω)^½ | [Claeskens & Hjort 2003](https://doi.org/10.1198/016214503000000819) (not read in full); [2026 review](https://doi.org/10.48550/arXiv.2608.01082) |
| **Filtering:** direct against identify-then-Kalman. Direct is asymptotically no worse if its class contains the two-step filter; equal under a correct, identifiable model | [Novara et al. 2011](https://doi.org/10.1002/rnc.1791) |
| **Integrated against two-stage:** no universal winner when misspecification is of order 1/√n; ordering reverses between mild and severe | [arXiv 2510.18215](https://doi.org/10.48550/arXiv.2510.18215); earlier [Elmachtoub et al. 2023](https://doi.org/10.48550/arXiv.2304.06833) (not read in full) |
| **Control:** indirect better on small data, direct better on large data, because of model-order bias | [Krishnan & Pasqualetti 2021](https://doi.org/10.48550/arXiv.2103.14936) (not read in full) |
| **Semiparametric:** when one estimate of a whole object can also serve many functionals, and when it cannot | [Bickel & Ritov 2003](https://doi.org/10.1214/aos/1059655904) (not read in full) |

**A gap that does not rescue the question.** Novara et al. give no finite-sample crossover for filters, and arXiv 2510.18215 gives no data-based selection rule. A dynamic, finite-sample version
of Proposition 2 with curved model classes may be unpublished. It would be an extension of known trade-offs, its threshold would still contain an unknown bias, and no specific unproved
proposition was found here. Under the dispatch rule, that is a STOP, not a HOLD.

## 8. Overlap with earlier dispositions

| Track | Overlap |
|---|---|
| **AR-MINI-FOUNDATIONS-002 (STOP)** | **Material.** Its result, that a fixed trend weight helps exactly when 0 < β < 2β*, is the same bias-variance crossover with one coefficient. This question is its multivariate form |
| **FQ-002-B (STOP)** | **Same logic.** There, one unrestricted reasoner can simulate any architecture. Here, an unrestricted plug-in can reproduce any direct estimator. In both, an "architecture advantage" exists only against a restricted opponent |
| **FQ-001-B (STOP)** | Partial. Deciding needs less than knowing everything. Different object: stopping, not estimation |
| **FRONTIER-001-C/C1 (STOP, qualified)** | Same reason for stopping (established results sufficient). Different mathematics |
| **METHOD-FIRST-001 (NONE)** | No technical overlap. It recommended stopping frontier selection for this window |

None is reopened.

## 9. What would justify reopening

A specific, unproved proposition that has **all three**: (1) a full-state baseline already optimized for the target; (2) a threshold free of unknown bias, or an explicit
bound on that bias with an independent justification; (3) a check showing it does not follow from Sections 5 and 7. None was found.

**A practical rule to keep.** Whenever an architecture is claimed to win, ask first: *does the losing side contain the winning one?* If so, the comparison is about restrictions
or tuning, and Proposition 2 gives the size of the effect.

## 10. Limits

- Papers without a mark were read through a fetch tool's account of their full text, not verbatim. Check exact constants before reuse.
- Retraction status was not checkable for the arXiv records.
- "Not found" is from a bounded search, not proof of absence.

All existing STOPs, HOLDs and parked items are preserved. **Activation NONE. STOP.**
