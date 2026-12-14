# ECC-001-B: input-output industry cross-predictability | Verdict: REFRAME (scientific test only; practical track rejected)

Claude, 2026-12-13. Documentary only. No acquisition, implementation, optimization, broker access or execution. All financial holds preserved, including the HFX-001 economic STOP. Activation NONE.

C2 (oil) is parked as directed. Record of the cited contrary evidence: [Nygaard and Sørensen 2024](https://doi.org/10.1016/j.eneco.2024.107659), "Betting on war? Oil prices, stock returns, and extreme geopolitical events", *Energy Economics* (DOI resolved; not read).

## Verdict in one paragraph

The candidate is rejected as a practical (investable) track. The 49 Fama-French industries are not investable through ETFs with acceptable fidelity, and a decayed effect at about 195 post-publication months is too small to survive an imprecise long-only proxy. It is **reframed** as one narrow scientific question with a free, survivorship-free sample: *does the published input-output (I-O) network carry predictive information beyond a purely statistical network built from past return correlations, and beyond random networks with the same shape?* Prior work already shows that lagged returns of statistically selected peer industries predict. The open residual is whether the government's economic map adds anything to that. A bounded null is the most likely and still a publishable outcome.

## 1. BEA tables and real-time availability

| Benchmark table | Classification | First public release | Usable from formation month |
|---|---|---|---|
| 1997 | NAICS 1997 | Dec 2002 (SCB article, Appendix A concordance) | 2003-01 |
| 2002 | NAICS 2002 | **2007-09-21** (supplements Oct 2007) | 2007-10 |
| 2007 | NAICS 2007 | First release late 2013 — **date to be verified against BEA release archive before freeze** | verified date + 1 month |
| 2012 | NAICS 2012 | **2018-11-30** (same release revised 2007) | 2018-12 |
| 2017 | NAICS 2017 | Released in the 2023 comprehensive update — **date to be verified** | verified date + 1 month |

Findings:
- **The lags are large.** Each benchmark appears 5–6 years after its reference year. A real-time test must use whichever table was *published* before each formation month. For example, a June 2018 formation uses the 2007 table, not the 2012 one.
- **Vintage integrity is a real risk.** BEA revises earlier benchmarks in later updates (the 2018 release updated 2007). The test must use the *originally released vintage* of each table, taken from BEA's archive or the SCB article, not today's revised file.
- **STOP condition:** if the original vintage of any table needed for 2010–2026 cannot be obtained from an official archive, the test stops. A revised vintage would leak later information.
- **Practical simplification.** Post-2010 formation months need only three tables: 2002 (used 2010-09 to the 2007 release), 2007 and 2012, plus 2017 for the most recent years. That makes four crosswalks, not a time-varying one per year.

## 2. Mapping BEA to the Fama-French 49 industries

- **The two systems are built differently.** The 49 industries are defined by SIC code ranges. BEA tables from 1997 onward use NAICS. A NAICS → SIC → FF49 chain exists (a public Stata module performs it) and Census publishes NAICS–SIC concordances, so a mapping is buildable.
- **The defects are structural, not cosmetic:**
  - Many-to-many splits: one BEA commodity can feed several FF49 industries, and vice versa.
  - Narrow FF49 categories (beer, soda, tobacco, toys, guns) sit inside broad BEA groupings at the summary (71-industry) level. A defensible map needs the **detailed (~400-industry) tables**.
  - FF49 "Other" (and finance) categories have weak I-O meaning.
- **Defensible rule, fixed before any data is opened:**
  - Map at the BEA detailed level.
  - Split many-to-many links by the concordance's output shares where Census gives them, else equally.
  - Aggregate to FF49 by summing intermediate-use flows.
  - Define each industry's supplier and customer weights as shares of its total intermediate purchases and sales *excluding own-industry flows*.
  - Freeze the crosswalk and its hash.
- **STOP condition:** if more than 10% of FF49 market capitalization (by the French library's own weights at formation) falls in industries with no mapped I-O links, or if two or more FF49 industries map to identical link vectors, mapping integrity is inadequate.

## 3. Prior art and decay

- **The original result.** Stocks in economically related supplier and customer industries cross-predict each other's returns ([Menzly 2010](https://doi.org/10.1111/j.1540-6261.2010.01578.x) (not read in full)).
- **Statistical networks already find the effect.** Using adaptive LASSO to select interdependent industries, lagged returns of those industries significantly predict individual industry returns, consistent with gradual information diffusion ([Rapach et al. 2015 working paper](https://doi.org/10.2139/ssrn.2566541) (not read in full)).
- **That result extends to 2016.** Over 1960–2016, lagged returns of the financial sector and commodity- and material-producing industries predict widely, and an industry-rotation portfolio earns an annualized alpha above 8% ([Rapach et al. 2019](https://doi.org/10.3905/jfds.2019.1.3.009) (not read in full)).
  - *Consequence:* the I-O channel is no longer the only explanation for cross-industry predictability. A test that does not beat a statistical network says nothing new.
- **Subsumption at stock level.** Shared-analyst-coverage momentum leaves customer/supplier-industry momentum factors with insignificant or negative alphas ([Ali and Hirshleifer 2018](https://doi.org/10.3386/w25201) (not read in full)).
- **Decay.**
  - The firm-level analogue (customer momentum) has lost significance after discovery ([Pinchuk 2023](https://doi.org/10.48550/arXiv.2301.11394) (not read in full)).
  - Across published predictors, the average post-publication fall is 58% ([McLean 2016](https://doi.org/10.1111/jofi.12365) (not read in full)).
  - No published industry-level I-O test after 2016 using free data was found.
- **Open-source replication.** The Chen–Zimmermann open-source library reproduces most published stock-level predictors ([Chen 2022](https://doi.org/10.1561/104.00000112) (not read in full)). Whether it includes an I-O industry-momentum signal was not confirmed; check this before freeze, because it could already answer item 3.

## 4. Sample size and power

- **The unit is the month, not the industry-month.** All 49 industries move together. With average cross-industry correlation around 0.5, a pooled 49-industry panel carries roughly two independent observations a month, not 49. The only honest unit is **one long-short spread per month**, tested with Newey–West errors (lag 3).
- **Post-publication sample:** 2010-09 to 2026-11, about **195 months**.
- **Planning arithmetic** (spread SDs to be measured on pre-2010 data at freeze, never on test data):

| Contrast | Assumed monthly SD | 80%-power MDE (2.8·σ/√195) | Bounded-null half-width (1.645·σ/√195) |
|---|---|---|---|
| I-O long-short vs zero | 3.5% | 0.70%/month | 0.41% |
| I-O minus statistical network | 2.0% | 0.40%/month | 0.24% |
| I-O minus random-network mean | 2.0% | 0.40%/month | 0.24% |

- **Interpretation.** A decayed effect of 0.2–0.4% a month cannot be detected reliably, and it could not be confirmed as *incremental*. The experiment is therefore powered to deliver a **bounded null** (upper bound near 0.4–0.6% a month), not to confirm a small effect. This is accepted explicitly; a SUPPORTED result would need the effect to have survived largely intact.

## 5. Separating network information from confounds

Signal for industry *i* at month-end *m*: S_i = Σ_j w_ij · r_j(m), where *w* is I-O link weights (own industry excluded, rows sum to 1). Controls, all fixed before data:

- **Own momentum:** the industry's own 1-month and 12–2-month returns as regression controls.
- **Market-wide movement:** S_i is demeaned cross-sectionally each month, so a market rally does not rank industries.
- **Ordinary return correlation:** the **statistical network** (item 6) is the main comparator. It ranks peers by trailing 60-month return correlation with matched link count and weight profile.
- **Same-sector co-movement:** a secondary specification excludes links within the same FF12 sector.

The primary estimate is a monthly Fama–MacBeth cross-sectional regression of r_i(m+1) on S_i^IO, S_i^STAT, own-momentum terms and the industry's FF factor betas. The test statistic is the time-series mean of the S^IO coefficient, its *incremental* value given S^STAT. A long-short quintile sort is reported alongside as a descriptive measure.

## 6. Network controls

Two comparators, both cheap; no machine learning, LASSO or tuning:

1. **Degree-preserving randomized I-O networks.** Shuffle supplier identities within each industry's row, keeping its weight distribution and excluding self-links, fixed per table vintage. Use 1,000 permutations with a fixed seed. Report where the actual I-O coefficient falls in the permutation distribution. This tests "economic map versus any map of the same shape".
2. **Statistical network.** Built from the 60 months before each formation month only, with the same number of links and the same weight profile as the I-O row. It is re-estimated monthly from prior data, so it is causal.

Total compute: about 195 months × 1,001 networks of small matrix products, which takes seconds. Complexity is acceptable.

## 7. Scientific versus practical measurement

- **Scientific (admitted):** a cross-sectional coefficient and long-short spread on value-weighted FF49 portfolios, gross, measured on data that is free and survivorship-free (CRSP-based French library).
- **Practical (rejected, descriptive only):** long-only top-quintile minus equal-weight FF49, reported net of a stated cost for description, with **no economic admission and no trading claim**. HFX-001's economic STOP is not reopened.

## 8. Costs, delays and ETF limits

- **Delay.** Monthly formation at month-end with manual execution next day. The scientific test skips one trading day between formation and holding (signal at close of *m*, holding from day 2 of *m*+1) so that a manual delay is built in, not assumed away.
- **Costs (descriptive).** Long-short turnover in quintile industry sorts is roughly 60–80% a month. At 10–20 bp per side for liquid sector ETFs, that is about 15–30 bp a month, comparable to the expected decayed effect, which is why the practical track is rejected.
- **ETF limits.** Only about 11 broad sector ETFs are highly liquid. Narrower U.S. industry ETFs cover perhaps half of the FF49 categories, with SIC/GICS mismatches, small-cap tilts and wide spreads in several. Some FF49 industries (coal, shipbuilding, fabricated products, "other") have no clean ETF. Shorting industry ETFs adds borrow costs. A long-only ETF version would measure a different, noisier object than the one tested.

## 9. Pre-registered classifications

| Class | Rule (all at two-sided α = 0.05 unless stated) |
|---|---|
| **STOP** | Any of: an original BEA vintage unavailable; mapping failure (§2); more than 2% of months missing from the French data; a protocol change after data access. |
| **SUPPORTED** | All three hold: the S^IO coefficient is positive and significant controlling for S^STAT and own momentum; the actual I-O coefficient is above the 95th percentile of the randomized-network distribution; and the sign holds in both halves (before 2018 and 2018 onward). |
| **BOUNDED NULL** | Not supported, and the one-sided 95% upper bound of the incremental S^IO coefficient, expressed as a monthly long-short spread, is ≤ 0.40% a month. |
| **INCONCLUSIVE** | Neither SUPPORTED nor BOUNDED NULL (for example, a positive point estimate with a wide interval, or failure of only the half-sample check). |

No subperiod, subsector or alternative weighting may rescue a primary result. Results from the secondary specifications are labelled exploratory.

## Smallest defensible experiment (ECC-001-C, if authorized)

- **Data:** free official downloads only: the original-vintage BEA detailed use tables (2002, 2007, 2012, 2017), Census NAICS–SIC concordances, and French 49-industry value-weighted monthly returns and FF factors. One pinned, hashed vintage each.
- **One frozen crosswalk and one primary regression** (§5), with two comparator networks (§6), monthly over 2010-09 to 2026-11.
- **Freeze-time only:** spread SDs estimated on pre-2010 data to fix the bounded-null threshold; no other parameter set from data.
- **Gates (all founder decisions):** G1 freeze, G2 public-data acquisition, G3 independent verification of the implementation (Codex implements, Claude verifies, as for CCR).
- **Operator burden:** low. Everything is public and monthly, and it runs in seconds.

## Required before freeze (documentary)

1. Confirm the original release dates of the 2007 and 2017 benchmark tables from BEA's release archive.
2. Confirm that original vintages of the 2002, 2007 and 2012 detailed tables are downloadable from an official archive.
3. Check whether the Chen–Zimmermann library already contains an I-O industry signal.
4. Read Menzly–Ozbas (2010) and Rapach et al. (2015/2019) in full. Their methods, magnitudes and samples were taken from abstracts only.

Coverage: Every paper above was seen as an abstract or bibliographic record, as marked. The power figures are planning arithmetic with assumed standard deviations, not computed from data. The 2007 and 2017 BEA release dates are unconfirmed.
