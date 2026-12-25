# MARKET-STREAM-001-A supplement | Does restricting S1 to quiet regimes create a new proposition?

Methodological answer, 25 December 2026. Documentary, plus a check on invented data. No new study, acquisition or biological work. Version D
untouched. **Activation NONE.**

## Answer

**A distinct question, but not an independent or cleanly identifiable proposition.**

| Asked | Answer |
|---|---|
| Is it scientifically distinct? | **Partly.** "Will calm end?" differs from "how volatile next?" But it is S1 with a condition added, not a new mechanism |
| Can it add information while totals stay normal? | **Possible in principle.** Showing it is harder than it looks, because "within normal range" does not hold the totals fixed |
| Is it identifiable? | **A conditional forecast: yes, with a shuffle control. A "state transition" or "coordination" mechanism: no** |
| Disposition | **Do not open separately.** Keep as one optional, pre-declared secondary test inside S1, which stays on **HOLD** |

## 1. The proposition, stated as strictly as possible

> **S1-Q. Among 15-minute windows labeled quiet in advance, higher within-minute order predicts a move out of quiet in the next window, beyond the exact
> values of the totals, and beyond what a shuffled version of the same measure predicts.**

Without the last clause it is not about order at all (section 3).

## 2. Against the established literature

| Field | What it says | Consequence for S1-Q |
|---|---|---|
| **Critical slowing down** | Before some tipping points a system recovers more slowly, so **both** persistence and variance rise. [Guttal et al. 2016](https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0144198) (excerpts) found none before major crashes in five US and European markets, though variability rose. [Diks, Hommes and Wang](https://doi.org/10.1007/s00181-018-1527-3) (as recorded in TRX-001-A) report mixed results | S1-Q asks for order to rise while variance does **not**. That is not the standard theory and cannot borrow its support |
| **False warnings** | Patterns found by looking back from known transitions produce false alarms ([Boettiger and Hastings 2012](https://doi.org/10.1098/rspb.2012.2085), excerpts). Transitions caused purely by chance give [no early warning](https://arxiv.org/pdf/1307.4415) (excerpts) | Every quiet window must be counted, not only those before a break. Breaks caused by news may have no precursor |
| **Volatility forecasting** | Volatility persists and returns toward normal. Regime models already estimate the [chance of moving from low to high](https://www.sciencedirect.com/science/article/abs/pii/S1544612326009530) (excerpt, daily) | "Quiet ends" is partly ordinary drift back to average. That is the benchmark to beat |
| **Long calm before crises** | Prolonged low volatility predicts banking crises ([Danielsson, Valenzuela and Zer 2018](https://doi.org/10.1093/rfs/hhy049), abstract) | Years, through borrowing and leverage. No bearing on 15 minutes |
| **Event streams** | Order-book liquidity predicts market volatility [15 minutes ahead](https://www.federalreserve.gov/pubs/feds/2014/201445/201445pap.pdf) and jump-prediction models exist (excerpts) | Predictability at this horizon is not new. Depth is a rival explanation, and trades alone do not show it |
| **The closest precedent** | VPIN, an order-flow warning signal, was reported to predict volatility. [Andersen and Bondarenko 2015](https://kellogg.northwestern.edu/faculty/research/detail/2015/assessing-measures-of-toxic-order-flow-and-early-warning) (abstract) conclude it did so **only because its errors rose with volatility** | This is exactly how S1-Q would fail |

I found no published test of S1-Q in this form. The search was bounded, and an untested question is not a promising one for that reason alone.

## 3. "Normal range" does not hold the totals fixed

Two windows can both be quiet while one is clearly livelier. A range is a coarse filter, and the measured total is itself noisy.

**Check on invented data** (200 runs of 500 sessions). I built a "coordination" gauge containing **no order information**: just volatility measured a second
time, with more noise. Then I kept only the quiet third and controlled for the measured total.

- It "warned" of exits from quiet in **100% of runs** (average z of +8.5; odds 1.65 times higher per standard deviation).

So **extra predictive value inside a quiet regime does not show temporal organization.** The same trap applies to S1. The decisive comparison is not
"measure against baseline" but **"real measure against its own shuffled copy"**, using the same totals.

Even that leaves two confounders: bid-ask bounce and market depth. A pass would mean "within-minute order carries information", not "traders are
coordinating".

## 4. Can dependence rise while variance stays normal?

In the simplest persistent process, with constant shocks, variance is proportional to 1 ÷ (1 − persistence²):

| Persistence rises from 0.2 to | Variance rises by |
|---|---|
| 0.4 | 14% |
| 0.5 | 28% |
| 0.8 | 167% |

- **Moderate** increases can hide inside a wide "normal" band. The idea is therefore not impossible, but the total is moving and a finer measurement would
  see it.
- For variance to stay truly flat, shocks must shrink by just enough to offset the rise. S1-Q would have to explain why.

## 5. What the restriction costs

- **Quiet must be defined in advance,** from earlier data only, by time of day. Lunchtime is always quiet, and quiet always ends near the close.
- **"Exit" must be one fixed rule,** set beforehand, with a gap between measurement and outcome so a break already under way is not counted.
- **Measurement gets weaker.** Quiet seconds are mostly "no change", so there is less order to measure.
- **Sample shrinks to a third, and exits are rare.** If 10% of quiet windows end in an exit:

| Sessions | Quiet windows | Exits | Smallest detectable odds increase per standard deviation* |
|---|---|---|---|
| 120 (S1 sketch) | 920 | 92 | 40% to 66% |
| 500 | 3,833 | 383 | 18% to 28% |
| About 2,000 (all of 2016–2023) | 15,310 | 1,531 | 9% to 13% |

*Second figure assumes errors 1.5 times larger.

S1's planned sample could detect only an implausibly strong effect here.

## 6. Recommendation

1. **Do not create a separate track.** S1-Q inherits all of S1's problems and adds rarer outcomes, more definitions to choose and a stronger volatility
   confounder.
2. If S1 is ever opened, S1-Q may be **one** secondary test: a single quiet definition, a single exit rule, and the shuffled comparison as the deciding
   criterion. It cannot rescue a failed S1.
3. **Clarification to S1:** improvement over the baseline alone is not evidence of order. The shuffled comparison is necessary, not optional.
4. Use the words "exit from quiet", not "critical transition", "pressure" or "coordination". The data could not support those.

**What would change this view:** a mechanism that predicts order rising *before* any total moves, with a stated reason variance stays flat and a stated sign.

## 7. Provenance and limits

The Quiet-Regime Biological Pressure Notes were not found in the repository under the terms searched, so I have not read them and nothing here relies on them.
No biological claim was used. Sources marked "excerpts", "excerpt" or "abstract" were not read in full. The invented-data check shows that a false signal is
possible, not how common it is in markets.
