# MARKET-CAMPAIGN-001-A | Can favorable opportunities be identified before the signal?

Exploratory assessment, 25 December 2026. Documentary, plus power arithmetic on synthetic numbers. No market data, backtest, pilot
return, sealed data or change to Version D. **Activation NONE.**

## Decision

**Partly yes in principle; no candidate is worth activating now.**

- Volatility is forecastable, so the *size* of coming moves can be known in advance. That is not an edge.
- A pre-signal filter rations an edge that already exists. If the rule earns nothing before costs, no volatility filter can rescue it.
- **Decisive obstacle:** in planning simulations, a filter on a COUNTERPOSITION-type rule becomes confirmable only when the rule already
  earns about **twice** its costs. At that point the filter is hardly needed. Where it would matter most, near break-even, about 8,400
  events cannot confirm it.
- **Strongest proposition:** P1 below. Recommended status: **HOLD until Version D reports.** P2 and P3: **HOLD on power.**

## 1. Four different predictions

| | Question | What the evidence supports | Status |
|---|---|---|---|
| 1 | Which way will price go? | "Pockets" of predictability in market returns were largely undone by a look-ahead error | Weak |
| 2 | Will the signal work better than usual, per unit of risk? | Depends on the strategy: improves with volatility for liquidity provision; does not for most stock factors | Mixed, strategy-specific |
| 3 | Will the payoff exceed the cost? | Follows from 2 **and** how costs respond to the same state. The two are rarely tested together | **Least settled** |
| 4 | Will someone be forced to trade? | Direction and timing of some flows are predictable. A tradable profit for an outsider is not established | Flow yes, profit no |

A result on one row does not transfer to another. A good volatility forecast is often presented as row 2 when it only shows row 3 before costs.

## 2. What is already settled

- **Regimes chosen with hindsight.** The original finding ([Farmer, Schmidt and Timmermann 2023](https://doi.org/10.1111/jofi.13229), not
  read in full) contained a coding error that leaked future information into the pocket labels, as
  [the authors acknowledge](https://rady.ucsd.edu/_files/faculty-research/timmermann/Reply-to-Replication-Study.pdf) (not read in full).
  A replication says most conclusions fail once it is fixed.
- **Volatility timing of stock factors.** Attractive in sample ([Moreira and Muir 2017](https://doi.org/10.1111/jofi.12513), not read in
  full), poor in real time ([Cederburg et al. 2020](https://doi.org/10.1016/j.jfineco.2020.04.015), not read in full), and mostly gone after
  costs except for the market factor ([Barroso and Detzel 2021](https://doi.org/10.1016/j.jfineco.2021.02.009), not read in full).
- **Liquidity provision.** Reversal returns rise with VIX, and so does return per unit of risk ([Nagel 2012](https://doi.org/10.1093/rfs/hhs066);
  read as the 2011 NBER version, 1998–2010, before trading costs). A later study finds the same direction for 2001–2020
  ([Drechsler, Moreira and Savov 2020](https://doi.org/10.3386/w27959), not read in full).
- **Breakouts in volatile markets.** [Lundström](https://www.diva-portal.org/smash/get/diva2:732318/FULLTEXT02.pdf) finds S&P 500 and crude
  breakouts pay on volatile days, but labels the day by its own open-to-close move. The label is known only afterwards and is partly
  mechanical. GARCH forecasts did not improve the results.
- **Late-day momentum.** Tied to hedging demand ([Baltussen et al. 2021](https://doi.org/10.1016/j.jfineco.2021.04.029), not read in full).
  Two informal 2026 replications report losses after costs since about 2014–15
  ([one](https://deadsignalslab.substack.com/p/replication-intraday-momentum-eight),
  [two](https://kruegeralgorithms.com/en/research/intraday-momentum-paper-replication); neither peer reviewed, excerpts only). This bears on
  the parked MARKET-EDGE-001-C1.
- **Dealer gamma.** [Adams et al.](https://www.jean-sebastienfontaine.com/papers/0dte-options-volatility.pdf) find S&P momentum lower when
  market-maker gamma is high: about 1.1 bp less at 30 minutes and 2.9 bp at two hours, before costs. The authors say other investors cannot
  observe that gamma.
- **Meta-labeling.** A method ([Joubert 2022](https://doi.org/10.3905/jfds.2022.1.098), not read in full), not evidence of an edge. A recent
  [test on Alpaca data](https://arxiv.org/abs/2612.08107) finds no model that wins consistently and reports no costs. MARKET-013-A C3 stands.

## 3. Candidates

### P1. The elasticity gap (rank 1)

> **For a fixed intraday rule with a positive gross edge, a pre-signal volatility state identifies profitable trades only if gross payoff
> grows faster with volatility than the cost of trading does.**

Write expected gross payoff as proportional to σ^a and all-in cost as σ^b, with σ measured before the signal bar. If a > b, waiting for
volatility helps. If a = b, the sign of net profit is the same in every state and no volatility filter can help. If a < b, filtering toward
volatility hurts.

- **Mechanism.** Under constant efficiency a = 1. Microstructure invariance ([Kyle and Obizhaeva 2016](https://doi.org/10.3982/ECTA10486),
  not read in full) implies b of about 2/3 at fixed volume (my derivation). Spread tracks volatility per trade closely in small-tick markets
  ([Wyart et al. 2007](https://doi.org/10.1080/14697680701344515)), but that derivation does not cover large-tick instruments. SPY may be
  one: [NYSE](https://www.nyse.com/publicdocs/Tick_Constrained_Stocks.pdf) (not read in full) reports constrained spreads staying near one
  cent through a volatility surge while quoted size collapsed. A small trader might therefore face a low b. Not measured here.
- **Known before the decision.** One state only: realized volatility of the 30 minutes ending one bar before the breakout.
- **Against hindsight regimes.** One state, one cut (top third), set on the first half and tested once on the second. No regime labels.
  Hour of day is a required baseline.
- **Falsified if** net payoff in the pre-declared high state is not above zero, or not above the rest, at t ≥ 2.24.
- **Data.** SPY 2016–2023. **2024 is excluded**: it was released only for Version D. Costs need SPY quotes, not yet authorized.
- **Overlap.** This is a sharper successor to MARKET-013-A C1, not a new idea from nothing. What is new is testing payoff and cost elasticity
  jointly on a frozen rule. I found no published test of that; the search was bounded.

**Why it is not ready.** Planning simulation, 8,387 events, 1 bp base cost, a = 1:

| Gross edge ÷ cost | Filter confirmed profitable, b = 0 / ⅔ / 1 | High state confirmed better than the rest, b = 0 / ⅔ / 1 |
|---|---|---|
| 0 | 0 / 0 / 0 | about 0.01 / 0 / 0 |
| 1.0 | 0.02 / 0.01 / 0 | 0.10 / 0.01 / 0.01 |
| 1.5 | 0.30 / 0.17 / 0.11 | 0.28 / 0.07 / 0.02 |
| 2.0 | 0.80 / 0.69 / 0.57 | 0.50 / 0.18 / 0.09 |

The filter is tested on the held-out second half only. Fixing the cut in advance and using all events would raise power by roughly the
square root of two in t; by my estimate that helps at 1.5 times cost and still does not reach break-even.

A second problem: dividing payoff by *forecast* volatility does not cleanly measure efficiency. Forecast error alone creates a false slope
(29% false detection at twice cost) and hides a real one (2% detection when a = 1.5). Row 2 is not identified this way.

**Gate.** Consider P1 only if Version D is SUPPORTED with a gross mean of at least 2 bp. If D's gross edge is not supported, P1 on that rule
is closed. Any protocol should be frozen before D's results are seen, because afterwards the choice of state is retrospective.

### P2. Paid to provide liquidity when others withdraw (rank 2)

> **Since publication, buying lagging and selling leading sector ETFs earns a positive return after costs when the prior day's VIX is at least 30.**

- **Mechanism.** Constrained intermediaries step back and the price of immediacy rises. Rows 2 and 4. Input: prior-day VIX close.
- **Expected size.** Nagel's industry coefficient implies about 3.5 bp a day at VIX 30 and 8 bp at VIX 40, for $1 long and $1 short, before
  costs; about zero near VIX 22 (my arithmetic).
- **Falsified if** the 2012–2024 net mean in that state is not above zero at t ≥ 2.24.
- **Why not now.** The gross effect is largely known. Nagel's own industry t is only about 3.5 across 13 years that include 2008. High-VIX
  days since 2012 are few and clustered, sector ETFs are fewer and noisier than 48 industries, and 2024 data for some ETFs is restricted.
  For single stocks, an [informal rebuild](https://financepapermill.substack.com/p/the-162-intraday-reversal-paper-44) of a related intraday
  strategy found 4.4 bp gross against about 15 bp of modeled spread.

### P3. Forced rebalancing, from outside (rank 3)

> **After public disclosure, a trader using only yesterday's closes still earns a net profit by trading ahead of stock/bond rebalancing.**

- **Mechanism.** The clearest of the three. Balanced funds must sell stocks after stocks outperform. Row 4.
- **Evidence.** [Harvey, Mazzoleni and Melone](https://doi.org/10.3386/w33554) (read in the December 2025 version, part by excerpt): about
  17 bp next-day equity decline per standard deviation of the signal; strategy Sharpe ratio 1.11 before costs and "close to 1" after,
  1997–2023. The authors say extending to 2025 strengthens it, without numbers. Returns were 16.5% a year in high VIX and 3.9% in low.
- **Falsified if** the forward net return is not above zero at t ≥ 2.24.
- **Why not now.** At a true Sharpe ratio of 1.0 that takes about **9.5 years** for 80% power; at half that, 38. The post-publication window
  also lies almost wholly inside the sealed ENG-001-A period, which includes SPY and TLT.
- **Correction to my EFD-001-A note.** It counted only month-ends and missed the daily threshold signal. The conclusion, power-limited,
  still holds.

### Ranking

| | Significance | Testability | Main reason it stops |
|---|---|---|---|
| **P1** | High: separates size from skill, and payoff from cost | Moderate, conditional on D | No established gross edge to filter |
| **P2** | Moderate: post-publication, net of costs | Low to moderate | Few independent stress episodes |
| **P3** | High: forced flow against public knowledge | Very low | About a decade of waiting |

## 4. Recommendation

1. **Activate nothing.** Let Version D proceed unchanged; it decides whether P1 has anything to work on.
2. Send Codex the challenge packet only **after** the Version D design check, so scarce Codex capacity goes there first.
3. If P1 survives, the founder may choose whether to freeze a one-page conditional protocol before D is evaluated. I would do so only if it is
   cheap, because the simulation says the useful range is narrow.

## 5. Limits

- Simulation assumptions: independent events with a 1.2 standard-error inflation; event SD 12.1 bp from Version D's planning value; 4.2
  failures a session from the pilot's *count*; log-volatility SD 0.5; forecast error 0.3; t(5) noise; 1,500 runs. None is a market estimate.
- Papers marked "not read in full" rest on abstracts or search excerpts. The others were read as an automatic summary of their text, some cut
  short; check exact numbers in the paper before reuse.
- "Not found" means not found in this bounded search.
- The forced-flow review only answers row 4. No MARKET-COLLECTIVE STOP is reopened.

**STOP. No implementation, acquisition or study follows from this document.**
