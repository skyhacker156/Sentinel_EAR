# SL-PT-001: First Genuine Crypto Universe Scan, Finding Record

**Scan:** `scan_2026-11-29T031613Z_d1660a` (Founder machine, D12).
**Source:** `LIVE_READ_ONLY_PAPER`.
**`scan_report.json` SHA-256:** `a8ab12f63a23679ec283fe5a39f3d2a88ddfa439b0bf94bee14e4b0a0b75f556`. It matches the `SHA256SUMS.txt` written by the scanner.
**Analysis by:** Claude, 2026-11-29. It is author analysis, not independent verification.
**The original scan is retained unmodified.** Nothing below re-scores or re-ranks it.

## 1. Result

**`INSUFFICIENT_COVERAGE`. This is an acquisition finding, not an absence of opportunity.**

| | |
|---|---|
| Crypto assets listed by Alpaca | 73 |
| Not USD-quoted (USDC, USDT or BTC quote currency) | 37 |
| Eligible USD spot | 36 |
| Valid observations | 15 (41.7%; the minimum is 50%) |
| Stale quote (older than 15 s at cutoff) | 14 |
| Quote rejected as "future" | 6 |
| Incomplete bars (PAXG/USD: last bar 03:10, quote 351 s old) | 1 |
| BTC/USD reference | unavailable, so the population could not be ranked |
| Acquisition | 4 requests; latency 235 ms min / 1,063 ms median / 1,187 ms max; scan wall time 3.25 s |
| Bars | 1-minute bars, 5-hour window; pagination COMPLETE (2 pages); 0 conflicts; 0 invalid |

## 2. Cause of the six "future" rejections: an acquisition-timing defect in Sentinel

**Mechanism.** The information cutoff was fixed at the **start** of acquisition, 03:16:13.749Z. The latest-quotes request ran about 2.6 s later, at the end. Quotes updated during those seconds carried timestamps after the cutoff, and were rejected as future observations.

| Symbol | Quote time minus cutoff |
|---|---|
| BTC/USD | +0.984 s |
| ETH/USD | +0.009 s |
| SUSHI/USD | +0.216 s |
| SOL/USD | +1.900 s |
| TRUMP/USD | +2.627 s |
| LINK/USD | +2.656 s |

**Clock skew is not the explanation.** The server `Date` headers were 03:16:14 for the first response and 03:16:16 for the quotes response. That is consistent with the local clock to within the 1-second resolution of the header.

**Consequence.** BTC/USD, the relative-strength reference, was among the rejected quotes, so the whole population became unrankable.

**Correction (EAR-0011).** The information cutoff is now taken when acquisition **ends**. A quote stamped after the end of acquisition is still rejected. Each response also records its local receive time, and the scan reports a `clock_skew` assessment. Pre-flight quote age is measured when the quote arrives.

**No threshold was changed:** quote age stays at 15 s, minimum coverage at 50%, and the cost and spread limits are unchanged.

## 3. The 14 stale quotes are a market condition, not a defect

Age at the cutoff:

| Symbol | Age (s) |
|---|---|
| BONK | 16.3 |
| USDG | 22.6 |
| FIL | 24.2 |
| BAT | 27.8 |
| UNI | 32.4 |
| USDC | 33.3 |
| XTZ | 34.0 |
| DOT | 35.4 |
| ARB | 36.8 |
| AAVE | 45.2 |
| YFI | 47.4 |
| USDT | 47.7 |
| AVAX | 49.2 |
| RENDER | 49.2 |

On Alpaca's crypto feed, Saturday 22:16 ET, these quotes had not updated for longer than the 15-second freshness limit. They stay excluded. The finding is that **coverage on this venue at this hour depends on how often quotes update.**

## 4. Economic conditions among the 15 valid instruments

These were recorded before ranking and are valid observations, sorted by cost burden:

| Symbol | Spread (bp) | Round-trip cost (bp) | rv30 (bp) | Burden | Top-of-book liquidity |
|---|---|---|---|---|---|
| SKY | 17.8 | 67.8 | 74.0 | **0.92** | $6.5k |
| PEPE | 29.6 | 79.6 | 71.0 | 1.12 | $363 |
| ONDO | 50.4 | 100.4 | 84.6 | 1.19 | $26.6k |
| WIF | 28.5 | 78.5 | 62.0 | 1.27 | $14.2k |
| SHIB | 28.1 | 78.1 | 49.8 | 1.57 | $99 |
| CRV | 20.1 | 70.1 | 44.5 | 1.58 | $1.8k |
| LDO | 46.7 | 96.7 | 59.9 | 1.61 | $16.4k |
| BCH | 64.4 | 114.4 | 52.1 | 2.19 | $6.8k |
| HYPE | 47.8 | 97.8 | 43.6 | 2.25 | $48.0k |
| GRT | 34.6 | 84.6 | 31.9 | 2.65 | $338 |
| ADA | 34.8 | 84.8 | 31.3 | 2.71 | $12.4k |
| DOGE | 30.4 | 80.4 | 23.0 | 3.49 | $14.2k |
| POL | 46.5 | 96.5 | 27.5 | 3.52 | $19.0k |
| LTC | 56.9 | 106.9 | 28.5 | 3.75 | $2.9k |
| XRP | 38.3 | 88.3 | 20.7 | 4.26 | $3.9k |

**Observations:**
- **Costs:** spreads of 18–64 bp on top of 50 bp of taker fees give round-trip costs of **68–114 bp**.
- **Cost burden:** 14 of the 15 have a burden above 1, meaning the estimated cost exceeds a typical 30-minute move. Only SKY/USD (0.92) would have passed the burden limit.
- **Thin books:** PEPE, SHIB, GRT and CRV show less than $2k at the top of the book.
- **Volume:** relative volume is undefined (NaN) or 0 for 14 of 15 instruments. The previous 45 minutes of 1-minute bars showed **zero volume**, so volume-based features are uninformative on this feed at this hour. This is recorded as a data limitation; no feature was changed.

**Economic lens** (required favourable move of the bid, in bp, at taker 25 bp per leg, with the spread unchanged). These are research scenarios, not authorised sizes:

| Symbol | Break-even | $1 @ $25 | $1 @ $150 | $1 @ $1,000 | $1 @ $3,000 | $3 @ $3,000 |
|---|---|---|---|---|---|---|
| SKY | 68.1 | 470.8 | 135.2 | 78.2 | 71.4 | 78.2 |
| CRV | 70.5 | 473.3 | 137.6 | 80.5 | 73.8 | 80.5 |
| WIF | 78.9 | 482.1 | 146.1 | 89.0 | 82.3 | 89.0 |
| PEPE | 80.0 | 483.2 | 147.2 | 90.1 | 83.4 | 90.1 |
| DOGE | 80.7 | 484.0 | 148.0 | 90.8 | 84.1 | 90.8 |

**Reading:**
- At $3,000, $1–$3 net needs roughly a **0.7–0.9% favourable move** before any edge is considered.
- At $25 to $150, $1 net needs **1.4–4.8%**.
- Observed 30-minute volatility of 0.2–0.85% is **not** expected favourable movement.
- **On this observation, small fixed-dollar targets were not economically reachable at small sizes on this venue.**

That is one observation at one hour on a Saturday night. It is not a general conclusion.

## 5. What follows

- **Follow-up (D12a):** run at or after 03:53Z. It records 5/15/30-minute outcomes for the 15 valid instruments, which are all EXCLUDED in this scan. The scan file is not modified.
- **A second scan, with the cutoff defect corrected,** needs separate Founder authorisation (**D12-R**). Expected change: the 6 quotes rejected as future would be admitted, so coverage would be about 21/36 (58%) and the population rankable. Exclusion on cost burden would still dominate unless market conditions differ.
- **No threshold changes** are proposed on the basis of one observation.
