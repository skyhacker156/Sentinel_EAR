# ORC-002-P: Executable opportunity specification (frozen)

Claude prepared this specification at the founder's direction on 2026-12-11. It is a specification only. It authorizes no implementation, no acquisition and no financial execution.

- **Freeze:** this specification is frozen at the commit that adds it. Any change requires ORC-002-P2.
- **Question:** economic feasibility. Did displayed top-of-book quotes offer a long round trip of $100 that is positive after costs? How often did that happen, and how many instruments did it involve?
- **Out of scope:** predictive selection rules.

## 1. Data
- **Collector:** BB-002 infrastructure, codex/bb-002 @ f096273274f39e62b06619a531d8dec50f3a2bc6.
- **Channels:** `matches`, `heartbeat` and Coinbase's public `ticker` channel.
- **Code changes needed first.** Each needs separate founder authorization and Claude's independent verification:
  - adding `ticker` to the subscription;
  - raising SECONDS from 180 to 900.
- **Recording:** one recording of 900 s. It counts only if acquisition starts after this commit.
- **Preflight condition:** from a recorded sample, verify offline that ticker messages carry `best_bid`, `best_bid_size`, `best_ask`, `best_ask_size`, `time` and `product_id`. If any of these fields is absent, ORC-002 results are void.
- **Resource ceiling.** This is an estimate from the founder-reported BB-004 rate of about 400 frames/s, plus about one ticker frame per match.
  - A 900 s run comes to about 380k frames and about 115 MB.
  - That is under MAX_FRAMES = 500,000 and MAX_BYTES = 192 MiB.
  - If either limit is reached anyway, the run stops and the stop is recorded. Every outcome after the stop point is `run_end`.
- **Privacy:** the recording may stay private. Report its SHA-256.

## 2. Clock and causality
BB-004-P2 §A2 applies unchanged:
- decision points fall every 10 s on the receive clock;
- I(t) is the set of frames received at or before t;
- eligibility and entry use I(t) only.

Exit evaluation may use any frame whose exchange time is at or before the exit time.

## 3. Quotes
- **Valid quote:** a ticker message with 0 < best_bid < best_ask, both sizes > 0, and all fields finite.
- **Fresh quote at time t:** the instrument's latest valid ticker whose exchange time lies in [t−10, t].
  - For entry, it must also be in I(t).
  - If no such message exists, the quote is missing (`stale_quote`).
- **Trade-triggered updates.** Coinbase sends `ticker` messages when trades occur. Between trades the displayed book can change unseen. The freshness window limits this blind spot but does not remove it. Instruments that trade often will pass the freshness check more often.

## 4. Position and costs
- **Position:** one hypothetical long position of $100 notional per instrument and entry. No shorting, no leverage, no compounding.
- **Entry at time E:** buy at the fresh best_ask. Quantity q = 100 / ask_E.
- **Exit:** sell q at the best_bid of the exit quote.
- **Spread:** the spread is captured once, by buying at the ask and selling at the bid. No separate spread charge is added, and trade prices are never used.
- **Fee:** f per side, applied to notional.
  - Net P&L = q·bid_X·(1−f) − 100·(1+f).
  - Net return in bp = 100 × Net P&L. (On $100, $1 = 100 bp.)
- **Fee sensitivity:** report every result at f = 0, 10, 25 and 50 bp per side.
- **Break-even fee:** also report, per observation, the per-side fee at which net is zero, f* = (q·bid_X − 100) / (q·bid_X + 100).
- **Displayed size gate:**
  - At entry, best_ask_size · ask_E must be at least $100.
  - At exit, best_bid_size must be at least q.
  - If either fails, the outcome is `insufficient_size`. That counts as infeasible, not missing.
  - Displayed size does not guarantee a fill.

## 5. Eligibility, delays and horizons
- **Eligible at D:** all of the following hold, using I(D):
  - acknowledged on all three channels;
  - BB-004-P2 continuity and heartbeat freshness hold;
  - a fresh valid quote exists.
- **Delays:** entry E = D + 10 s or E = D + 30 s. Both are always reported. At E, entry requires a fresh valid quote in I(E). If there is none, the reason is `stale_quote_entry`.
- **Horizons:**
  - primary h = 30, 60, 180 and 300 s;
  - exploratory h = 600 s.
  - Decision points exist only where E + h is at or before the last heartbeat time.
- **Every eligible instrument is evaluated at every decision point.** There is no selection rule.

## 6. Two exits, reported separately and never pooled
- **Fixed-time exit (practical):** use the fresh valid quote at X = E + h. If there is none, the reason is `stale_quote_exit`.
- **Perfect-hindsight exit (upper bound only):** the maximum net over all fresh valid quotes in (E, E+h] that pass the exit size gate. It is unachievable and is labelled as such everywhere.

## 7. Missingness
Reasons are counted separately for each delay × horizon × exit type and are never imputed:
- `stale_quote_entry`
- `stale_quote_exit`
- `gap` (a continuity break in (E, E+h])
- `stale_heartbeat`
- `run_end`
- `invalid_quote`

`insufficient_size` is reported separately, as infeasible.

## 8. Reporting: base rates first
For each delay × horizon × exit type × fee, report the following.

**Counts and rates:**
1. Instrument-entry pairs: evaluated, missing by reason, infeasible for size, and with an outcome.
2. **Opportunity base rate:** the share of pairs with an outcome where net > 0.
3. **Decision-point rate:** the share of decision points where at least one instrument had net > 0. This is the perfect-selection oracle.

**Distributions:**
4. Net return: median, mean, 10th percentile and 90th percentile.
5. Break-even fee: the median, and the share of pairs with f* ≥ 25 bp.
6. Entry spread: the median, in bp of the midpoint.

**Concentration:**
7. The number of distinct instruments contributing positives.
8. The share contributed by the top instrument and by the top three instruments.

**Non-overlapping subset:** decision points spaced at least the delay plus the horizon apart, starting from the first decision point. Report this subset next to the full set. The full set overlaps heavily, so it is descriptive only.

**Interpretation rules, fixed now:**
- Economic feasibility is described as **present** for a horizon only if all three of the following hold: the fixed-time exit, the 30 s delay and f = 25 bp give a non-overlapping opportunity base rate above 0, positives come from at least 3 distinct instruments, and n ≥ 5.
- Otherwise the result is described as **absent** or **insufficient data**.
- Hindsight results never establish feasibility.
- No prediction is implied either way.

## 9. Limitations
- Top-of-book quotes only. There is no depth beyond the best level, no queue position, no latency and no market impact.
- Quotes are updated only on trades (§3), so they are stale between trades.
- Fees are hypothetical.
- One venue, Coinbase USD pairs, one recording of 900 s.
- The 600 s horizon has few decision points.
- A $100 position size makes the size gate mostly non-binding.
- Every limitation from BB-003, BB-004-P, BB-004-P2, BB-004 FINAL and ORC-001 carries forward, including the R1 eligibility discrepancy.

## Holds preserved
- No broker connectivity, account access, credentials, orders, live capital, automatic execution, deployment, runtime adoption or live prospective prediction.
- Tracks A and B are unchanged.
- The code change and the recording each require separate founder authorization.
