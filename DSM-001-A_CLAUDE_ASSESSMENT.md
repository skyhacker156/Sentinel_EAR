# DSM-001-A — Decision stability margin: mathematical feasibility (Claude)

Sentinel Labs / Subutai / DSM-001-A · 19 December 2026 · Mathematical derivation and documentary only. No simulation, implementation, acquisition or financial execution. MINI closed. HFX-001 STOP. Holds preserved. Activation NONE.

**Source gap.** Gemini's prospective identifiability review is not in `Sentinel_EAR` (all branches searched, including `gemini/methodological-returns` @ `a65c45c`) or on the Command Center board. The margin is therefore reconstructed from the dispatch's seven items. Item 1 corrects the general form of the claim, not Gemini's exact wording. Literature below is cited from memory and not re-checked.

## Verdict: ADMIT (bounded)

The margin is sound and cheap, but it is an application of established robust decision theory (info-gap robustness, distributionally robust optimization, maxmin expected utility). It does **not** identify the correction. It turns the open question from SL-KNOW-001-C into an explicit, declarable assumption: a bound ε on how far the pending-outcome law may move. Admit it for methodological review as a **reporting instrument**, under three conditions (§8). It earns no novelty or identifiability claim.

## 1. Setup and asymmetric loss (item 2)

- Finite conditional outcome space Y = {y₁,…,y_n}, the outcomes compatible with the observable history H_t (the BND-003 admissible set, restricted to outcomes).
- Baseline b and correction z ≠ 0 are observed at t. Actions m ∈ {+1 retain, 0 remove, −1 reverse} predict p_m = b + m·z.
- **Loss:** pinball ℓ(y, p) = α·(y − p)₊ + β·(p − y)₊, with α, β > 0 (α prices under-prediction, β over-prediction). α = β recovers the absolute loss of OBS-001 to OBS-004.
- Expected loss under a law q on Y: L_m(q) = Σᵢ qᵢ ℓ(yᵢ, p_m), linear in q.
- **Pairwise contrast:** d_{m,m′}(y) = ℓ(y, p_{m′}) − ℓ(y, p_m). Action m beats m′ under q iff q·d_{m,m′} > 0.
- **Shape.** For p_m < p_{m′} with gap g = |m − m′|·|z|: d = +β·g for y ≤ p_m, d = −α·g for y ≥ p_{m′}, linear in between. So d ∈ [−αg, βg] (mirror for p_m > p_{m′}).

## 2. Deterministic identifiability, corrected (item 1)

**Correct statement.** Let 𝒬 be the set of laws on Y compatible with H_t (all models consistent with what is observed). The action is identified iff one m minimizes L_m(q) for **every** q ∈ 𝒬. Identifying q is not required; only the argmin must be constant on 𝒬.

**Corollary (full ambiguity, 𝒬 = all laws on Y).** Point masses are in 𝒬, so m is identified iff d_{m,m′}(y) ≥ 0 for every y ∈ Y and every m′: **pointwise dominance on the outcome range.** It is the unique optimum under every law iff min_y d_{m,m′}(y) > 0 for each m′.

This reproduces OBS-003-C (`1f95cae`): before release only the outcome range can eliminate an action, and OBS-001-C (`c80b518`): with Y = {b + z, b − z} retain wins at one point and reverse at the other, so no action dominates and nothing is identified. The common misstatement "the action is identified if the model is identified" is sufficient, not necessary; "identified within the nominal model" is neither.

## 3. Critical uncertainty radius (item 3)

Nominal law q⁰ on Y (estimated from released outcomes or a source model). Ambiguity ball in total variation: B_ε = {q : ½‖q − q⁰‖₁ ≤ ε}. Let Δ_{m,m′} = q⁰·d_{m,m′} > 0 (m nominally better).

**Sharp worst case.** inf over B_ε of q·d moves ε of mass from the atoms where d is largest (in q⁰'s support) to the atom y* ∈ Y where d is smallest. With d sorted decreasingly over q⁰'s support,

  inf_{q∈B_ε} q·d = Δ − T(ε),  T(ε) = ∫₀^ε ( F⁻¹_d(1 − s) − d_min ) ds,

where F⁻¹_d is the quantile function of d under q⁰ and d_min = min_{y∈Y} d(y). T is piecewise linear, concave, nondecreasing, and saturates at Δ − d_min when ε = 1 − q⁰(y*).

**Critical radius** for the pair: ε*_{m,m′} = inf{ε : Δ − T(ε) ≤ 0}. **Decision stability margin** of m: ε*(m) = min_{m′≠m} ε*_{m,m′}.
- ε*(m) = ∞ (never flips) iff d_min ≥ 0 for every m′ — exactly the pointwise dominance of §2. So deterministic identifiability is the ε = 1 limit of the margin.
- Finite Y matters: d_min is taken over Y, not ℝ. A narrower outcome range raises the margin; this is the only place the observable history enters besides q⁰.

## 4. Sharp boundaries versus sufficient bounds (item 4)

- **Sharp:** ε*_{m,m′} from the quantile formula of §3. It is exact for the TV ball on finite Y: below it m is optimal for every q in the ball; above it a specific q in the ball (constructed by the mass shift) reverses the order.
- **Sufficient (range bound):** T(ε) ≤ ε·(d_max − d_min), so ε_suf = Δ / (d_max − d_min) ≤ ε*. With Y spanning both sides of the two predictions this is Δ / ((α + β)·g). It certifies stability but failing it proves nothing.
- **Sufficient (Wasserstein):** d is flat outside [p_m, p_{m′}] and has slope −(α + β) inside, so it is (α + β)-Lipschitz and |q·d − q⁰·d| ≤ (α + β)·W₁(q, q⁰) and ε_W = Δ / (α + β) is a valid W₁ radius. It is sharp only when q⁰ mass can be transported entirely within the linear segment.
- Same logic as BND-003-A-C (`523fb49`): the sharp quantity is an infimum over the declared compatible set; any closed form that replaces the set by an envelope is sufficient-only.

## 5. A case where removal is not optimal under ambiguity (item 5)

OBS-001-C showed removal is minimax-regret for symmetric loss and the symmetric pair. Break the symmetry in the loss only.

- b = 0, z = 1, so p = +1, 0, −1. Y = {−1, +1}; 𝒬 = all laws on Y (full ambiguity).
- α = 3 (under-prediction costly), β = 1.

| Loss | m = +1 | m = 0 | m = −1 |
|---|---|---|---|
| y = +1 | 0 | 3 | 6 |
| y = −1 | 2 | 1 | 0 |
| Worst case | **2** | 3 | 6 |
| Max regret | **2** | 3 | 6 |

Retain is both minimax-loss and minimax-regret; removal is dominated in the worst case. Removal is not a neutral default: under ambiguity, the asymmetry of the loss, not the data, decides. With α = β the table returns OBS-001's tie structure and removal is minimax.

## 6. Observable versus assumed (item 6)

| Quantity | Status at decision time |
|---|---|
| b, z, p_m, released outcomes, pending status, outcome support Y (from H_t) | Observable |
| Nominal law q⁰ | Estimated from observables under a model (source or released data); model choice is an assumption |
| α, β | Declared (a value judgment, not observed) |
| Ambiguity radius ε, i.e. the bound on kernel shift from q⁰ to the pending-outcome law | **Assumed.** Not observable prospectively: OBS-001/003 show released and pending outcomes need a stated link before old outcomes constrain new ones |
| Ball geometry (TV vs W₁) | Assumed |

The margin ε*(m) itself is computable from observables plus α, β. The decision is safe only if the **assumed** shift is below it. Nothing in the data certifies that comparison.

## 7. Extension or restatement? (item 7)

**Restates established theory:**
- Robust optimality over a compatible set: Wald's minimax (1950); maxmin expected utility (Gilboa and Schmeidler, 1989).
- Critical radius: info-gap robustness (Ben-Haim, 2006), the largest uncertainty horizon at which a performance requirement still holds.
- TV/Wasserstein balls and their dual forms: distributionally robust optimization (e.g. Ben-Tal, El Ghaoui and Nemirovski, 2009; Esfahani and Kuhn, 2018).

**Extends OBS/BND only modestly:**
- It unifies OBS-003's "only the outcome range eliminates" and OBS-001's non-identifiability as the ε = 1 end of one margin, with the observed-law case at ε = 0.
- It shows removal's minimax status in OBS-001 depends on symmetric loss (§5), a qualification OBS-001 stated for priors but not for loss.
- Closed-form sharp and sufficient radii for the three-action pinball family.

None of this answers SL-KNOW-001-C's open question. It relocates it into ε.

## 8. Conditions for ADMIT

1. **Framing:** present as an info-gap / DRO application; no novelty or identifiability claim.
2. **Prospective ε:** the radius and ball geometry are declared before any outcome is seen and justified independently of the decision being evaluated. Otherwise the margin is a post-hoc sensitivity statement only.
3. **Report the sharp radius** where Y is finite, with the sufficient bound labelled as such; report the declared α, β alongside.

STOP would be warranted if the review is expected to deliver identification without an external ε; it cannot.
