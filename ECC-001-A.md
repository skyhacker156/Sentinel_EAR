# ECC-001-A: delayed economic consequences in financial markets | Recommendations: C2 ADMIT, C4 ADMIT (both as post-publication falsification tests)

Claude, 2026-12-13. Documentary only. No acquisition, implementation or execution. All financial holds preserved, including the HFX-001 economic STOP. Activation NONE. The MER-001-B ledger is parked as directed. Excluded: crypto, volatility-model development, sub-minute microstructure.

## The distinction that decides each case

- **Delayed economic effect.** Real activity responds with a lag; for example, home sales respond months after mortgage rates move. If the originating information is public, prices should move *immediately* on the expected future effect. A lag in the economy says nothing about a lag in prices.
- **Delayed financial-market pricing.** Prices underreact to public, observable information because of limited attention or segmentation. Only this gives price predictability.

Every candidate below is classified this way. Candidates that only show a delayed economic effect are stopped.

## Seven relationships screened

| # | Upstream → downstream | Mechanism | Type | Status of the evidence | Free data and integrity | Verdict |
|---|---|---|---|---|---|---|
| C1 | Industry returns → aggregate market, up to 2 months ([Hong 2007](https://doi.org/10.1016/j.jfineco.2005.09.010) (not read in full)) | Market-wide investors slowly absorb sector news about fundamentals | Delayed pricing | Contested. Over 1946–2013 with 48 industries, only 1–7 industries predict, and the original results weaken after data revisions ([Tse 2015](https://doi.org/10.1016/j.jempfin.2015.10.003) (not read in full)) | Free (French library), but revision-sensitive | **STOP**: already failed extended out-of-sample tests |
| C2 | Oil price change → equity market returns, days to 1 month ([Driesprong 2008](https://doi.org/10.1016/j.jfineco.2007.07.008) (not read in full)) | Equity investors underreact to oil-cost news; cash-flow effects arrive over quarters | Delayed pricing *of* a delayed economic effect | Supported by industry-level and century-long out-of-sample work through about 2014 ([Narayan 2015](https://doi.org/10.1016/j.eneco.2014.11.018) (not read in full)). Post-2015 evidence is thin, and the shale era may have changed the sign | Free: daily WTI from FRED/EIA, French market factor. Survivorship-free | **ADMIT** (falsification test) |
| C3 | Customer returns → supplier returns, firm level ([Cohen and Frazzini](https://doi.org/10.2139/ssrn.2758776) (not read in full)) | Limited attention to disclosed customer links | Delayed pricing | Decayed: after discovery the effect is smaller and loses statistical significance ([Pinchuk 2023](https://doi.org/10.48550/arXiv.2301.11394) (not read in full)) | Link data (Compustat segments) is paid. Free firm prices lack delisted firms, a survivorship failure | **STOP** |
| C4 | Supplier/customer *industry* returns → linked industry returns, 1 month ([Menzly 2010](https://doi.org/10.1111/j.1540-6261.2010.01578.x) (not read in full)) | Investor specialization and segmentation along input-output links | Delayed pricing | Published 2010. At stock level, a shared-analyst-coverage factor subsumes customer/supplier-industry momentum ([Ali 2018](https://doi.org/10.3386/w25201) (not read in full)). An industry-level post-2010 test with free data has not been published, to Claude's knowledge | Free: BEA input-output tables and French 49-industry portfolios (CRSP-based, survivorship-free) | **ADMIT** (falsification test), with the subsumption caveat |
| C5 | Baltic Dry Index growth → global stock and commodity returns, 1–3 months ([Bakshi 2011](https://doi.org/10.2139/ssrn.1787757) (not read in full)) | Shipping demand reveals real activity before equities price it | Delayed pricing | Out-of-sample in the original paper; little post-2011 evidence | The BDI is licensed by the Baltic Exchange. Free mirrors have unverified timestamps and gaps | **STOP**: evidence is neither free nor clean |
| C6 | Currency shocks → U.S. multinationals' returns via foreign operations ([Bae 2024](https://doi.org/10.1287/mnsc.2023.4778) (not read in full)) | Incomplete hedging plus limited attention to another asset class | Delayed pricing | Fresh (2024), with a reported 6.74% annualized abnormal return; quant desks will be on it now | Needs firm-level foreign-operations data and delisted returns, both paid | **STOP**: data cost, survivorship, crowding |
| C7 | Policy and mortgage rates → housing activity and homebuilder equities ([Hamilton 2008](https://doi.org/10.3386/w14223) (not read in full)) | Home sales respond with a hump-shaped lag because of search times | **Delayed economic effect only**: mortgage rates move instantly with expected policy | Real-activity lag documented; no evidence that prices lag | Free (FRED) | **STOP**: no pricing delay to test |

Cross-cutting prior: across 97 published predictors, portfolio returns are 26% lower out of sample and 58% lower after publication ([McLean 2016](https://doi.org/10.1111/jofi.12365) (not read in full)). Every ADMIT below is expected to show decay. The tests are built to measure it, not to presume persistence.

## C2 ADMIT: oil-change underreaction, post-publication test

- **Question.** Does the monthly WTI change predict next-month U.S. excess market returns *after* the July 2008 publication? This is the original paper's monthly specification; the published daily lag structure is a secondary check.
- **Evidence.** Daily WTI spot from FRED/EIA (with ALFRED vintages), Fama–French market excess return and risk-free rate (French library). Pin and hash the vintage before use, because French data revisions are a documented integrity issue (Tse 2015).
- **Timestamps.** The oil change through month-end *m* predicts the market return over *m* + 1. EIA spot values are treated as known one business day later. There is no same-day overlap.
- **Survivorship.** None; these are index and portfolio data.
- **Observations.** July 2008 to November 2026 gives about 220 independent months. Detecting a slope at 80% power and two-sided 5% needs a predictive R² of about 3.5%; Driesprong-scale effects are near that boundary, so a null is informative only as "too small to detect at monthly resolution". A secondary weekly test (about 950 weeks) needs an R² of about 0.8%.
- **Controls.**
  - Lagged market return.
  - Dividend yield and term spread (Goyal–Welch style).
  - A recession indicator.
  - A demand-versus-supply split of oil shocks, using a pre-specified proxy (for example, a copper or industrial-metals return as the demand component), because demand-driven oil moves are not cost shocks.
- **Costs.** One-asset timing via SPY or ES, monthly, about 1–3 bp a switch. Executable manually.
- **Falsification, set in advance.**
  - Out-of-sample R² against the historical mean, with a Clark–West test.
  - **FALSIFIED** if the post-publication slope is not negative at p < 0.10, *or* the out-of-sample R² is ≤ 0.
  - **SURVIVES** only if both hold *and* the sign holds in both halves, before 2017 and 2017 onward. The shale-era U.S. became a net petroleum exporter around 2019–2020, which is a natural regime test of the cost-shock mechanism.
- **Why a delay might persist despite competition.** Weak. Cross-asset inattention and the sign ambiguity of oil shocks (demand versus supply) make the signal noisy enough that arbitrage capital may not fully remove it. Against that, it has been public since 2008 and is listed on strategy sites. Expected result: decay.

## C4 ADMIT: input-output-linked industry cross-predictability, post-publication test

- **Question.** After 2010, does the last month's return of an industry's principal supplier and customer industries, weighted by BEA input-output shares, predict that industry's next-month return beyond its own momentum and the market?
- **Evidence.** BEA input-output use tables (free; benchmark years, mapped to the 49 Fama–French industries by a crosswalk frozen in advance) and French 49-industry value-weighted returns (free, survivorship-free).
- **Timestamps.** Use only input-output tables *published* before each formation month, because benchmark tables are released with multi-year lags. Returns are formed at month-end *m* and held over *m* + 1.
- **Observations.** About 198 months from May 2010 to November 2026. The test statistic is the monthly long-short return (top versus bottom quintile of linked-industry returns). The minimum detectable effect is about 0.6% a month if the long-short standard deviation is around 3% (to be measured, not assumed, at freeze).
- **Controls.**
  - The industry's own 1-month and 12-1-month momentum.
  - The market and Fama–French factors.
  - Same-sector exclusion, so that linked industries in the same broad sector are not counted twice.
- **Costs.** Only partly tradable. The 49 industries map imperfectly to industry ETFs, and long-short turnover plus ETF spreads run roughly 10–30 bp a month. Report gross results and results net of 20 bp; a portfolio-level effect that dies at 20 bp is not practically exploitable.
- **Falsification, set in advance.**
  - **FALSIFIED** if the post-2010 long-short alpha is not positive at p < 0.10 net of controls, *or* it turns non-positive at 20 bp costs.
  - **SURVIVES** only if both pass and the sign holds in both halves (before 2018 and 2018 onward).
- **Why a delay might persist despite competition.** Specialization: analysts and funds organized by sector watch upstream and downstream links less than within-industry news. Against that, the stock-level evidence (Ali 2018) suggests a broader shared-coverage effect subsumes it. Expected result: decay or subsumption.

## Shared obstacles and rejection criteria

- **Pre-registration is mandatory.** Specifications, sample boundaries and data vintages are frozen and hashed *before* any download. Changing them after access means STOP.
- **No pooling or rescue.** There is no "partial survival" claim from subperiods or subindustries after a FALSIFIED primary result.
- **These are falsification tests of published claims, not discoveries.** A SURVIVES result justifies only a forward test registered in advance.
- **Operator burden.** Free public downloads only (FRED, the French library, BEA), a one-time crosswalk, monthly data, and simple, cheap code. Each needs separate acquisition and implementation authorization.

## Recommendation

1. Run **C2 first**: smallest, cleanest, single-asset, executable by hand.
2. Run **C4 second**: free and survivorship-free, but with weaker tradability and a subsumption risk.

The expected outcome for both is FALSIFIED or decayed, which would itself be a clean, citable post-publication result. Every other candidate is STOP for the stated reasons.

Coverage: All seven primary sources and the decay and replication papers were seen only as abstracts or records, as marked, so the mechanisms and reported magnitudes above come from abstracts. The power figures are planning arithmetic, not computed from data. The shale-era regime claim is stated as a hypothesis to test, not a finding.
