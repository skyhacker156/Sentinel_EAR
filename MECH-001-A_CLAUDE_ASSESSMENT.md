# MECH-001-A — Mechanism identification: unresolved aggregate participation (Claude)

Sentinel Labs / Subutai / MECH-001-A · 17 December 2026 · Documentary and mathematical only. No implementation, experiments, acquisition, optimization, broker access or execution. CIA-001-A and MARKET-001-D-C2 remain separate tracks and are untouched. MINI closed. HFX-001 STOP. Activation NONE.

Dispatched in chat. Schemas as previously documented in this repository:

- **Coinbase (OP01, MRS-001B at 9ce701f).**
  - Each `match` carries price, size, the maker `side` and a consecutive `trade_id`.
  - Each `ticker` carries best bid and ask with their sizes.
  - Each `heartbeat` carries `last_trade_id`.
  - The Exchange match semantics also define `maker_order_id` and `taker_order_id`. **Whether OP01 retained these fields is unverified.**
  - The only authorized data is one founder-local file. Further reuse needs its own permission.
- **IEX equities (MARKET-001-C/D, Alpaca Basic).**
  - IEX trades and quotes from a single venue.
  - Trade id, price, size and conditions; status/LULD and correction/cancel messages.
  - **No aggressor side and no order ids.**

## 1. The six quantities

| # | Quantity | Lives in | Observable? |
|---|---|---|---|
| 1 | Belief | A participant's expectations | Never. A trade has a buyer and a seller, so it reveals two opposite actions, not one belief. Actions also need not match beliefs (hedging, inventory, liquidation). |
| 2 | Intention | A planned parent size, urgency or horizon | Never directly. Child orders do not reveal the parent order. |
| 3 | Remaining execution demand | The unexecuted residual of parent orders at T | Not from the tape. Requires a model of how parents split and are cancelled. |
| 4 | Aggregate order-flow persistence | Dependence in the signed taker flow series | Coinbase: yes, because the maker side gives the taker sign. IEX: no sign. |
| 5 | Observable activity persistence | Unsigned clustering of trade counts, volume and durations | Both, venue-local. |
| 6 | Subsequent price displacement | Midpoint change over (T, T + h] | Both, as a single-venue measurement. Attributing it to 1–3 is not identifiable. |

The chain runs belief → intention → demand → flow → activity/displacement. Each arrow loses information, and the tape sees only the last two links (plus the sign on Coinbase).

## 2. Observationally equivalent histories (Coinbase fields)

Observed history H, identical in every world:

- from 10:00 to 10:04, five taker buys of 0.2 BTC each, one per minute;
- consecutive `trade_id`s;
- the ask lifted one tick each time;
- no further prints through T = 10:05.

| World | Beliefs (1) | Intention (2) | Remaining demand at T (3) | What follows |
|---|---|---|---|---|
| A | One informed buyer, bullish | Parent of 1 BTC | 0 (done) | No more buying; possible reversion |
| B | One informed buyer, bullish | Parent of 10 BTC, paused | 9 BTC | Buying resumes and displacement continues |
| C | Five unrelated traders, bearish | Each covers a short of 0.2 BTC | 0 | None from these traders |

- **Order ids do not separate the worlds.** If OP01 kept `taker_order_id`, splitting gives every child a new id. Five ids fit A, B and C alike. A shared id only shows one order sweeping levels *at once*.
- **Quantity 4 is the same in all three worlds** (five same-sign takers), and so is quantity 5.
- **Quantities 1–3 differ in every pair.**
- **Quantity 6 after T** differs between B and A/C, but it can also be produced by others updating their beliefs, D. So even observing quantity 6 later does not recover quantity 3.

## 3. Identifiability under existing schemas

**1. Belief — STOP.** Not identifiable from transactions under any schema here. Any estimate imports a behavioural model in which actions reveal beliefs. World C refutes that model.

**2. Intention — STOP.** Without participant or broker ids, splitting is indistinguishable from independent arrivals. That separation needs member-level data, which is neither authorized nor available.

**3. Remaining execution demand — HOLD.**

- **Assumption-dependent.** The weakest defensible assumption is that metaorder sizes are stationary with a Pareto tail, P(N > n) ∝ n^−α with α > 1. That gives only a *population* conditional mean:

  E[N − n | N ≥ n] = n / (α − 1)

- **No per-episode estimate.** A run of length n cannot be attributed to one metaorder rather than to herding, so the conditional mean cannot be assigned to an individual episode.
- **Untestable from these schemas.** The parameter α, its stationarity and the absence of cancellation cannot be verified from the tape.

**4. Aggregate order-flow persistence.**

- **Coinbase — ADMIT.** A sign series s_k = +1 for a maker sell (taker buy) and −1 for a maker buy, with its autocorrelation and run lengths, is computable from fields already in the data.
- **IEX — STOP.** IEX has no aggressor field. Signing by tick or quote rules invents labels, which MARKET-001 already excluded.
- **What this quantity is not.** It is a property of the observed flow, not evidence of remaining demand. Long memory in signs is produced equally by splitting (with residual demand) and by herding (none), as §4 shows.

**5. Observable activity persistence — ADMIT (both).** Unsigned and venue-local. On IEX it describes IEX activity only, not the consolidated market.

**6. Subsequent price displacement.**

- **As measurement — ADMIT.** A single-venue midpoint, as in MRS-001B and MARKET-001-D.
- **As evidence of quantities 1–3 — HOLD.** Not identifiable without an impact model and exclusion of new information.

**Delayed observer reliability under changing persistence — HOLD.**

- **The mechanism.** Suppose signed flow follows an AR(1) with coefficient φ that changes from φ₁ to φ₂ at time τ. An observer that learns from outcomes delayed by d over a window L sees an estimate mixing the two regimes, with weight w(t) = clip((t − d − τ)/L, 0, 1).
  - Its correction is miscalibrated over [τ, τ + d + L].
  - Its *sign* is wrong over part of that interval only if φ changes sign, that is, persistence flips to reversion.
- **What can be identified.** This can be identified in hindsight. It cannot be identified in advance from transactions, since no transaction field leads the regime change. This matches BND-002 (δ depends on an unobserved dwell) and CIA-001-A (an ordering must persist across blocks without refitting).

## 4. Most decisive counterexample (splitting vs herding)

Two processes generate the same signed sequence:

- **Process S:** one trader splits a metaorder, with remaining demand > 0.
- **Process H:** many traders each act once on a common public signal, with remaining demand = 0.

For any finite history, both can produce identical sign autocorrelation, run lengths, sizes and timing. Afterwards, S produces continued displacement while H produces none or reversion. But continued displacement is also produced by H plus late information arrival.

So neither (4) nor (4) + (6) identifies (3). Known decompositions of splitting versus herding rely on member or broker identifiers, which neither schema has.

## 5. Smallest falsifiable hypothesis

> **H-M (Coinbase only, existing fields):** Conditional on unsigned activity persistence (5) over [S, C), the persistence of the signed flow (4) carries no information about displacement (6) over [C, E).

- **Falsifier:** a strictly positive association of signed run persistence with signed displacement, beyond what activity persistence alone explains. It would be judged with a frozen statistic and no tuning.
- **What rejecting it would show:** signed flow carries incremental predictive information. It would *not* show remaining demand, because of §4.
- **Relation to MRS-001B.** MRS-001B already freezes a related pressure-to-delayed-response design on the same file and window. Any test of H-M must be separately authorized, must not duplicate or reuse MRS-001B's evaluation, and must respect its reuse restrictions.

## 6. Summary

| Quantity | Coinbase | IEX | Overall |
|---|---|---|---|
| 1. Belief | STOP | STOP | **STOP** |
| 2. Intention | STOP | STOP | **STOP** |
| 3. Remaining demand | HOLD (needs α, stationarity, no cancellation) | STOP (unsigned) | **HOLD** |
| 4. Order-flow persistence | ADMIT | STOP (no sign) | **ADMIT (Coinbase only)** |
| 5. Activity persistence | ADMIT | ADMIT (IEX-local) | **ADMIT** |
| 6. Displacement | ADMIT as measurement; HOLD as attribution | Same | **ADMIT (measurement)** |
| Delayed observer reliability | HOLD | HOLD | **HOLD** |

**Main finding.** Observable transactions on these schemas contain evidence of *persistent observable activity and signed flow*. They do not contain identifiable evidence of *unresolved* aggregate participation. That claim requires the assumptions behind HOLD for quantity 3, and the splitting-versus-herding counterexample defeats it without member-level data.

**Open item.** Confirm whether OP01 retained `maker_order_id`/`taker_order_id`. This changes no verdict (§2).
