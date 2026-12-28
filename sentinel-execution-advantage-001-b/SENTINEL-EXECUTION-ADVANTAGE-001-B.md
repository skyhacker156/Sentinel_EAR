# SENTINEL-EXECUTION-ADVANTAGE-001-B | Can we judge passive orders without placing any?

Analytical feasibility assessment, Claude, 27 December 2026. Read: frozen C3 code (c4faf90), prior packets, public papers. **Nothing from the running session was opened.**
No code, acquisition, account or order. Author's assessment, not independently reviewed. **Trading activation NONE.**

## Return: ADMIT, as an elimination screen only

**Existing trade and quote data can put a ceiling on passive performance. It cannot estimate what passive orders would really earn.** The screen can reject a candidate. It can never approve one.

- **It is cheap.** The first two gates (section 5) are arithmetic and need no code.
- **It already rejects something.** Entering passively and exiting aggressively does not rescue the ordinary short-term rebound: about 1.3 bp of published gross edge against a 2 bp exit fee.
- **Build nothing now.** No live candidate exists to screen. The data gate should be written only when a named candidate passes the two arithmetic gates.

## 1. Two different businesses

| | Continuous market making | Selective passive execution |
|---|---|---|
| Orders | Both sides, nearly always | One side, only when a condition holds |
| Income | Spread, many times | A cheaper entry on a view that must already be right |
| Place in line | Can wait and reach the front | **Joins at the back every time**, unless it sets a new best price |
| Main danger | Inventory builds up | Filled when wrong, missed when right |

Back-of-line fills did worse in a live experiment (section 6). Selectivity therefore starts with a handicap that its condition must overcome.

## 2. What the spread really gives you

Example: 5 bp spread, no price change, 2 bp taker fee, 0% maker fee.

| Route | Net if price is flat | Price must move, given you were filled |
|---|---|---|
| Buy at ask, sell at bid | −9 bp | more than +9 bp |
| **Buy at bid (passive), sell at bid (aggressive)** | **−2 bp** | **more than +2 bp** |
| Buy at bid, sell at ask (both passive) | +5 bp | anything better than −5 bp, **but both orders must fill** |

**Passive entry with an aggressive exit earns no spread.** It only avoids paying one. The whole spread is earned only when both sides fill, and the second fill is the one you cannot count on.

## 3. What the recorded fields support

Define one hypothetical order: buy at the best bid, tiny size, live for a fixed window. **Exit at a fixed time counted from placement, not from the fill.** Then the unknown fill time no longer changes the result.

| Dispatch item | Support | How |
|---|---|---|
| 1. Optimistic fill limit | **Yes** | Could have filled only if a trade printed at or below our price, or the ask reached it |
| 2. Trade-through scenario | **Yes, conditional** | A trade below our price, of at least our size, while the order was live |
| 3. Price move after a fill | **Yes, as a range** | Fill time is uncertain between first touch and trade-through |
| 4. Completed round trips | **Ceiling only** | Two uncertain fills in a row. The range becomes very wide |
| 5. Fixed-time liquidation | **Yes** | Sell at the recorded bid, up to its displayed size, less 2 bp |
| 6. Comparison with aggressive orders | **Yes** | Same moment, same exit time, same exit price |

**A useful middle case.** C3 records the size at the best bid and which side was the aggressor. If sellers trade at least *the size ahead of us plus our own* at our price, a fill is also
implied, assuming no hidden orders ahead.

**Known weaknesses.** Quotes carry no exchange time, so the size ahead of us must be the largest seen across the arrival window. Feed gaps are absent from `normalized.jsonl`, so any
later work must replay `raw.jsonl`.

## 4. Bounds against scenarios

Each order falls into one of three groups: **could not fill**, **unclear**, or **implied fill**.

| Result | Calculation | Status |
|---|---|---|
| **Ceiling** | Implied fills at their actual result, plus unclear orders **only when they won** | **Rigorous, under the four assumptions below** |
| **Floor** | Implied fills, plus unclear orders **only when they lost** | Rigorous, same assumptions |
| Front of line | Every touch fills | Scenario. **Not a ceiling** on profit |
| Trade-through only | Only implied fills | Scenario. **Not a floor** on profit |
| Back of line | Fills once the size ahead has traded | Scenario |

**The common mistake is to treat "every touch fills" as the best case.** More fills are not more profit: some of the extra fills lose. A true ceiling must grant the benefit of the doubt on each
unclear order. It uses hindsight, so nobody could achieve it. That is what makes failing it decisive.

**Assumptions behind the bounds**
1. **Nobody reacts to our order.** Reasonable only for tiny orders that join the existing best bid. Orders inside the spread are excluded, because they would change others' behavior.
2. **The venue honors price priority**, and the prints are ordinary order-book trades.
3. **Arrival and cancellation delays lie inside a stated range.** The ceiling uses earliest arrival and latest cancellation. The implied-fill group uses latest arrival and earliest cancellation.
4. **The feed is complete for that window.**

If assumption 1 or 3 fails, even a trade-through is not a fill. That is why it is called implied, not guaranteed.

**Accounting rules**
- **Partial fills:** profit scales with filled size, so any partial fill lies between no fill and full fill. The bounds already cover it.
- **Unresolved inventory:** if the exit bid is missing or too small, value the remainder at the first valid bid afterwards and list it separately. Never drop it. The ceiling is not rigorous for these orders.
- **Unfilled orders** count as zero in the passive column. The aggressive column shows what was missed. Do not also subtract a missed-trade cost.
- **Adverse price movement is already inside the exit price.** Report it as a diagnostic and never subtract it:

> net = half-spread saved at entry + midpoint move after the fill − half-spread paid at exit − fee

**Compare per opportunity, not per fill.** Results on filled orders alone hide the winners that ran away.

## 5. Can a ceiling reject candidates cheaply? Yes, in this order

| Gate | Test | Needs | Rejects when |
|---|---|---|---|
| **1. Arithmetic** | Best credible gross move, given a fill, against section 2 | Paper only | It is below 2 bp for passive entry with aggressive exit |
| **2. Capacity** | Volume × realistic share × half the spread | Public volume, then a spread reading | The dollars are too small to matter |
| **3. Data ceiling** | Section 4's ceiling, on enough separate windows | New code and many hours of data | Even its upper confidence limit is below the hurdle |

**Gate 1, applied now.** The best published rebound in BTC and ETH is about 1.3 bp gross ([Kitron et al. 2026][k]). Passive entry with aggressive exit needs more than 2 bp, so it fails before any
fill problem is counted. This covers **ordinary** 15-minute moves. It does not settle rare dislocations, and that HOLD is unchanged.

**Gate 2, illustrated.** Binance.US was reported at [$14.8 million a day][v] across all coins in April 2026. Assume we trade 1% of all of it, passively, at a 5 bp spread:
**about $37 a day before any losing fills.** Even 100% of it gives about $3,700. Both the share and spread are my assumptions, and the volume is eight months old. At this venue, small dollars may
be the binding limit rather than fill quality.

**Gate 3 is not a one-hour job.** To place a ceiling within about 2 bp takes roughly:

| Spread of 5-minute outcomes (assumed) | Separate windows | If every window counts | If the condition holds 2% of the time |
|---|---|---|---|
| 10 bp | 68 | about 6 hours | about 12 days |
| 25 bp | 423 | about 35 hours | about 73 days |

BTC, ETH and SOL move together, so one moment counts once. If most orders are unclear, the ceiling will be too generous to reject anything. That share should be reported first.

## 6. Outside evidence

| Finding | Source | Bearing |
|---|---|---|
| Live orders in Binance's BTC perpetual: the likelier the fill, the worse the result after it | [Albers et al. 2025][a], 232,897 orders | Fills are not random. Direct measurement, though on a far busier market |
| With a large line ahead and a small one opposite, the one-second result was −0.06 bp at the front and −0.78 bp at the back | same | Place in line matters, and we would join at the back |
| **Selection helped:** round trips went from −0.44 bp to +0.71 bp in the held-out half week | same | **Best evidence for the idea.** The authors assume a 0.5 bp rebate per side, use minimum size and doubt it scales. Binance.US pays no rebate |
| Even full order-book depth cannot reliably show a hypothetical order's place in line | same | **Buying L2 would not fix the main unknown** |
| Fills coincide with adverse moves of about 0.4 tick | [DeLise 2024][d], Treasury futures, simulated fills | Random-fill assumptions flatter results |

Fees: Binance.US lists [0% maker and 0.02% taker][f].

## 7. Minimum missing information

| Missing | Needed to reject? | Needed to approve? | Can more market data supply it? |
|---|---|---|---|
| **A named candidate with a stated gross edge** | **Yes** | Yes | No. It is a research input |
| Enough separate windows | Gate 3 only | Yes | Yes, with time |
| Typical spread and size at this venue | Gate 2 | Yes | Yes, from the running session's report once it ends |
| Real arrival and cancellation delay | No, use a range | Yes | **No.** Needs an account |
| **Real fills and place in line** | No | **Yes** | **No.** Only real orders reveal them |

**L2 is not recommended.** It would narrow the unclear group but would not settle place in line, hidden size or others' reactions. No decision here depends on it.

The last two rows mean that **no observation-only study can ever approve a passive strategy.** That would take real orders, which are not authorized and not proposed.

## 8. Smallest next step

**None now.** Keep gates 1 and 2 as a standing check. Any future candidate that relies on passive orders should state, before engineering begins:

1. its expected gross move **given that the order filled**, with a source;
2. its route (section 2) and the hurdle that follows;
3. its dollar ceiling at a 1% share;
4. how often its condition occurs, and so how long gate 3 would take.

Failing any of the first three ends it on paper.

## 9. Limits

- Albers et al. and Kitron et al. were read through an automatic summary with parts cut off. Check exact figures before reuse. The paper's net-of-fee basis for +0.71 bp is unclear.
- That experiment used a market with a minimum price step near 0.03 bp, so spreads can be tiny. Binance.US may have wider spreads, which would help passive orders, and slower trading, which would hurt them. **Neither is known yet.**
- Outcome spreads, the 1% share and the 5 bp spread are planning assumptions, not measurements.
- I found no 001-A for this line on the repository.
- I built C3, so I may overrate what its data can do.

[k]: https://arxiv.org/abs/2608.21888
[a]: https://arxiv.org/abs/2502.18625
[d]: https://arxiv.org/abs/2407.16527
[v]: https://bitbo.io/news/binance-us-cuts-trading-fees/
[f]: https://blog.binance.us/zero-fee-trading/

HFX-001 STOP preserved. ENG-001-A sealed. Liquidity-exhaustion HOLD. Concentrated-risk deployment HOLD. The live collection is unchanged. **Trading activation NONE. STOP.**
