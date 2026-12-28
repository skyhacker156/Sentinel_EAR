# SENTINEL-ORDERFLOW-004 | Plan, fixed before fresh prices were viewed

Claude, 27 December 2026. Round-number criteria chosen by judgment. **Not blind:** I had seen tonight's earlier sessions, which is why a trend filter was suggested. No threshold was fitted to those results.

## A: original
ORDERFLOW-003 exactly as it ran (commit 5c4f50e: PLAN.md cd571c36..., observer.js f2fbb0a1...). First GREEN in the hunt is A's one paper trade.

## B: A's signal plus context
Monitored assets: the 40 busiest Coinbase USD pairs by 24-hour dollar volume, without stablecoins, plus the 18 order-flow coins. Change = 5-minute change in the bid-ask midpoint.

| Criterion | Definition | B requires |
|---|---|---|
| 1. Market direction | Median change: UP at +3 bp or more, DOWN at -3 bp or less, otherwise FLAT | not DOWN |
| 2. Assets advancing | Share with a change above zero | 50% or more |
| 3. Relative strength | Coin's change minus the median | 0 or more |
| 4. Persistence | Absorption or confirmation active, no exhaustion, cost 10 bp or less, at every 5-second check | 30 seconds or more without a break |

**B GREEN** = all four together. The first one is B's single paper trade. **YELLOW** = the signal is active but something is missing. **RED** = buying exhaustion. **GRAY** = no signal. Either approach may end in NO TRADE.

## Both
- Warm-up 5 minutes, hunt 15 minutes, then up to 15 minutes to finish any trade.
- Entry: average Binance.US price to buy $3,000 at the trigger. Targets 15, 25, 40 bp, stop 25 bp, 15-minute deadline, 2 bp fee a side, same exit rules as ORDERFLOW-003.
- Chance of target, set now. A: 52%, 38%, 20%. B: 54%, 40%, 22%. Break-even: 73%, 58%, 45%. All unfavorable.

## No-signal comparisons, never counted as trades
- **Clock baseline:** every coin with cost of 10 bp or less, entered every 3 minutes of the hunt whatever its signal.
- **Matched baseline:** every other such coin, entered at the same moment as A's or B's trade.

One session on one night cannot show that B is better than A.

No leverage or orders. Trading activation NONE.
