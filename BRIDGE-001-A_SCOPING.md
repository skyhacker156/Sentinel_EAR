# BRIDGE-001-A — Scoping note: the released-to-pending bridge (Claude)

Sentinel Labs / Subutai / BRIDGE-001-A · 19 December 2026 · Founder rotation ("lets rotate"). Scoping and documentary only: no data, acquisition, implementation, experiment or financial activity. AR-001 HOLD and AR-MINI-002 HOLD preserved (track parked, not closed). MINI closed. HFX-001 STOP. Activation NONE.

## 1. The question

Carried from SL-KNOW-001-C (`d6410a8`) and DSM-001-A-C1 (`7c7f1ef`):

> Under what explicit, testable dependence between released and pending outcomes can a decision-time signal identify the correct correction (retain, remove, reverse) before outcomes arrive, and does that hold on data that did not come from our generator?

The proofs (OBS-001 to 004, BND-003-A) show no decision is identified prospectively without such a link. DSM-001 shows that once a link is declared as a shift bound ε, the decision has a computable stability margin. What is missing is a link that is **declared in advance and checked against reality**.

## 2. Key reframing: pending outcomes are censored outcomes

At decision time T an outcome that has not resolved is a duration known only to exceed its current age. That is right-censoring. OBS-003/004's "pending ages" are censoring times. This gives the bridge an established name and toolset:

| Bridge (DSM-001-A-C1 §2) | Survival / statistics counterpart | What it assumes |
|---|---|---|
| Conditional invariance | Non-informative (independent) censoring given covariates | Pending outcomes follow the same conditional law as resolved ones with the same covariates and age |
| Bounded shift ε | Sensitivity analysis for informative censoring | The pending law differs by at most ε |
| Physical coupling | Shared-frailty / joint models | A common hidden state drives both, with a known kernel family |
| Historical pairs | Calibration on past cohorts | Past shift behaviour carries forward (stationarity of the shift) |

**Consequence for novelty:** the identification side is established (survival analysis, partial identification, informative-censoring sensitivity). Claims of a new theory would not survive review. The usable contribution, if any, is narrower (§3).

## 3. What would be testable, and new to us

A bridge cannot be verified before outcomes arrive, but it can be **audited after they do**. Over many decisions:

1. At each decision time, declare the bridge and compute the DSM margin, giving a certificate: "action m is optimal for every law the bridge admits."
2. When outcomes resolve, record whether the certified action was in fact optimal.
3. The bridge is **calibrated** if certified decisions are correct at least at their stated rate, and **useful** if it certifies more often than the trivial default (always remove, or always abstain) at the same error rate.

This is the same logic as conformal prediction under distribution shift and selective classification with a coverage guarantee; both are established. What would be ours is the application to delayed-outcome correction decisions, with an explicit audit loop, on real data. That is a methods contribution at most.

## 4. Candidate data (none acquired)

- **BTS On-Time Performance (aviation delays).** Already scoped in TRX-001-B (BOS primary, LGA/DEN direction, PHX placebo; 12 monthly files need founder approval). Departures and arrivals release with natural delay; pending flights at a cutoff are censored. Public, free, no financial exposure, and **outside** our generator. Strongest candidate.
- **Markets:** excluded. HFX-001 STOP stands, and MARKET-011/012 showed single-session market data cannot carry this.
- **Synthetic MINI generator:** usable only as a fixture where the true bridge is known, never as evidence.

## 5. Minimal next stage (if authorized)

**BRIDGE-001-B (design only):**
- Fix one decision: for each flight at cutoff T, retain / remove / reverse an existing delay correction.
- Declare three bridges in advance: invariance, ε-ball (ε fixed from a development month), historical-pairs.
- Primary outcome: certification rate at a fixed error ceiling, versus the remove-default and abstain baselines.
- Development and confirmation months disjoint; outcomes after T concealed by construction.
- Stop rules: STOP if no bridge beats the default at the ceiling on development; STOP on licence, access or integrity failure.

Acquisition of BTS files remains a separate founder decision.

## 6. Assessment

- **Is the question still worth asking?** Yes, but only in the audited, decision-certification form above.
- **Main risks:** it reduces to textbook censoring assumptions with nothing new; aviation decisions may not need correction at all (base effect too small, as in MINI's 0.2 min).
- **Recommendation:** proceed to BRIDGE-001-B design only after the founder confirms the rotation target is decision certification on public non-financial data.
