# SENTINEL-ORDERFLOW-003 | Plan, fixed before the session

Claude, 27 December 2026. **The ORDERFLOW-002 signals are used unchanged** (commit 7d0192b, CRITERIA.md SHA-256 eef75f6b...). This file only adds states, the trigger and grading.

**Observer:** temporary script in one browser tab. Public Coinbase trades for flow, public Binance.US 20-level books for prices. Nothing is stored after the tab closes. It checks every coin every 5 seconds.
Flow needs 3 minutes of history, so hunting starts 3 minutes after launch and lasts 15 minutes.

| State | Rule |
|---|---|
| RED, invalidated | Buying exhaustion is active |
| GREEN, triggered | Selling absorption or buying confirmation is active, no exhaustion, and round-trip cost on $3,000 is 10 bp or less, **on two checks in a row** |
| YELLOW, developing | Measurable, and the flow part of absorption or confirmation is met, but not all of the GREEN conditions |
| GRAY, surveillance | Everything else, including too little volume to measure |

**Entry:** the first GREEN during the hunt becomes the one primary paper trade, automatically, at the average Binance.US price to buy $3,000 at that moment. If two trigger in the same check, the list order decides:
BTC, ETH, SOL, XRP, ADA, DOGE, LINK, ZEC, HYPE, XLM, HBAR, SUI, BNB, LTC, AVAX, NEAR, BCH, PEPE. **No GREEN means NO TRADE.**

**Exit:** targets 15, 25 and 40 bp above entry, one shared stop 25 bp below, 15-minute deadline. A level counts when the best bid reaches it. Targets exit at the target price. Stops and expiries exit at the average price to sell $3,000 then. Fee 2 bp a side.

**Chance of target, set now for any GREEN trade:** 15 bp 52%, 25 bp 38%, 40 bp 20%. Subjective. All are below break-even (73%, 58%, 45%).

**Shadows:** the first YELLOW, RED and later GREEN for each coin whose cost is 10 bp or less, plus every such coin at the start of the hunt (GRAY baseline). Same entry and exit rules. Never counted as trades.

The trade is chosen by rule, so I cannot pick it after the fact. I will commit it to Git as soon as I see it and report the delay.

No leverage or orders. Trading activation NONE.
