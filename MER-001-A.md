# MER-001-A: market expectation reliability | Verdict: REFRAME (discovery framing STOPPED)

Claude, 2026-12-13. Documentary only. No acquisition, implementation, optimization, broker access or execution. All financial holds preserved, including the HFX-001 economic STOP. Activation NONE.

## Verdict

**STOP the primary candidate as a research question. REFRAME it to an operational calibration ledger for Sentinel's own venue.**

The candidate asked whether information available at forecast time identifies when VIX9D, VIX and VIX3M will materially overestimate or underestimate realized volatility.
- **The central part is established.** Implied volatility usually exceeds realized volatility, and the gap is predictable, including from the term structure and short-dated implied variance.
- **The tail part cannot be powered on free data.** The open, valuable piece is *material underestimation*, meaning predicting volatility shocks, and that is not resolvable without power the free data does not have.
- **Platforms already provide the measurement.** Measuring implied against realized volatility is a commercial and free-platform capability already.

What remains is a modest but real piece of operator value, not a discovery: a pre-specified, reproducible calibration ledger in the venue Sentinel actually trades (BTC), built from public data, with failure criteria fixed in advance.

## Assessment of the eight points

### 1. Data (VIX9D, VIX, VIX3M)
- Daily OHLC history is free from Cboe.
- VIX9D runs from 2011, VIX3M from late 2007, VIX from 1990.

### 2. Realized outcomes
- The free 5-minute realized library from Oxford-Man has been discontinued.
- Free alternatives are close-to-close returns (9 or 21 squared daily returns, which is a very noisy target) or paid intraday data.
- That noise materially cuts power for VIX9D-horizon tests.

### 3. Timestamp integrity
- **VIX9D before 2014 is reconstructed.** VIX9D is the renamed VXST, launched in 2014. Its 2011–2014 values (for example, the August 2011 spike) were calculated afterwards, not disseminated live.
- **Close times differ.** VIX closes at 4:15 p.m. ET while SPX closes at 4:00 p.m. A same-day close alignment needs an explicit rule to avoid a 15-minute look-ahead.
- **Methodology changes.** VIX methodology changed in 2003 (VXO is the original). Index values are not revised, but there have been methodology updates (for example, weekly expirations entered the calculation).

### 4. Variance risk premium and calibration
- **The premium is positive and predicts returns** ([Bollerslev 2009](https://doi.org/10.1093/rfs/hhp008)).
- **Decomposition.** Squared VIX splits into conditional variance plus a variance premium, using many volatility forecasting models ([Bekaert 2014](https://doi.org/10.1016/j.jeconom.2014.05.008) (not read in full)).
- **Overestimation is the norm.** It is the risk premium, not a calibration failure.

### 5. Term structure
- The second principal component (SLOPE) predicts variance-swap, VIX-futures and straddle returns, incrementally to other premium proxies ([Johnson 2017](https://doi.org/10.1017/S0022109017000825) (not read in full)).
- HAR models with weekly or monthly implied variance beat HAR on realized volatility alone, in and out of sample (AEA 2018 conference paper (not read in full)), building on HAR ([Corsi 2009](https://doi.org/10.1093/jjfinec/nbp001) (not read in full)).
- So term-structure incremental information is established.

### 6. Existing methods and platforms
- NYU V-Lab publishes free daily GARCH-family forecasts for the S&P 500 at 1-day, 1-week and 1-month horizons.
- For BTC, a commercial API (Amberdata) returns DVOL shifted against realized volatility, which is the "IV accuracy" series itself.
- Term-structure dashboards are ubiquitous.
- **What the platforms do not offer:** a calibrated, pre-specified *underestimation warning* with a known false-alarm rate. That gap persists because the tail is underpowered, not because nobody looked.

### 7. Independence and power
- **Equities.** From 2011 to 2026 there are about 185 non-overlapping 30-day windows. Material underestimation clusters in perhaps 6–10 stress episodes (2011, 2015, 2018, 2020, 2022, 2025). Effective independent tail events are therefore about 6–10, and no finite test with predetermined criteria can separate a predictive flag from chance at that count.
- **Overlap.** Overlapping daily windows with HAC corrections do not add independent tail information.

### 8. Practical relevance
- **Equity implied-volatility reliability is not decision-relevant to Sentinel's activity**, which is manually directed BTC paper trading.
- It would matter only as a cross-asset input, and that is the alternative tested below.

## Alternative compared: cross-instrument delayed consequences

**Question.** Does SPX term-structure inversion (VIX9D/VIX > 1), or credit-spread widening, precede BTC realized-volatility increases beyond what BTC's own implied volatility (DVOL) already prices?

**Assessment.**
- Spillover literature exists, and DVOL plausibly already prices it.
- Inversion episodes since DVOL began (2021) number perhaps 15–25 and are clustered, so power is low.
- Any effect would be small and multiply tested.

**Reject.** It is weaker than the reframe: same power problem, plus a market-efficiency prior against it.

## Reframe: MER-001-B, a BTC volatility-expectation calibration ledger (operational, not discovery)

**Question.** For manually sized BTC paper positions, which 30-day volatility forecast is best calibrated?
- (a) DVOL, Deribit's VIX-style 30-day BTC implied-volatility index, free via Deribit's public API, from 2021.
- (b) A HAR baseline on realized variance from 15-minute Coinbase candles. Those candles are already sealed in Sentinel's CCR acquisition, so reuse needs a founder grant.
- (c) A fixed 50/50 combination of (a) and (b).

And does a pre-defined warning rule, "DVOL below the HAR forecast", flag windows where realized volatility exceeds DVOL by more than 25%?

**Prior art (no novelty claimed).**
- Bitcoin's implied-volatility index and its variance premium are documented ([Alexander 2019](https://doi.org/10.2139/ssrn.3383734) (not read in full)).
- Bitcoin has a higher variance risk premium than the S&P 500, and it varies by volatility regime ([Risk Premia in the Bitcoin Market](https://doi.org/10.48550/arXiv.2410.15195) (not read in full)).

**Why it is still worth doing.**
- It gives a numerical, reproducible sizing input in the venue Sentinel trades.
- It uses data Sentinel already holds or can fetch free with one small request.

**Design (finite, inexpensive):**
- Sample from 2021-05 to 2025-12, giving about 56 non-overlapping 30-day windows, scored weekly with HAC errors.
- 2026 is excluded, consistent with CCR exposure handling.
- Loss: QLIKE on variance.
- No tuning: HAR lags fixed at 1, 7 and 30 days, and combination weights fixed at 0.5.
- Acquisition needs separate authorization: one DVOL daily history request, plus founder approval to reuse the CCR candles.

**Predetermined failure criteria. STOP the ledger if any holds:**
- Neither DVOL nor the combination beats HAR's QLIKE by at least 5%, using a Diebold–Mariano test with HAC errors at p < 0.05.
- The warning rule flags fewer than 10 windows, or its precision is below twice the base rate of underestimation.
- DVOL history has gaps or methodology breaks covering more than 2% of days.
- The founder does not grant CCR candle reuse. Re-acquiring intraday BTC data would then be needed.

**Operator burden.** One small public-data fetch and one founder-local run. No elicitation.

**Expected outcome (stated in advance).** DVOL or the combination is probably better calibrated than HAR on average, which is consistent with the literature. The warning rule probably fails its precision criterion, because underestimation episodes are rare.

The deliverable is a calibrated sizing input with known error bars, not a claim of edge. The HAR baseline is also what the next-leads note (lead 1) proposed for exposure governance.

## Recommendation

Do not pursue SPX implied-volatility reliability as research. If the founder wants financial markets as the environment, authorize MER-001-B as a bounded operational ledger:
1. Freeze the design above.
2. Decide on reuse of the CCR candles.
3. Authorize one DVOL history fetch.

Coverage: Bekaert 2014, Johnson 2017, Corsi 2009 and the BTC premium papers were read only as abstracts or records, as marked. The platform and data-availability facts come from vendor and index pages as of today. The equity power and episode counts are planning estimates, not computed from data.
