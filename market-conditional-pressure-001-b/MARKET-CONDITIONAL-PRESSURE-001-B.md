# MARKET-CONDITIONAL-PRESSURE-001-B | Margin and collateral cascades: feasibility

Bounded reconnaissance, 26 December 2026, on the founder's chat dispatch. Repository records, public documentation, papers and closed-form
arithmetic only. No market data acquired, no data endpoint called, no simulation, no holdout exposure. Author's assessment, not
independently reviewed. **Activation NONE.**

**Provenance gap.** Gemini's 001-A assessment is not in the repository. This return works from the dispatch text and has not checked it.

## Return: HOLD, for one narrow version only

| Claim | Disposition | Reason |
|---|---|---|
| **Vulnerability:** does open interest add to a forecast of later volatility, after calm? | **HOLD** | Testable on past data. Four conditions first (Section 8) |
| **Cascade detection:** does it warn of liquidation cascades? | **STOP** | No complete history of the event, and too few events |
| **Direction:** does it say which way price goes? | **STOP** | Open interest has a long for every short. No direction without added assumptions |
| **Economic advantage** | **STOP** | HFX-001 STOP covers BTC/USD at 1, 4 and 24 hours. Nothing here challenges it |

**Correction to the question's premise.** Leverage is not observable in free data. Open interest is gross contracts outstanding. It does not show
margin posted, and it includes hedged positions (long spot, short futures) that are not fragile in the same way. The testable wording is
"positioning growth", not "leverage accumulation".

## 1. Historical availability of free data

| Series | Free history | Limits |
|---|---|---|
| Open interest, Binance archive | 5-minute, from about September 2020 | One venue. A user audit lists 502 missing BTC records on 68 dates to September 2023, plus 125 unrecoverable on 16 February 2024 |
| Open interest, Binance API | Last 30 days only | Geographic restrictions reported |
| Funding, Binance archive | From January 2020, settled rates | 8-hourly; not the predicted rate traders saw |
| Basis | Derivable from archived futures and spot prices | Exact start of the premium files not verified |
| Liquidations, Binance | **None now.** Archive ended 31 March 2024, then the USD-margined folder was removed | See Section 3 |
| Liquidations, Bybit | Complete stream since February 2025, **live only** | No free history |
| Liquidations, Deribit | Every trade carries a liquidation flag; a history service is documented as reaching back to launch | One smaller venue. Start of the flag and its completeness not verified |
| Hyperliquid | Open interest, funding and fills on Amazon storage | The requester pays transfer. **Fails the no-expenditure rule** |
| CME positions (CFTC) | Free, official | Weekly snapshots for most of its history. Too slow for cascades |

**Licence.** Binance archive terms (v1.0, 26 August 2026) are non-commercial. The Terms allow "purely personal non-production research"; the FAQ also
lists internal non-production research by a company, but excludes research directed at a commercial product, and says the Terms prevail in a conflict.
Whether Sentinel Labs LLC qualifies is a real question. LCBench (AR-001) is already on HOLD for a licence reason.

## 2. Timestamps, delays, completeness

- **Daily files appear the next day.** Fine for history. A live forecast would need the API instead, so the two sources must be shown to match.
- **Labels may be five minutes early.** One developer found an archive row labelled *t* equals the API value stamped *t* + 5 minutes. Unhandled, that is
  look-ahead. It is one person's check on recent data and must be confirmed.
- **Files can be corrected later.** The archive documents past replacements. It is not a record of what was known at the time.
- **Units matter.** Dollar open interest falls when price falls, even if nobody closes. Only coin or contract units are usable.

## 3. Can real liquidations be told apart from ordinary declines?

**Not historically, on the main venue.**
- Binance published every liquidation until 27 April 2021. After that it published at most one per symbol per second.
- Its selection rule is inconsistent across sources: "latest" in third-party records and coin-margined documentation, "largest" in current
  dollar-margined documentation. Totals before and after are not comparable. **The undercount is worst in a cascade, when it matters most.**
- The usual substitute is a joint fall in open interest and price with one-sided volume. No validation of it was found. It also cannot
  separate forced closing from voluntary closing. It uses open interest to define the outcome, so using open interest as the predictor risks circularity.
- **Consequence:** the outcome must be volatility measured from price. That can be observed. "Cascade" cannot.

## 4. Event frequency and power (planning arithmetic)

**Cascades.** One 2026 study uses seven major BTC cascades in 2022-2025, about 1.75 a year. One developer estimates 10 to 15 a year for smaller proxy
events, BTC and ETH pooled; that is an estimate.

| True odds ratio per SD | Events needed (80% power, 30% overlap with volatility) | At 1.75 a year | At an assumed 6 a year |
|---|---|---|---|
| 1.48 | 73 | 42 years | 12 years |
| 2.0 | 23 | 13 years | 3.9 years |

These count all cascades. Only those that follow calm conditions fit the question, so the true wait is longer.

**Volatility instead.** Daily forecasts, five years of history, calm third of days (about 608): the smallest detectable share of unexplained variance is about 1.3%.
That is attainable. One prospective year (about 122 calm days) detects only about 6.4%. Assumes uncorrelated forecast errors; overlap makes it worse.

## 5. Does the literature already settle it?

**Not in this exact form, but it leaves little room.**

- **BIS Working Paper 1087** (page summary). A wide futures-spot gap predicts more liquidations over the next month and more negative skew. March 2019 to
  January 2022, daily data on monthly windows, so roughly 34 independent months. No out-of-sample test, and no realized-volatility control was identified. Direction is
  the reverse of the popular story: the significant result is for **short** positions being liquidated.
- **Systemic Risk from Financial Leverage** (abstract only). Reports that realized volatility, open-interest changes and funding predict 5% falls within 8 hours,
  out-of-sample AUROC 0.76. No test of what open interest adds beyond volatility is mentioned. **Its sample size does not add up:** 10 coins over two years give
  about 21,930 eight-hour periods, not 2.65 million. That is about 121 times too many, which suggests overlapping windows and overstated significance.
- **Garcia Seuma 2026** (arXiv 2607.27070; page summary). The closest study. Open interest looked like a warning in October 2025 (23 of 39 settings) and did not in August 2024
  (3 of 39). Rising variance appears almost everywhere and does not discriminate. No test against a price-and-volatility baseline.
- **Outside crypto,** detrended margin credit has been reported to predict lower US stock returns (1984-2014).

**What remains open:** a nested test of whether coin-denominated open interest improves a volatility forecast that already uses past volatility, volume and
option-implied volatility, restricted to calm periods. It is a narrow gap, not a discovery-sized one.

**Two traps.** (a) Volatility tends to rise after calm anyway. A signal that only fires in calm will look predictive unless compared with other calm periods.
(b) Traders add positions when volatility is low, so open interest partly restates past volatility.

## 6. Cheapest credible falsification

**Step 0, no data:** obtain and read the full Systemic Risk paper. If it contains a proper nested out-of-sample test, stop as already answered, either way.

**Step 1, prospective, if later authorized:** a frozen daily ledger, one instrument, one fixed UTC time.
- *Calm:* trailing 7-day volatility in the lowest third of the past year.
- *Flag:* 7-day growth in coin open interest in its top third. Nothing tuned.
- *Outcome:* next 7-day volatility relative to a frozen baseline forecast, **flagged calm against unflagged calm**. Overlapping days count as one episode.
- *Falsified if* flagged calm is not followed by more excess volatility at the planned sample.
- **It is slow.** With an assumed 10 flagged and 20 unflagged episodes a year and a residual SD of 0.45 in logs, detectable differences are about 63% after one year,
  33% after three and 24% after five. **One year can refute only a large effect.**

A test on archived data would be faster and stronger, but it is retrospective and needs acquisition, which is not authorized.

## 7. Overlap

| Item | Bearing |
|---|---|
| **HFX-001 STOP** | Its recorded consequence is to stop "selector and complexity research on BTC/USD at these horizons and this assumed cost". A vulnerability signal can be read as a selector. CCR-001 needed a founder ruling for the same reason |
| **MER-001-B** (parked) | BTC volatility forecast calibration. The nearest overlap: the HOLD version is close to an added input to it |
| **ECC direction** | The founder moved away from short-horizon BTC directional work. Another reason the direction claim stops |
| **CCR-001** (closed) | Used BTC prices 2017-2025. Those prices are already exposed; open interest is not |
| **MARKET-LEVERAGE-FEEDBACK** (STOP) | Leveraged ETFs. Different mechanism, not reopened |
| **PRED-001A** (STOP), **PRED-002** | Order book at 30 seconds to 15 minutes. No overlap in data or horizon |
| **ENG-001-A seal** | Ten US ETFs. No conflict if none is used as a control |
| **Hypothesis parking lot** | Lists BTC funding and open interest as a chart to watch only. No prior test |

## Five feasibility checks

| Check | Cascade version | Volatility version |
|---|---|---|
| R1 Reachable verdicts | **Fail:** support needs decades of major events | Pass on five years of history. **Fail for a one-year prospective test** unless the effect is large |
| R2 Capacity | **Fail** | Pass historically; marginal prospectively |
| R3 Cost bound | Not applied: no economic claim admitted | Not applied: same |
| R4 Asset conflict | **Unresolved:** licence, HFX-001 reading | **Unresolved:** same |
| R5 Blind count | Not possible: event not observable | Not done: needs acquisition. Possible later without outcomes |

Did the checks change the decision? Yes. R1 and R2 separated a version worth holding from one that should stop.

## 8. What would release the HOLD

All four, before any design work:
1. **Founder ruling** that gross volatility research on BTC falls outside HFX-001's "selector" wording.
2. **Licence decision** on the Binance archive for Sentinel Labs, in writing from Binance if there is any commercial purpose.
3. **Step 0 done,** with no existing nested test found.
4. **Founder choice on MER-001-B:** fold this in as one added input, or keep it parked and leave this parked too.

**Recommendation: leave it on HOLD and do not prioritize it.** Even a positive result would say "calm with growing positions is somewhat riskier than calm without".
It would not say when, which way, or how to profit.

## 9. Limits

- Two of the three key papers were read as page summaries and one as an abstract. Archive coverage comes from other users' audits, not from inspection.
- Power figures use assumed effect sizes, episode counts and spread. No blind count exists.
- Only free sources were assessed. Paid liquidation history exists but is outside this authority, and it inherits the same one-per-second cap for Binance.

## Sources

- Binance terms, FAQ, README: https://github.com/binance/binance-public-data ; missing records: https://github.com/binance/binance-public-data/issues/546
- Archive label offset: https://github.com/RoJLD/quant-marketdata/pull/17
- Liquidation stream: https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/Liquidation-Order-Streams ; https://docs.tardis.dev/historical-data-details/binance-futures
- Archive removal and proxy events: https://github.com/GabrielEzerzer/tipping-point/issues/29
- Funding and open-interest coverage: https://www.cryptohftdata.com/exchanges/binance
- Bybit: https://bybit-exchange.github.io/docs/v5/websocket/public/all-liquidation
- Deribit: https://docs.deribit.com/api-reference/market-data/public-get_last_trades_by_currency_and_time ; https://github.com/BarendPotijk/deribit_historical_trades
- Hyperliquid: https://www.dwellir.com/blog/how-to-get-historical-hyperliquid-data ; CFTC: https://www.cftc.gov/MarketReports/CommitmentsOfTraders/index.htm
- BIS 1087: https://www.bis.org/publications/working-paper-1087-crypto-carry.pdf
- Systemic Risk: https://www.researchgate.net/publication/403578964
- Garcia Seuma: https://arxiv.org/abs/2607.27070
- Margin credit: https://www.stern.nyu.edu/sites/default/files/assets/documents/DKP_Margin_Credit_20160901.pdf
- Repository: RESEARCH-LEVERAGE-001-A 377686d; CCR-001-B-C2 d062995; MER-001-A; MARKET-LEVERAGE-FEEDBACK-001-A e6a66e6; hypothesis-parking-lot

All existing STOPs, HOLDs, parked items and the ENG-001-A seal are preserved. HOLD admits nothing to design. **Activation NONE. STOP.**
