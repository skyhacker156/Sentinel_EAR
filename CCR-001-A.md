# Subutai | CCR-001-A | Conditional continuation and reversal after abnormal BTC/USD moves | Claude | Verdict: ADMIT (bounded)

Activation NONE. Feasibility and prior art only. No implementation, data acquisition, optimization, broker access or financial execution. All holds preserved. No market data was downloaded or examined. Every quantity below is either a published source fact or a stated planning assumption.

## Verdict
**ADMIT** to a frozen design and a separately authorized, small public-data acquisition. Free historical data can support a credible falsification test over 15 min to 24 h with a manual execution delay, under realistic retail costs, and the test is far cheaper than any live-recording study. Three caveats:
- **Prior odds:** the published evidence is mixed and sensitive to costs, so a null result is the most likely outcome. Running the study is justified because it is a cheap, decisive test, not because an edge is expected.
- **Detectability:** with the planned sample, only large effects can be detected (§7).
- **Redundancy:** it does not duplicate closed Sentinel research (§9). Against the academic literature it is a cost-realistic, post-publication replication, not a new hypothesis.

## 1. Prior art (verified sources)
- **Caporale & Plastun (2018), daily data for BTC, LTC, XRP and DASH.**
  - Overreactions were detected.
  - Contrarian strategies were unprofitable.
  - Momentum ("inertia") strategies looked profitable but could not be distinguished from random.
  - The authors attribute the lack of exploitable profit possibly to transaction costs.
  - https://cesifo.org/DocDL/cesifo1_wp6861.pdf
- **Caporale & Plastun (2020), FMPM 34:251–266.** Strong momentum on the day of an abnormal one-day return and the day after. https://doi.org/10.1007/s11408-020-00357-1
- **Miralles-Quirós & Miralles-Quirós (2022), J. Applied Economics 25(1).** Hourly BTC shocks defined by filter sizes. Clear overreaction (reversal) after negative shocks. https://doi.org/10.1080/15140326.2022.2151253
- **Shen, Urquhart & Wang, "Bitcoin intraday time series momentum."**
  - Intraday momentum, strongest in high-volume or high-volatility sessions.
  - Attributed to liquidity provision.
  - https://research.birmingham.ac.uk/en/publications/bitcoin-intraday-time-series-momentum/
- **What this means for the design.**
  - The literature reports both continuation and reversal, depending on horizon, sign, sample and definition. That pattern points to regime dependence and to many specifications having been tried, which is a multiple-testing warning.
  - Most of the samples predate 2022, so post-2022 data is a natural out-of-sample period.
  - Claude has read abstracts and summaries only, not the full methods sections.

## 2. Data feasibility
- **Primary source: Coinbase Exchange public candles for BTC-USD.**
  - Granularities of 60, 300, 900, 3600, 21600 and 86400 s; at most 300 candles per request; no authentication needed for market data.
  - Gaps: candles are not published for intervals with no trades. For BTC-USD such gaps should be rare; a gap at an entry or exit time excludes that event.
  - Venue fit: this is the USD venue nearest to the Sentinel paper context.
  - Request volume: 15-min candles for 2022-01-01 to 2025-12-31 are about 140k candles, or about 470 requests. 2017–2021 adds about 590 more. That is a small acquisition, but it is still an acquisition and needs authorization.
- **Robustness only: Binance public klines (data.binance.vision).** These are BTCUSDT, not USD, so they would be a second-venue check, not the primary data.
- **Alpaca historical bars: not used.** They need an API key, which is broker access, and that is excluded.
- **Limitations.**
  - Candles carry no bid/ask. Entry and exit are modeled as the candle open, which approximates trade price, not executable quotes.
  - Exchange outages and listing history affect the early years.

## 3. Event definition (fixed, no grid)
- **Return:** the 1 h log return r_t on hourly closes, built from 15-min candles.
- **Scale:** σ_t is the standard deviation of hourly returns over the trailing 30 days, ending at t−1. It is fully causal.
- **Event:** |r_t| ≥ 3σ_t, with direction d = sign(r_t). This is one threshold, chosen as a convention before any data are seen, and it is never tuned.
- **Clustering:** after an event, no new event is counted for 24 h. Each event is therefore the first in its cluster, and the primary horizons do not overlap.
- **Outcome-blindness:** the event is defined only from information available at t.

## 4. Execution delay and costs
- **Delay:** entry is the open of the 15-min candle that starts 15 min after the event hour closes. That allows for a manual decision and an order.
- **Exit:** the candle open at the entry time plus the horizon.
- **Fees:** Alpaca tier 1 is 0.15% maker and 0.25% taker (https://docs.alpaca.markets/docs/crypto-fees). Primary costs assume taker on both legs, 50 bp per round trip, plus a 10 bp allowance for spread and slippage, so **60 bp per round trip**. The sensitivity case is maker-only at 30 bp + 10 bp.
- **Spread:** the BTC-USD one-tick spread (MRS-001C-E: 0.01 USD) is negligible at small size. The slippage allowance covers fast markets.

## 5. Primary endpoint (one)
- **Measure:** the direction-aligned net return over 24 h, A = d · ln(P_exit/P_entry) − 60 bp, on the **confirmatory sample of 2022-01-01 to 2025-12-31**.
- **Interpretation:** a positive mean A means continuation that is economically meaningful. To show economically meaningful reversal, the reversal-signed version (−d · ln − 60 bp) must be positive. The two directions are pre-declared as the two sides of a single question, so they are not two separate tests.
- **Inference:** a 95% confidence interval for the mean, from a moving-block bootstrap over calendar months (10,000 resamples). Months are the blocks because volatility clustering links events across days.

## 6. Baselines
- **B-econ (primary):** zero net return, the hurdle that matters for profit.
- **B-cond (descriptive): ordinary moves.** The same aligned-return measure for hours with 1σ ≤ |r_t| < 2σ, using the same cooldown, delay and costs. It asks whether *abnormal* moves behave differently from ordinary ones. That is the conditional claim.
- **B-placebo (falsification):**
  - Shift each event time by a fixed +7 days and recompute.
  - Any "effect" there signals drift or a construction artifact.
  - Repeated with 12 fixed shifts (±7, 14, … 42 days) to produce a placebo distribution.
  - Shifting by whole days keeps the time of day the same.

## 7. Independence and sufficiency (planning assumptions, not measured)
- **Event count:** unknown until the data is acquired. Assume roughly 50–100 independent events per year after the 24 h cooldown, so about 200–400 in the confirmatory sample.
- **Standard error:** if the per-event 24 h aligned-return SD is about 300 bp, in line with typical BTC daily volatility of a few percent, then n = 200 gives SE ≈ 21 bp.
- **Minimum detectable effect:** to detect a mean gross aligned return above the 60 bp hurdle with about 80% power (one-sided 5%), the true gross mean must be about **≥ 115 bp**.
- **Conclusion:** smaller effects are undetectable here, and the bootstrap's block structure widens the interval further.
- **Coverage STOP:** fewer than 100 confirmatory events.

## 8. Regime dependence, multiple testing and falsification
- **Regimes (descriptive):** by calendar year, by trailing-σ tercile, and by event sign (up/down). Miralles-Quirós found sign asymmetry, so the split matters.
- **Multiple testing:** there is one primary test. All horizon (15 min, 1 h, 4 h), sign, regime, threshold and venue results are descriptive and labelled exploratory, with Holm-adjusted values shown for the 3 secondary horizons. There is no threshold grid and no search over parameters.
- **Pre-2022 replication check:** 2017–2021 is run under identical rules and reported separately, to see whether the literature's finding replicates under these definitions. It is never used for tuning.
- **Pre-declared decision:**
  - **SUPPORTED:** the primary 95% CI lies entirely above 0, net of 60 bp. The sign must also agree in at least 3 of the 4 calendar years. The placebo median must lie inside ±10 bp.
  - **FALSIFIED (economic):** the CI lies entirely below the 60 bp gross hurdle, in both the continuation and reversal directions.
  - **INCONCLUSIVE:** anything else.
  - **STOP:** coverage below 100 events; a candle gap rate above 1% at entry or exit times; the B-placebo shows an effect, meaning the CI excludes 0; or any change to definitions after data access.
- **What a SUPPORTED result means:** it supports only a historical conditional pattern after modeled costs. It establishes nothing about future profitability, causality or live executability. A forward paper evaluation would need its own design.

## 9. Duplication check
| Sentinel work | Horizon and data | Overlap with CCR |
|---|---|---|
| CSL-001 (closed) | SMA 20/50 on 5-min BTC/USD; unconditional trend rule | Same momentum family, but not conditional on events and at a different horizon. **Not a duplicate.** |
| BB-001–004, ORC-002, VANISH, HALF-LIFE, MRS-001/002, PROP-001 | Live public WebSocket, seconds to minutes | Different horizon, data and question. **Not a duplicate.** These studies' cost findings motivate CCR's longer horizons. |
| PRED-001A/002 | Order book, short horizon | Not a duplicate. |
| HFX-001 (STOP, closed with CSL-001) | Not in Sentinel_EAR; probably in Agora-CSL, which Claude did not inspect | **Founder or GPT to confirm** it was not an abnormal-move study. |
| Ripeness E21/E22 range qualification | Not inspected | Founder or GPT to confirm. |

## 10. Smallest defensible experiment (summary)
- One instrument: Coinbase BTC-USD.
- 15-min candles from 2017-01-01 to 2025-12-31, about 1,060 public requests (separate authorization).
- One event rule: |1h| ≥ 3σ, trailing 30 days, 24 h cooldown.
- 15-min entry delay.
- One primary horizon (24 h) and one confirmatory period (2022–2025).
- 60 bp round-trip cost.
- Month-block bootstrap.
- Ordinary-move and placebo baselines.
- Pre-declared SUPPORTED / FALSIFIED / INCONCLUSIVE / STOP rules.
- Compute: seconds. Effort: one acquisition script, one analysis script and independent verification.

## 11. Next decisions (founder/GPT)
1. Adopt §3–§8 as the frozen design, or amend them before any download.
2. Authorize the about 1,060-request public candle acquisition: Coinbase public endpoint, no keys, founder-local or Claude.
3. Confirm the HFX-001 and Ripeness E21/E22 non-overlap.
4. Accept that the detectable effect is ≥ 115 bp gross, or broaden the sample (an extra venue or earlier years) at the cost of regime heterogeneity.
