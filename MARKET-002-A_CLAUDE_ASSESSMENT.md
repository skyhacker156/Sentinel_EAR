# MARKET-002-A — Passive shadow decisions as an evidence source (Claude)

Sentinel Labs / Subutai / MARKET-002-A · 17 December 2026 · Documentary feasibility only. Arithmetic uses labelled assumptions. No implementation, simulation, acquisition, broker access or orders. MARKET-001-D-C2 is untouched. All holds preserved. HFX-001 STOP. Activation NONE.

## 1. The challenge is correct

MECH-003-A §5 tied resolved-outcome frequency to manual execution, at "a few per day". That holds for **actual financial outcomes only.**

Decision-relevant *evidence* about a pre-declared rule's reliability can come from decisions recorded prospectively, without orders, at machine frequency. Outcomes then resolve from public prices. The real limits are dependence and the gap to executable outcomes, not execution frequency.

## 2. Three outcome tiers, kept separate

| Tier | Definition | Available without orders? | What it shows |
|---|---|---|---|
| O1. Observable price outcome | Midpoint change from p to p + h, using IEX quotes as of each time | Yes | Predictive association only |
| O2. Hypothetical executable outcome | Buy at the ask as of p + ℓ, sell at the bid as of p + h + ℓ, minus documented fees (§5) | Yes, as a counterfactual | An executable-cost-adjusted bound, with fill uncertainty |
| O3. Actual financial outcome | Realized fills in an account | **No.** Needs execution, which is not authorized | Real results; never inferred from O1 or O2 |

No O1 or O2 result may be reported as O3.

## 3. Design sketch

**Prospective decisions.**

- A rule is frozen and declared in advance — for example, MARKET-001 observer A or B, without changing C2.
- It emits shadow decisions into an append-only, hash-chained ledger at publication time p.
- The ledger records only inputs received by p.
- Its outcomes are scored later, once p + h + ℓ has resolved, with corrections taken as of that time.

**Effective sample size.** These figures are assumptions: a 390-minute session, h = 5 minutes, 30 symbols, an average pairwise correlation of 0.3 for the market factor.

- **Overlap.** Scoring every second does not give 23,400 samples per symbol. Overlapping h-windows count about as many as the non-overlapping ones (Hansen–Hodrick logic), so a 5-minute horizon gives about 78 per symbol-day.
- **Cross-section.** The design effect is 1 + (30 − 1)(0.3) = 9.7, giving 30/9.7 ≈ 3.1 effective symbols.
- **Result:** about **241 effective outcomes per session.**
- **Detection time.** Using MECH-003-A's assumed noise-to-change ratio (σ/Δμ = 10, false alarms once every 100 outcomes), the 921 outcomes needed take about **4 sessions**. Manual execution would take months.

**Common regimes.** If reliability varies at the day level — a regime per session, as in MECH-002-A — then for *regime-level* questions the effective sample is the number of sessions, not 241 per session. That is the binding limit for detecting deterioration of the kind MECH-002 and MECH-003 discuss.

The specification must report both the per-outcome and the per-session effective size, with clustered (by session) intervals.

## 4. What sets O2 apart from O1

- **Latency.** Fills use quotes at p + ℓ and p + h + ℓ. ℓ is a declared manual latency distribution; the design reports a conservative bound using the worst quote in [p, p + ℓ_max].
- **IEX-only quotes.** These are not the NBBO, so the executable cost estimate can be biased in either direction. O2 is therefore labelled as an IEX-quoted counterfactual.
- **Fill uncertainty.** Whether a fractional $15 order fills at, inside or outside the displayed IEX quote is unknown without orders. O2 reports a band from midpoint fill to IEX-touch fill.

## 5. Costs

- Regulatory fees are rounded up to a penny. Their granularity is unverified (MARKET-001-A), so they are applied conservatively as $0.01 per side.
- At $15, that is about 0.13% per round trip.

## 6. Detection delay versus opportunity duration

- **Rules whose edge persists for weeks:** about 4 sessions of per-outcome evidence makes detection feasible.
- **Rules whose edge varies by session regime:** session-level evidence accumulates one per day, the same order as before.

Passive shadowing materially improves the first case and does not fix the second. The specification must say which question it answers.

## 7. Reusable Sentinel_EAR infrastructure

| Source | What can be reused |
|---|---|
| RADAR-LITE (`radar001/feed.py`, `lite.py`) | As patterns: recording format, receipt-clock checks, quote validation, session and byte caps |
| MARKET-001-D-C1 (and C2 when resolved) | As conventions only: point-in-time publication, eligibility, resets, censoring, exposure. Its frozen comparisons stay separate. |
| SL-PT-001 paper account | **Not reused.** That is execution. |

## 8. Requirements for a separate specification

- **Separate authorization** for passive IEX recording. That is data acquisition, not granted here.
- **A frozen rule.** No edge assumed; a null result is acceptable.
- **Pre-declared horizons, latency distribution and fee treatment.**
- **Reporting.** O1, O2-band and "no O3", each with clustered effective sample sizes.
- **STOP if:**
  - any O1 or O2 result is presented as a financial outcome;
  - the rule is changed after outcomes are seen;
  - session-level effective size is under a pre-declared minimum when the question is about regimes.

## Verdict

**ADMIT** for a separate specification of a prospective shadow-decision ledger.

- It materially improves reliability evidence per session versus manual execution.
- It does not improve session-level regime evidence.
- It produces no financial outcome.
