# BND-005-A — Dynamic decision boundaries: ACT / WAIT / ABSTAIN (Claude)

Sentinel Labs / Subutai / BND-005-A · 17 December 2026 · Mathematical and documentary only. Arithmetic in the examples is hand-level, not simulation. No data, implementation, optimization, broker access or execution. MINI closed. HFX-001 economic STOP. Activation NONE. Literature is cited from memory and not re-checked.

## 1. Smallest formulation

**State and information.**

- Two states: θ ∈ {G, L}.
- p_t = P(G | F_t) is the observer's posterior, a martingale under the observer's model.
- **(1) Information accumulation:** F_t grows as signals arrive.

**Opportunity decay.**

- **(2)** In state G the gain is A·g(t), where g is decreasing with g(0) = 1 — for example g(t) = e^(−λt).
- In state L the loss is B, and it does not decay.

**Latency and cost.**

- **(3) Latency:** a decision at t executes at t + ℓ, where ℓ = observation delay + manual execution. Information that arrives during (t, t + ℓ] cannot change the action.
- **(4) Transaction cost:** c per round trip.

**Action values.**

- **ACT:** V_A(t) = p_t·A·g(t + ℓ) − (1 − p_t)·B − c.
- **ABSTAIN:** 0. Acting beats abstaining iff p_t > p\*(t) = (B + c) / (A·g(t + ℓ) + B).
- **WAIT** Δ: continue, then choose again. V\*(t) = max{V_A(t), 0, E[V\*(t + Δ) | F_t]}. This is the Snell envelope; the horizon is finite because g → 0, or because of a deadline as in BND-003/004.

**(5) Uncertainty in probabilities.** The true p lies in a set 𝒫_t (miscalibration). Robust choices require dominance for every p in 𝒫_t.

**(6) Changing persistence.** λ is unknown and may change at an unobserved time τ. The boundary p\*(t) and the decay D (below) both depend on λ.

## 2. Answers

### A. When does waiting dominate immediate action?

**One-step quantities, for V_A(t) > 0 and E[V_A(t + Δ)] ≥ 0:**

- Value of information: VOI_Δ = E[max(V_A(t + Δ), 0)] − max(E[V_A(t + Δ)], 0).
- Expected deterioration: D_Δ = V_A(t) − E[V_A(t + Δ)] = p_t·A·[g(t + ℓ) − g(t + Δ + ℓ)], since p_t is a martingale.

**WAIT Δ beats ACT iff VOI_Δ > D_Δ.**

- **Necessary and sufficient, over all horizons:** WAIT is optimal iff E[V\*(t + Δ) | F_t] > max(V_A(t), 0).
- **Sufficient only:** the one-step test VOI_Δ > D_Δ. It is also necessary only in *monotone* problems, where the one-step look-ahead rule is optimal (Chow, Robbins and Siegmund). Otherwise later signals can justify waiting when one step fails.
- **Latency:** ℓ shifts every g term. If p_t ≤ p\*(t) — the threshold evaluated at t + ℓ — ACT is excluded before any comparison is made.

**Robust form.** WAIT robustly dominates iff the inequality holds for every p in 𝒫_t and every λ in Λ_t.

- If neither WAIT nor ACT dominates across the sets, there is no robust order.
- ABSTAIN is the only choice that is safe in every case: 0 ≥ worst case, unless the worst-case V_A is positive.

### B. When can more predictive accuracy lower decision value?

**Blackwell (1951/53):** at a fixed time and cost, a Blackwell-more-informative signal never lowers the value of a single decision. Value can therefore fall only if one of the following holds:

- **(i) Delay.** The more accurate signal arrives later, and its information gain is smaller than the decay it costs. See the example in §3.
- **(ii) Cost or latency.** The signal carries added cost, or added latency ℓ.
- **(iii) The wrong notion of accuracy.** "Accuracy" is not Blackwell informativeness. Hit rate on balanced classes is not payoff-weighted, and a calibration loss can raise accuracy, for instance by predicting the majority class "L" always, which never triggers ACT.
- **(iv) Feedback.** The signal itself changes the environment, as with crowding. Excluded here.

### C. Can approaching a boundary be detected before crossing it?

**Decay-driven crossing: yes, if λ and ℓ are known.** The boundary p\*(t) is a known, rising function of time, so the time to cross is computable.

**Information-driven crossing: only in probability.** p_t is a martingale, so its next move is unpredictable in expectation. The observer can compute P(cross by t + Δ) from the posterior predictive, but cannot detect the crossing itself in advance.

**If λ is unknown or changes unseen: no.** The boundary moves without any trace in F_t. This is the BND-002 and MECH-001-A result.

### D. Can identical histories require opposite decisions?

Yes. See the counterexample in §3.

### E. Weakest assumption that resolves the ambiguity

The weakest is an **observable or justified interval bound** Λ_t = [λ_lo, λ_hi] on decay, together with a calibration bound 𝒫_t. A point estimate is not needed.

- **Robust ACT** iff V_A(t; λ, p) ≥ E[V\*(t + Δ; λ, p)] for all λ in Λ_t and p in 𝒫_t.
- **Robust WAIT** iff the reverse holds for all of them.
- **Otherwise** choose ABSTAIN, or report that the decision is undetermined.

D_Δ is not monotone in λ, so the supremum is taken over the whole interval, not at an endpoint.

### F. Coverage

**COVERED.** Each element has an established source:

- optimal stopping and the Snell envelope, including one-step look-ahead in monotone problems (Chow, Robbins and Siegmund, *Great Expectations*, 1971);
- Bayesian sequential decisions with costly sampling (Wald; Arrow, Blackwell and Girshick, 1949);
- value of information (Howard, 1966);
- comparison of experiments (Blackwell, 1951/53);
- investment timing and the option value of waiting, including implementation delay (McDonald and Siegel, 1986; Dixit and Pindyck, 1994; Bar-Ilan and Strange, 1996);
- alpha decay in execution (Almgren and Chriss, 2000; Grinold and Kahn);
- stopping under ambiguity (Riedel, *Econometrica*, 2009);
- quickest detection of regime change (Shiryaev).

## 3. Examples

Parameters: A = B = 1, c = 0.05, ℓ absorbed, p_t = 0.55. Then V_A = 0.55 − 0.45 − 0.05 = **0.050**.

### Constructive example — wait dominance and accuracy-versus-delay

**Perfect information after Δ, with decay factor δ = g(t + Δ + ℓ)/g(t + ℓ):**

- WAIT value = p(δ − c) = 0.55(δ − 0.05).
- WAIT beats ACT iff δ > 0.05/0.55 + 0.05 = **0.1409**.

**Accuracy can reduce value — answer B(i):**

- A signal now with accuracy 0.60 gives value 0.1245.
- A signal after Δ with accuracy 0.90 gives:

| δ | Value |
|---|---|
| 1.0 | 0.4230 |
| 0.5 | 0.1755 |
| 0.4 | 0.1260 |
| 0.3 | 0.0765 |

Below δ ≈ 0.4, the more accurate signal is worth less than the weaker immediate one. Calculation: posteriors 0.917 and 0.120 with signal probabilities 0.54 and 0.46; act only on the positive signal: 0.54 × (0.917δ − 0.083 − 0.05).

### Decisive counterexample — identical histories, opposite optimal actions

The same F_t, with p_t = 0.55, arises in two worlds:

| World | δ | WAIT value | ACT value | Optimal |
|---|---|---|---|---|
| Slow decay | 0.9 | 0.4675 | 0.050 | **WAIT** |
| Fast decay | 0.1 | 0.0275 | 0.050 | **ACT** |

Nothing in F_t reveals δ. This is the same structure as OBS-004's hidden u_T, BND-002's unobserved dwell, and MECH-001-A's splitting versus herding: the persistence that sets the decay is hidden.

## 4. Connections

- **MINI-011:** retain, remove and reverse are static dispositions decided on delayed outcomes. WAIT adds timing: postpone the disposition until more outcomes resolve. Sign mismatch corresponds to ACT in the wrong state.
- **OBS-004:** the finer-grained ages are Blackwell-weakly-better than the coarse summary, so their value can never be negative. It is zero under support-only laws and positive at most under the full law — consistent with §2-B.
- **BND-002:** the fallibility δ of the link depends on the unobservable dwell. That is Λ_t here, and it is not identified.
- **BND-003/004:** the earliest guaranteed decision time is the first t at which ACT or ABSTAIN dominates for every realization. Information that arrives after the deadline has g = 0.
- **MECH-001-A:** order-flow persistence does not identify remaining demand, so the decay rate λ cannot be estimated from the trade record. A delayed observer is miscalibrated over [τ, τ + d + L].
- **MARKET-001:** manual latency ℓ, and "useful at h" with a recency test, are an attention proxy for g(t + ℓ) > 0. The screen informs WAIT versus inspect; it is not an ACT signal.

## 5. Established, unresolved, novel

- **Established:** every element in §2 and §3.
- **Unresolved:** empirical justification of Λ_t and 𝒫_t from authorized data — that is, any financial instance with a calibrated p and a decay with a lower bound. Under HFX-001 there is no admitted edge A, so financial applicability is not met.
- **Potentially novel: none mathematical.** At most, an application note that "accuracy" must be Blackwell- and timing-adjusted for observers with manual latency. That point is already implied by the literature.

## Verdict

**COVERED.**

The primary admission requirement, financial applicability, is not met: there is no calibrated probability, no bounded decay and no admitted edge.
