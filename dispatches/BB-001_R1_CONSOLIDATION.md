# BB-001-R1 — acquisition consolidation

Recorded by Claude at founder direction on 2026-12-11. This is a coordination record only: it changes no collector code, runs no new acquisition and makes no predictive claim.

## Basis
- Authorization: FD-BB001-R1 ([BB-001_FD-BB001-R1.md](BB-001_FD-BB001-R1.md)), recorded at c29c6071a56d846292014c541efb9317dfd1d5ba
- Candidate: 49218d8d7f0c5685e8a6654db4f27ee9e85b8010
- Independent verification: 34247b422c2b40a0c961e35a0712b434f12de379 (offline PASS)

## Acquisition status: COMPLETED (founder-executed, founder-reported)
| Measure | Value |
|---|---|
| Products discovered | 847 |
| USD pairs | 497 |
| Available quotes | 398 |
| Requests | 995 |
| HTTP 429 responses | 0 |

Arithmetic check: 995 requests = 1 inventory request + 497 candle requests + 497 ticker requests. That means every USD pair was requested once for candles and once for a quote. No request was retried after a 429, and no run limit cut the sequence short.

There is no quote for 99 USD pairs (497 − 398). Those rows keep their recorded `ticker_state`, and their quote fields are left blank, not imputed.

Claude has not received the outputs (`board.csv`, `anomalies.json`, `summary.txt`), their SHA-256 hashes or the exit code. They are not committed here. The figures above come from the founder and have not been checked against the files.

## Preserved exploratory research candidates (frozen before R2 outcomes)
**PONS, GRASS, SYRUP, PROS, QNT**

These five are recorded now, before any R2 outcome is known, so that later results cannot be used to choose or reorder them.

They are exploratory observations from one snapshot. They are not signals, forecasts, rankings for action or trade candidates. This record does not say which anomaly category each name came from; the returned `anomalies.json` is the authority for that.

## Limitations
1. **One snapshot.** The data is one snapshot at a single cutoff, with no repetition and no out-of-sample period.
2. **Quotes trail the candles.** All tickers were fetched after all candles, so each quote can lag the cutoff by minutes. `ticker_at` records each quote's time.
3. **Missing quotes.** 99 of the 497 USD pairs have no usable quote.
4. **Incomplete bars on thin pairs.** Coinbase omits candles for minutes with no trades, so thinly traded pairs can have fewer than 65 bars and blank metrics. Thin pairs also make the ranks noisy at the extremes: one trade can move a 5m return or the relative volume.
5. **Many comparisons.** Ranking about 500 pairs across 7 categories will put some names at the top by chance alone.
6. **Narrow venue and data.** The data covers one venue (Coinbase Exchange), public data only, and USD quote pairs only. Product status and trading_disabled are recorded but were not used to filter.
7. **Live behaviour of the collector.** It was verified offline only. Its live behaviour is known only through this founder-reported run.

## Holds preserved
- No broker connectivity, account access, orders, live capital, automatic execution, deployment or runtime adoption.
- Track A (P2 HOLD) and Track B (P3) are unchanged.
- Nothing in BB-001 authorizes a trading decision.

## Next
R2 outcome assessment of the preserved candidates when the founder authorizes it. Not authorized here.
