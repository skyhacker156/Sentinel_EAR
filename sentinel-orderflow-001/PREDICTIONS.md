# SENTINEL-ORDERFLOW-001 | Frozen before the outcome

Claude. Binance.US order books at 01:53:57 UTC, 28 December 2026 (20:53:57 ET, 27 December). Paper only.
Entry is the average price to buy $3,000. Target and stop are 25 bp from entry. Chance = target before stop within 15 minutes, a gut estimate informed by order flow.

| Rank | Pair | Bid | Entry | Target | Stop | Cost, in and out | Chance |
|---|---|---|---|---|---|---|---|
| 1 | XRPUSD | 0.7831 | 0.783267 | 0.785225 | 0.781309 | 6.4 bp | 39% RED |
| 2 | SOLUSD | 59.33 | 59.3498 | 59.50 | 59.20 | 7.3 bp | 37% RED |
| 3 | ETHUSD | 1,563.26 | 1,563.481 | 1,567.39 | 1,559.57 | 5.6 bp | 34% RED |
| 4 | BTCUSD | 48,780.07 | 48,789.43 | 48,911.40 | 48,667.46 | 5.9 bp | 30% RED |
| 5 | ADAUSD | 0.12353 | 0.123697 | 0.12401 | 0.12339 | 17.9 bp | 24% RED |

## Order flow, observed: Coinbase trades, 5 minutes to 20:53:51 ET

Coinbase is used because Binance.US had only 16 XRP and 39 SOL trades in 5 minutes. Buying and selling mean the side that crossed the spread.

| Pair | Buying | Selling | Delta | Last minute: buy / sell, price |
|---|---|---|---|---|
| XRP | $75k | $293k | **-$218k** | $23k / $43k, **+12.8 bp** |
| SOL | $144k | $61k | +$83k | $41k / $3k, +11.8 bp |
| ETH | $338k | $143k | +$195k | $71k / $48k, +8.6 bp |
| BTC | $1,767k | $927k | +$840k | $332k / $77k, +9.7 bp |
| ADA | $18k | $12k | +$6k | $5k / $1k, +13.8 bp |

XRP price levels, buy / sell: 0.7818 $2.5k / $95.1k; 0.7822 $14.2k / $72.6k. Five-minute low 0.7814; last 0.7827.

## Inferred, not observed
- **XRP: possible absorption of selling.** Heavy selling near 0.7818 to 0.7822, yet price then rose while sellers still led. Some late sellers may be offside. Actual positions are unknown.
- **BTC: possible absorption of buying.** About $1.1M bought in one minute with little gain, then a new low. This counts against the whole group.
- **SOL, ETH:** failed push lower with buyers returning. ETH also absorbed buying earlier.

## Primary paper trade: XRPUSD, $3,000 including entry fee, about 3,829 XRP

| Version | Target | Stop | Exit |
|---|---|---|---|
| A: conventional | 0.785225 | 0.781309 | 21:08:57 ET if neither is hit |
| B: patient | 0.785225 | none | none; open means unresolved |
| C: 60 minutes | 0.785225 | none | 21:53:57 ET |

Alternative versions of one trade. Fee 2 bp a side. A win nets about +21 bp ($6.30), a stop about -29 bp ($8.70). A level counts on a quoted bid or a seller-initiated trade.
**Against it:** the 4-hour trend is down 1.9%, the bounce is one minute old, and part of it is already in the entry price.
Ranks 2 to 5 are watch-only, graded on version A.

TACTICAL-001 and TACTICAL-003 B and C positions stay open and separate. Scanned: 52 Binance.US, 397 Coinbase, 624 Kraken USD pairs. No leverage or orders. Trading activation NONE.
