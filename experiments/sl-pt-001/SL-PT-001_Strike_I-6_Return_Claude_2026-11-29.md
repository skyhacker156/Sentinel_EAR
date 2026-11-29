# SL-PT-001 Strike I-6 Return: Resilient Market Contact

**Date:** 2026-11-29 · **Author:** Claude · **Base:** `7dcae5d` + EAR-0011 · **Patch:** EAR-0012 (not pushed)
**Boundary:** offline only. No network, credentials, orders or push. The original scan `scan_2026-11-29T031613Z_d1660a` (SHA-256 `a8ab12f6…f556`) is retained unmodified. All results here are author-reported, not independent verification.

## 1. EAR-0011 verification (§3)

| Requirement | How it holds | Test |
|---|---|---|
| Information cutoff at acquisition completion | `cutoff_ns = clock()` is taken after the last response, including the dedicated BTC/USD refresh | `test_quotes_arriving_during_acquisition_are_not_future`, `test_async_batches_and_pages` |
| Response receipt times | Every response records `received_ns` | `test_true_future_and_receipt_times` |
| Quote freshness evaluated consistently | Every quote's age is measured against the **single** cutoff. Quotes from earlier batches therefore count as slightly older, which is conservative. Pre-flight measures age at arrival | `test_async_batches_and_pages` (3 batches × 2 pages, 0.7 s per request) |
| Completed candles only | Bars come from a window ending at the minute **before** acquisition began. A candle the venue returns with `t ≥ end` (still forming) is now **set aside and counted** (`forming_candles_dropped`). Previously it would have voided the whole symbol as off-interval. The radar's own rule (bar admitted only if t + 60 s ≤ cutoff) is unchanged | `test_forming_candle_dropped` |
| Clock-offset assessment | `clock_skew` compares local receipt time with the server `Date` header; outside −1 s…+3 s it is flagged `CLOCK_SKEW_SUSPECTED` | `test_clock_skew_evidence` |
| Genuine future still inadmissible | A quote stamped after the cutoff is still rejected, and the attempt is attributed to `SENTINEL_OR_LOCAL_CLOCK` | `test_true_future_still_rejected`, `test_true_future_and_receipt_times` |
| No look-ahead | Bars end before acquisition starts; quotes are only those received before the cutoff; outcomes are measured from the cutoff and from the decision deadline. Moving the cutoff later can only make quotes older; it cannot admit later market information | (all of the above) |

## 2. Bounded acquisition session (§4)

**Command:** `preflight session --live-read-only`.

**Limits:**
- At most **5 attempts** and at most **300 s** in total.
- Attempts start **at least 60 s apart**, with no requests during the wait.
- The first attempt starts immediately, and no attempt starts after the deadline.
- The CLI refuses more than 5 attempts, an interval under 30 s, or a duration over 300 s.

**Each attempt is a complete, independent scan.** It has its own cutoff, population record ID, coverage, exclusions, result and terminal snapshot. **Nothing is merged across attempts.** The session stops at the first rankable scan (`OPPORTUNITIES` or `NO_QUALIFYING_OPPORTUNITY`) or when it reaches a limit. Every attempt is written to disk.

**Politeness (`PoliteTransport`).** It is GET-only, and the guard is unchanged. Transient results are retried at most twice:
- the retried classes are rate-limited, 5xx, unreachable, uncertain and incomplete responses;
- waits follow `Retry-After`, otherwise `X-RateLimit-Reset`, otherwise 2 s then 4 s;
- each wait is capped at 30 s and never runs past the session deadline;
- when `X-RateLimit-Remaining` drops to 3 or below, it waits for the reset.

All retries and waits are recorded in `rate_limit_and_retry_events`. Each attempt makes about 6 requests, against the 200 requests per minute allowed on the free market-data plan and on the trading API.

**Attribution** of each attempt, with the evidence attached:

| Label | When it applies |
|---|---|
| `ALPACA_CONNECTIVITY_OR_API` | non-OK responses or incomplete pagination |
| `SENTINEL_OR_LOCAL_CLOCK` | future-dated quotes or suspected skew |
| `FEED_LIMITATION` | stale or missing quotes, or an unavailable reference |
| `MARKET_CONDITIONS` | a valid scan with no qualifying opportunity |
| `NONE` | a valid scan with opportunities |

## 3. Reference instrument (§5)

**Dedicated refresh.** A separate BTC/USD latest-quote request runs **immediately before the cutoff**. Its quote is used only if it is a valid quote and is not older than the batched one. The report records which was used: `batched`, `refreshed` or `none`.

**If BTC/USD is still unavailable:**
- the partial population is retained, and the failure is recorded;
- no BTC price is invented or substituted, and **no Radar ranking is issued**;
- if the session ends without a rankable attempt, `session_report.json` carries a **"DESCRIPTIVE ECONOMIC ASSESSMENT – NOT A RADAR RANKING"** for the valid instruments of the last attempt.

**The refresh is not expected to fix staleness.** Alpaca's latest-quote endpoint "returns the latest bid and ask prices for the crypto symbols provided". A dedicated request helps only if the quote **changed** during acquisition, as it did for BTC/USD (+0.98 s) in the first scan. It cannot freshen a quote that has not updated.

## 4. Layer A / Layer B (§6): proposed distinction, canonical scoring unchanged

| | Layer A: broad observation (PROPOSED, descriptive) | Layer B: execution-grade eligibility (canonical, unchanged) |
|---|---|---|
| Admits | every eligible instrument, whatever its quote age | only fresh (≤ 15 s), complete, valid, cost-bounded instruments |
| Records | completed bars, zero-volume bar count, quote age, spread | the Radar metrics, setups, score and rank |
| Authority | **none:** no ranking, no proposal, no execution | the ranking and the population record |
| Where | `layer_a_observation` in each attempt report, with `execution_grade` showing the Layer B status | `scan` / `population_record` |

Layer A only reports what was measurable. It does **not** change any canonical status, threshold or score. A test checks that a stale instrument appears in Layer A with its age while staying `NO_VALID_DATA` and unranked. Admitting any Layer A observation into scoring would need a separate, explicit Founder decision.

## 5. Alpaca-specific assessment (§7)

**Official documentation:**
- **Source:** "Since Alpaca now executes all crypto orders in its own exchange, the v1beta3 crypto market data endpoints no longer distribute data from other providers, but from Alpaca itself." `latest/quotes` on the `us` location is therefore Alpaca's own book, **not** a consolidated multi-exchange quote.
- **Zero-volume bars:** "Crypto bars contain quote mid-prices. Due to the volatility of some currencies, including lack of trade volume at any given time, we include the quote midpoint prices in the bars". Also: "If in a bar no trade happens, the volume will be 0, but the prices will be determined by the quote prices."

  So the first scan's zero-volume bars (14 of 15 instruments) are **actual inactivity on Alpaca's venue**: the bars are derived from quotes. Volume features (`relvol`) carry no information on this feed when nothing trades.
- **Streaming:** "Crypto Data API provides websocket streaming for trades, quotes, orderbooks, minute bars and daily bars." Streaming delivers each change as it happens, but it **cannot create updates the book does not make**, and the stdlib has no websocket client. It is deferred: it would need a dependency and more design. **Not adopted.**
- **Other locations:** the stream lists "us - Alpaca US, us-1 - Kraken US, eu-1 - Kraken EU". That is an alternative data source. Under §13 it is **not** adopted silently; it needs a separate evaluation and Founder decision.
- **Rate limits:** "The Market Data APIs (eg get_bars, get_quotes, etc) have a default rate limit of 200 calls/min", and the trading APIs have their own 200 calls/min.

**What only the bounded session can answer** (empirical, pending your run):
- **Batched vs individual freshness:** compared directly through the BTC/USD batched vs refreshed timestamps in each attempt.
- **Inactivity by instrument and regime:** measured by each attempt's quote-age distribution and Layer A ages. A session at a busier hour, such as a weekday during US hours, is the regime comparison.

## 6. Economic discrimination (§8)

Unchanged:
- spread ≤ 50 bp;
- top-of-book liquidity ≥ $2k;
- cost burden ≤ 1;
- setup required;
- quote age ≤ 15 s;
- minimum coverage 50%.

A valid scan with zero qualifying opportunities is a successful observation.

## 7. Standing

| | |
|---|---|
| New suite | **207/207** on Python 3.12.3 and 3.13.18; new `test_i6_session.py` (15 tests) |
| Frozen suite | **214/214**; the frozen listing verifies |
| Mutations | **61/61 detected**; 6 new for I-6: session doesn't stop when valid, Retry-After ignored, waits unbounded by the deadline, older BTC refresh used, forming candle kept, future quotes not attributed |

## 8. Founder steps

The step-by-step instructions are delivered with this return, in the chat.

## Sources

- [Alpaca Historical Crypto Data](https://docs.alpaca.markets/docs/historical-crypto-data-1)
- [Historical Crypto Data (US)](https://docs.alpaca.markets/us/docs/historical-crypto-data-1)
- [Historical Crypto Data v1.1](https://docs.alpaca.markets/us/v1.1/docs/historical-crypto-data-1)
- [Real-time Crypto Data](https://docs.alpaca.markets/docs/real-time-crypto-pricing-data)
- [Real-time Crypto Data v1.1](https://docs.alpaca.markets/us/v1.1/docs/real-time-crypto-pricing-data)
- [Crypto latest quotes reference](https://docs.alpaca.markets/reference/cryptolatestquotes)
- [Alpaca forum on rate limits](https://forum.alpaca.markets/t/recent-api-limits-non-backward-compatible/9852)
