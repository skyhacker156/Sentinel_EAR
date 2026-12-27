# SENTINEL-OPPORTUNITY-INTELLIGENCE-001-B | Liquidity exhaustion and short-term rebound: can we test it?

Structural feasibility assessment, Claude, 27 December 2026. Read: frozen C3 code (c4faf90), its approval record, prior packets and public papers.
**Nothing from the running session was opened.** No code, acquisition, backtest or threshold. Author's assessment, not independently reviewed. **Trading activation NONE.**

## Return: HOLD

**The recorded fields are good enough to describe these events. The collection is not large enough to test them, and we do not know yet whether this venue is active enough to try.**

Two specific prerequisites are missing:
1. **Proof of venue activity.** Enough trades, tight enough spreads and enough displayed size on Binance.US. The running session's own report can answer this without looking at any outcome (section 7).
2. **Continuous collection for months, not an hour.** C3 is limited to one attended 3,600-second session per grant.

**Expect the trading version to fail even if both are met.** The closest published measurement found a real rebound of about 1.3 bp per trade in BTC and ETH, against our minimum cost of
4 bp plus the spread. It studied ordinary moves, not rare dislocations, so it is a strong warning and not a refutation.

**Direct answer to the central question.** Sentinel could test whether events that *look* exhausted do better afterwards than events that do not. It cannot show *why*. Forced
selling, institutional selling and uninformed flow are not visible in this data.

## 1. What the fields support

Trades carry price, size, trade ID, exchange time and which side was the maker. Quotes carry best bid and ask with sizes, an update ID and **no exchange time**. Every record has a local
receipt time and order number.

| Item | Support | Limit |
|---|---|---|
| 1. Aggressive selling | **Direct.** `buyer_is_maker = true` means a seller crossed the spread | One large order can print as several trades. Use dollar volume, not trade count |
| 2. Downward displacement | **Direct** | Measure the **ask** as well as the midpoint. A vanished bid lowers the midpoint while the price you would pay has not moved |
| 3. Spread widening and narrowing | **Direct** | Unchanged quotes are assumed valid while the feed is alive |
| 4. Bid depletion and refill | **Partial** | Best level only. When the bid drops to a new price, its size is a different queue. Trades and cancellations cannot be fully separated |
| 5. Slowing sell flow | **Direct if trades are frequent** | Halving is not distinguishable from chance on small counts: about 40 sells are needed in the first window for a clear signal, 20 for a weak one |
| 6. Cross-asset behavior | **Partial** | Three coins on one venue. They usually move together, so this mainly spots one coin moving alone |
| 7. Causal order | **As known to us, yes** | Trades and quotes arrive by separate streams. Exact order between them at the venue is not recoverable |
| 8. Entry and exit prices | **Yes, for small size** | Buy at the ask, sell at the bid, up to the displayed size. Beyond that, slippage is unknown |

**Inferred, never observed:** exhaustion, liquidity provision, forced selling, informed selling, motive.

**A data trap.** `normalized.jsonl` contains no disconnections or PC pauses. Used alone, it would treat stale quotes as live. Any analysis must replay `raw.jsonl` with C3's own rules.

## 2. Evidence checked

Gemini's 001-A is not on the repository. I have not seen it, and none of its citations or figures is used or confirmed here.

| Finding | Source | Bearing |
|---|---|---|
| Rebounds are stronger after aggressive one-sided flow and grow with its intensity | [Kitron et al. 2026][k], preprint, 183 Binance pairs, 15-minute bars | **Supports** item 1 as a condition |
| The order-book depth consumed by a move made no difference | same; perpetual futures, snapshots about every 30 s | **Against** depletion and refill as the key signal |
| Gross edge peaks near 1.3 bp in BTC and ETH. The most selective trades did no better. No pair cleared 5 bp | same; ignores delay and depth, which would lower it | **Strongest contrary evidence** |
| Rebound returns are larger in smaller, less liquid pairs | [Bianchi et al. 2022][b] (not read in full), daily data | Gives a thin venue some hope. The same pairs cost more to trade |
| After large aggressive orders, spread and size recover within about 20 best-quote updates | [Xu et al.][x], Chinese stocks, 2003 | Recovery may finish before a person can act |
| Where price discovery happens varies by exchange and time | [Makarov and Schoar 2019][m] (not read in full) | A Binance.US move may simply be following another venue |

**Sentinel's own record points the same way.**
- HALF-LIFE-001 (GPT-computed): profitable exits spanned about 1 second on Coinbase.
- VANISH-001: a similar best-quote signal averaged +1.23 bp without one thin coin.
- **CCR-001 already studied BTC reversal after abnormal moves, from 15 minutes to 24 hours, and closed INCONCLUSIVE.** This proposal must stay below 15 minutes, or it reopens a closed line.

## 3. Proposed event sequence

| Step | Definition (values deliberately not chosen) |
|---|---|
| **Dislocation** | Within a fixed window, both midpoint **and ask** fall abnormally for that coin and hour, with sellers dominating dollar volume |
| **Decision clock** | A **fixed** time after the dislocation, the same for every event |
| **Selling slowed?** | Sell dollars in the latest window against the first, with a minimum trade count |
| **Liquidity back?** | Spread near its usual level **and** the bid price held or higher. Size refill recorded, not required |
| **Trigger** | At the decision clock, label the event exhausted, not exhausted, or unclassifiable |
| **Entry** | First valid ask at least 30 seconds after the trigger. A 5-second version is reported as machine-only |
| **Outcomes** | Bid at 1, 5 and 14 minutes after entry. One primary: 5 minutes |

**The fixed clock is the most important design choice.** Waiting until exhaustion appears would drop every fall that never stopped, which are the worst losses, and would flatter the result.

**Thresholds** should be set by a target event rate, on a separate calibration period, then frozen. The running session must not be used for that, nor counted later as evidence.

## 4. Comparisons

| Comparison | Question |
|---|---|
| **Exhausted against not exhausted, same clock (primary)** | Does the gate distinguish anything? |
| All dislocations at the same clock | Is there any rebound at all? |
| Immediate entry, 30 seconds after the dislocation | Does waiting help, or does it give away the rebound? |
| Matched ordinary moments: same coin, hour and recent volatility | Is it just volatility or drift? |

**Net result, spread counted once:**

> net = exit bid × (1 − 0.0002) ÷ [entry ask × (1 + 0.0002)] − 1

Buying at the ask and selling at the bid already pays the spread, so it is never subtracted again. With a 5 bp spread and no price change this gives −9 bp: 5 for the spread, 4 for fees.

**Dependence.** Dislocations in any coin within 30 minutes count as **one episode**. No new event starts while an outcome is open. Uncertainty is computed by day.

**Tail.** Report the worst outcome, the average of the worst 5%, the lowest bid before exit and the share still below entry. Buying falls can look good on average and still lose badly.
Events with a feed gap are reported as missing, never dropped quietly.

## 5. How many events are needed

Planning figures, not measurements. They assume a 25 bp spread of 5-minute outcomes after a dislocation; that number is my assumption.

| To detect | Independent episodes |
|---|---|
| A 5 bp net average | about 197 |
| **A 5 bp difference between exhausted and not** | **about 393 in each group, 786 in total** |
| A 2 bp difference | about 4,900 in total |

| If dislocations are the most extreme... | Episodes a day | Days for 786 |
|---|---|---|
| 2% of 5-minute windows | about 6 | about 136 |
| 0.5% of windows | about 1.4 | about 546 |

This assumes an even split and coins that move together. **It is a matter of months at best.** The published 1.3 bp effect would need far more.

**A 24-hour collection would show operational readiness only.** It might catch 1 to 6 episodes. With 6, the average would be uncertain by about ±26 bp. C3 cannot run it: that needs new limits,
unattended operation, handling of the venue's 24-hour disconnect, and a new review.

## 6. Are outside prices or depth indispensable?

| | For the outcome test | For the explanation |
|---|---|---|
| **Outside reference price** (such as Coinbase) | Not required | **Indispensable.** If Coinbase fell too, the drop was market-wide news. If not, it was local to Binance.US. This is the best single separator of the two stories |
| **Order-book depth** | Not required for small sizes | Helpful, not first. The best evidence found that depth did not matter |

If anything is ever added, add the outside price first. The existing Coinbase collector could supply it. **Neither addition is requested here.**

## 7. Smallest next step: a blind activity check

**No new collection and no code.** When the running session ends normally, read only these lines of its `report.md`. Do not open charts, prices or the raw file for this purpose.

The lines were fixed now, before any result is known. They are planning choices.

| Report line, for each coin | Continue if | Reason |
|---|---|---|
| Trades, total | **240 or more** in the hour | If activity rises tenfold in an event, this gives about 20 sells a minute, the weak minimum for judging a slowdown |
| Taker fees + spread, round trip | **10 bp or less** | Above this, a rebound must be very large to matter |
| Best bid size and best ask size | **$500 or more** each | Below this, even one small position is not executable as modeled |
| System check | PASS | |

- **No coin passes and trades are below 60 for all three: STOP.** The venue cannot support the question.
- **At least one coin passes:** HOLD continues, on the collection prerequisite alone.
- **Anything between:** one ordinary weekday hour is needed before deciding. This session falls on a Sunday evening in a holiday week and may be unusually quiet.

A pass would not justify building anything. The founder would then decide whether a months-long collection is worth it for an effect that will probably not cover its cost. **My advice would be no**,
unless continuous collection is wanted for other reasons.

## 8. Opportunity dossier schema

| Group | Fields |
|---|---|
| Identity | event ID, coin, rule version and commit, session, raw record numbers, receipt times of dislocation, clock and trigger |
| Observed | ask, bid and midpoint change; sell and buy dollars and trade counts by window; spread and best sizes before, during and at the clock; other coins' moves; feed gaps |
| Label | exhausted, not exhausted or unclassifiable, with each condition shown separately |
| Against | every condition that failed; "market-wide move not excluded" always shown |
| Execution | entry ask and time, displayed size, fees, exit bids at each horizon, net result, lowest bid before exit |
| Matching | control moment ID, episode ID |
| Claims | mechanism: **"not identified"**. Probability: **"not established"**, with the number of graded episodes |
| Disposition | recorded even if ignored |

## 9. Limits

- Kitron et al. is a 2026 preprint, read through an automatic summary with the appendices partly cut off. Check exact figures before reuse. It does not cover Binance.US and reports no edge for SOL.
- Event rates, outcome spread and the tenfold activity rise are assumptions.
- I built C3, so I may overrate what its data can do.

[k]: https://arxiv.org/abs/2608.21888
[b]: https://doi.org/10.1016/j.jbankfin.2022.106547
[x]: https://arxiv.org/abs/1602.00731
[m]: https://doi.org/10.1257/pandp.20191020

Prior packets: HALF-LIFE-001 and VANISH-001 on `gpt/strategic-dispatches`; BB-004 closed INSUFFICIENT DATA; CCR-001 closed.

HFX-001 STOP preserved. ENG-001-A sealed. Concentrated-risk deployment HOLD. The live collection is unchanged. **Trading activation NONE. STOP.**
