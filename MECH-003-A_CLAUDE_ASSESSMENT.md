# MECH-003-A — Does detecting deterioration require knowing its cause? (Claude)

Sentinel Labs / Subutai / MECH-003-A · 17 December 2026 · Mathematical and documentary only. Arithmetic is hand-level, not simulation. No implementation, data or execution. MINI closed. HFX-001 STOP. Activation NONE. Literature is cited from memory and not re-checked.

Read:

- `MECH-002-A_CLAUDE_ASSESSMENT.md` (ebf40b3) and `MECH-002-A_ERRATUM_1.md` (a9cb606);
- `MECH002A_GEMINI_METHODOLOGICAL_RETURN.md` (86a3764).

## 1. Four tasks, four information requirements

Let A(t) be the reduced-form edge per action, with break-even level c (costs). Outcomes resolve after delay D, and manual execution adds latency ℓ.

| Task | What it needs | Needs the cause? |
|---|---|---|
| 1. Detect deterioration | A change in the law of the delayed outcome stream | **No** |
| 2. Identify the cause | Separation of exogenous β decay from endogenous λK growth | Yes, and passive data cannot supply it (Gemini §5; Manski's reflection problem) |
| 3. Forecast future deterioration | The future path of A | The cause, **or** a bound on how fast A can move |
| 4. Certify a change in the optimal decision | A one-sided bound on A *at execution time* versus c | **No** — needs a rate bound, D and ℓ |

## 2. Two observationally equivalent mechanisms

| Mechanism | Assumptions | Edge |
|---|---|---|
| M1, exogenous | β(t) = β₀ − κt, with K fixed | A(t) = β₀ − λK₀ − κt |
| M2, endogenous | β fixed, with K(t) = K₀ + (κ/λ)t | A(t) = β₀ − λK₀ − κt |

The outcome laws are identical, so every detector and every decision computed from data is identical.

**They diverge only off the observed path.** Under M2, crowd exit after losses can reverse K and restore A, giving the cycles of MECH-002-A. Under M1 the decline continues.

**Can a common decision still be justified?** Yes, for the current decision. Payoff depends on A only, so the reduced form is sufficient: two mechanisms that agree on the law of outcomes give the same expected payoff for every action. The founder's own impact, at a $15 scale, is negligible, so there is no own-feedback channel that would make the cause matter.

**The mechanism matters only for forecasts beyond a rate bound** (task 3), and for interventions that change K. Neither is available here.

## 3. Detection limits

**Quickest change detection** (Page CUSUM; Lorden; Moustakides; Shiryaev–Roberts / Pollak; Lai's GLR for unknown parameters):

- With average run length to false alarm γ, and Kullback–Leibler information I per resolved outcome, the worst-case detection delay is about (ln γ)/I outcomes.
- For a mean drop Δμ in Gaussian outcomes with noise σ, I = Δμ²/(2σ²), so the delay is about 2σ²·ln γ / Δμ².
- False alarms trade against delay through ln γ: halving false alarms adds only ln 2 / I outcomes, but a smaller Δμ grows the delay with 1/Δμ².

**Delayed outcomes and latency.** In wall-clock terms, the warning arrives no sooner than D + (detection delay) + ℓ after the change.

**Historical distribution.**

- The pre-change mean and σ are estimated from history, and estimation error inflates false alarms. Lai's GLR approach handles unknown parameters at the cost of a longer delay.
- If the pre-change regime itself oscillates (the MECH-002-A crowding cycles), the average-run-length guarantees, which assume a stationary pre-change law, fail.

**Transient sign inversion** (MECH-002-A erratum). A wrong-way window shorter than D + delay + ℓ cannot be detected in time.

- **Acting on the signal through it is pure loss.** A detector that fires late then switches the decision during, or after, the recovery: a mistimed alarm.
- **A detector tuned for persistent change ignores short windows by design.** The protection must come from a rate bound, not from detection.

## 4. Weakest assumptions for a warning that precedes complete deterioration

1. **Bounded outcome noise.** Outcomes are conditionally independent given A, with known sub-Gaussian σ. This supports the false-alarm guarantees.
2. **A pre-declared minimum relevant change.** Δ_min ≤ A₀ − c, set in advance and not tuned.
3. **A bound on how fast the edge can move:** |dA/dt| ≤ ρ̄. This is the key assumption. It is the analogue of BND-005-A's interval bound on decay, and the same assumption that replaces the cause in task 3.
4. **Enough remaining opportunity.** The time for A to fall from c + Δ_min to c, which is at least Δ_min/ρ̄, must exceed D + E[delay] + ℓ.

**Certification at execution time.** Let UCB and LCB be one-sided confidence bounds on A from outcomes resolved by t − D. Then:

- **certify ABSTAIN** iff UCB(t − D) + ρ̄·(D + ℓ) < c;
- **certify ACT** iff LCB(t − D) − ρ̄·(D + ℓ) > c;
- **otherwise** the decision is uncertified, so take the safe default, ABSTAIN.

**False alarms within a window.** For CUSUM with threshold h, a standard bound is P_∞(alarm within m outcomes) ≤ m·e^(−h).

## 5. Founder-accessible application — arithmetic (assumptions labelled)

**Assumed:** per-trade outcome noise σ = 1%; edge drop Δμ = 0.1%. Then:

| γ | Outcomes to detect |
|---|---|
| 100 | ≈ 2·(0.01)²·ln(100) / (0.001)² ≈ **921** |
| 1,000 | ≈ **1,382** |

A manual workflow — one position, a $15 ceiling, hand entry — produces a few resolved outcomes per day. Detection would take months to years. Under the four assumptions above, deterioration would usually be complete first.

There is also no admitted edge to monitor (HFX-001). **No credible founder-accessible application.**

The only usable implication is the certification rule in §4, applied as **default ABSTAIN unless an LCB is certified**. That is a discipline rule, not a source of financial improvement.

## 6. Coverage

**COVERED.**

- Quickest change detection: Page, 1954; Shiryaev, 1963; Lorden, 1971; Pollak, 1985; Moustakides, 1986; Lai, 1998; Tartakovsky, Nikiforov and Basseville, 2014.
- Sequential decision and optimal stopping: Wald; Chow, Robbins and Siegmund.
- Decision invariance under observational equivalence, which follows from reduced-form sufficiency.
- Identification limits: Manski, 1993.

**Established:** everything above.
**Unresolved:** an empirical justification of ρ̄ and σ for any admitted financial signal.
**Potentially novel:** none mathematical. "Certify with a rate-bound margin of ρ̄·(D + ℓ)" is a direct composition of known results.

## Verdict

**COVERED.**

Detection and certification do not require the cause. Forecasting beyond a rate bound does. The financial admission requirement is not met.
