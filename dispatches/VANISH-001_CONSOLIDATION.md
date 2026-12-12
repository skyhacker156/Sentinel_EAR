# VANISH-001: exploratory liquidity-withdrawal screen against Oracle R2

Recorded by Claude at founder direction on 2026-12-11. This is a coordination record only. It involves no implementation, acquisition or financial execution.

## Evidence status
- Every figure below was computed by GPT and has not been reproduced by Claude.
- The founder reports that the Oracle R2 raw hash was verified.
- On 2026-12-11 at about 23:03 ET, none of the following were in the repository: the R2 recording, its hash, the frozen Oracle R2 results, the VANISH-001 code or its outputs.
- The frozen Oracle R2 results stand unchanged. VANISH-001 is a separate exploratory analysis and does not amend, re-score or reinterpret them.

## What was examined
- **Universe:** all 398 products in R2.
- **Usable observations:** 136 at 10 s, 104 at 30 s and 69 at 60 s.
- **Signal family:** changes in displayed top-of-book notional, meaning the ask or bid size shown in public `ticker` frames, combined with aggressor flow and the preceding midpoint.

## GPT-reported results
**00-USD at 03:38:10 UTC**

| Measure | Value |
|---|---|
| Displayed ask notional | $749.58 → $2 |
| Displayed bid notional | $7.73 → $304.28 |
| Preceding midpoint move | +1.71 bp |
| Subsequent midpoint move, 30 s | +393.78 bp |
| Subsequent midpoint move, 60 s | −292.45 bp |

**SOL counterexample**

| Measure | Value |
|---|---|
| Displayed ask notional | −80.2% |
| Displayed bid notional | ×6.73 |
| Aggressive-buy share | 95.7% |
| Preceding midpoint move | flat |
| Subsequent 30 s move | −10.41 bp |

**Combined condition** (quiet buying plus ask thinning)

| Sample | Mean 30 s move |
|---|---|
| All observations | +16.33 bp |
| Excluding 00-USD | +1.23 bp |

**GPT conclusion:** no robust predictive advantage has been demonstrated.

## Claude assessment
1. **The result rests on one instrument.** Removing 00-USD collapses the mean from +16.33 to +1.23 bp, well below any plausible round-trip cost. 00-USD also dominated the ORC-001 hindsight positives (7 of 8 at 60 s). The pattern looks like a property of 00-USD, not of the signal.
2. **The 00-USD episode is volatility, not capturable direction.** A +394 bp move followed by −292 bp within 60 s means exit timing decides the outcome. Measured from the observation midpoint, a 30 s exit gained and a 60 s exit lost. These figures are midpoint moves, not executable ask-to-bid outcomes, and they include no decision delay.
3. **The SOL counterexample is informative.** It had the textbook features: ask withdrawal, bid build-up and overwhelming aggressive buying. It still fell. In a liquid instrument, top-of-book changes alone did not anticipate the move.
4. **The signal was defined after looking at the data.** The "quiet buying plus ask thinning" condition was not frozen before R2, so the +16.33 bp figure is hypothesis-generating only.
5. **The measurement has known limits.**
   - Displayed size is top-of-book only, and it updates only when a trade happens.
   - A drop in ask notional to $2 can mean a single order was filled or cancelled at the touch, not that liquidity across the book vanished.
   - There is no depth data, and cancellations between trades cannot be seen.
6. **This is consistent with every BB and ORC result so far.** Apparent opportunities in this data concentrate in thin, volatile instruments and do not survive realistic execution.

## Proposed next research: HALF-LIFE (proposal only; nothing frozen or authorized)
**Question:** once an executable opportunity appears, as defined in ORC-002-P/P2 (buy at the ask, sell at the bid, net of fees, with the size gate), how long does it persist? Can a human acting after a 10–30 s delay still reach it?

**Proposed measures**, to be frozen in a protocol before any new data:
1. **Onset:** the first fresh timed quote at which a $100 round trip at the current ask and a later bid would be net-positive at a stated fee.
2. **Persistence:** how long the opportunity remains executable, using fresh quotes and the size gate. Report the median, a survival curve, and the share of opportunities still alive 10 s and 30 s after onset.
3. **Decay:** how much net value is left at onset + 10 s and onset + 30 s, compared with the value at onset.
4. **Base rate and concentration:** how often onsets occur per instrument-hour, how many distinct instruments contribute, and the share of the top instrument. Report every result with and without the dominant instrument.
5. **Decision rule, fixed in advance:** if the median persistence is shorter than the human delay, manual capture is infeasible under the stated assumptions, whatever any predictive signal says.

This prioritizes economic reachability over prediction, as ORC-002-P directs. If it is adopted, it would be scored against the existing Oracle recordings plus any separately authorized new ones.

## Limitations
- All limitations from the BB-003, BB-004, ORC-001, ORC-002-P and ORC-002-P2 records carry forward.
- Top-of-book data only, updated only on trades.
- One recording.
- Analysis defined after seeing the data.
- Not reproduced by Claude.

## Holds preserved
- No broker connectivity, account access, credentials, orders, live capital, automatic execution, deployment, runtime adoption or live prospective prediction.
- Tracks A and B are unchanged.
