# SENTINEL-ORDERFLOW-002 | Predictions, frozen before the outcome

Claude. Criteria were fixed earlier in CRITERIA.md (commit 7d0192b). Flow read at 21:11:59 ET, entry quotes at 21:12:09.8 ET, 27 December 2026.

**No coin met a buy signal.** The top pick is labeled "no signal" and is taken only because the round requires one primary trade.

## Order flow, observed on Coinbase

| Rank | Pair | 3-min buy / sell | Imbalance | Price, 3 min | Last 60 s imbalance, price | Setup | Points |
|---|---|---|---|---|---|---|---|
| 1 | BTC | $1,917k / $4,506k | -0.40 | -6.2 bp | -0.45, +0.4 bp | **No signal.** Near absorption: needed -3 bp or better | 0 |
| 2 | SOL | $39k / $6k | +0.75 | +1.7 bp | +0.59, +8.4 bp | Not measurable: under $50k | 0 |
| 3 | XRP | $17k / $38k | -0.39 | -8.9 bp | -0.30, +1.3 bp | No signal | 0 |
| 4 | ETH | $219k / $90k | +0.42 | -10.1 bp | +0.44, +0.5 bp | **Buying exhaustion** | -2 |
| 5 | HYPE | $1k / $8k | -0.79 | -2.9 bp | -0.98, -4.3 bp | Not measurable, and **ineligible**: cost above 10 bp | - |

Only four coins met the cost limit. HYPE fills fifth place for completeness.

## Execution, Binance.US, $3,000 orders

| Rank | Pair | Bid | Entry | Target +25 bp | Stop -25 bp | Cost, in and out | Chance of target in 15 min |
|---|---|---|---|---|---|---|---|
| 1 | BTCUSD | 48,684.16 | 48,689.02 | 48,810.74 | 48,567.30 | 6.4 bp | 34% RED |
| 2 | SOLUSD | 59.44 | 59.46 | 59.61 | 59.31 | 7.4 bp | 35% RED |
| 3 | XRPUSD | 0.7825 | 0.782729 | 0.784686 | 0.780772 | 6.9 bp | 31% RED |
| 4 | ETHUSD | 1,561.97 | 1,562.274 | 1,566.18 | 1,558.37 | 7.1 bp | 27% RED |
| 5 | HYPEUSD | 68.95 | 69.00 | 69.17 | 68.83 | 11.3 bp | 24% RED |

Rank follows the frozen rule, not the chance column.

## Primary: BTCUSD, $3,000, three parallel targets

Same entry 48,689.02, same stop 48,567.30, same deadline 21:27:10 ET.

| Version | Target | Net if hit | Net if stopped | Break-even* | Chance of target | Color |
|---|---|---|---|---|---|---|
| T15 | 48,762.05 | +11 bp | -29 bp | 73% | 50% | ORANGE |
| T25 | 48,810.74 | +21 bp | -29 bp | 58% | 34% | RED |
| T40 | 48,883.78 | +36 bp | -29 bp | 45% | 17% | RED |

*If the trade always reaches one side. All three are below break-even, so all three are expected to lose on average.

A level counts on a quoted bid or a seller-initiated trade. Expired versions exit at the last seller-initiated trade before the deadline. Alternative versions of one trade, not three trades.
Ranks 2 to 5 are watch-only.

Earlier patient-holding positions (TACTICAL-001, TACTICAL-003, ORDERFLOW-001) are unchanged and separate.
Scanned: 52 Binance.US, 398 Coinbase, 624 Kraken USD pairs; order flow read for 18. No leverage or orders. Trading activation NONE.
