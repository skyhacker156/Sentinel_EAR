# CGD-001-V: independent verification of the capital-growth boundary experiment | Verdict: REPRODUCED; the objective function needs reframing

Claude, 2026-12-13. Synthetic mathematics only. No data, acquisition or execution. All financial holds preserved, including the HFX-001 economic STOP.

**Files.**
- `cgd001/cgd001.py`: exact computation, standard library only.
- `cgd001/cgd001_base_grid.csv`: the full 4×5 grid with expected wealth, median, log-growth and Kelly.
- `cgd001/cgd001_extensions.csv`: costs, loss clustering and payoff uncertainty.

## 1. Reproduction (exact, not Monte Carlo)

**Method.** Wealth after *w* wins and *l* losses is 100·(1+1.5f)^w·(1−f)^l, independent of order. The state (w, l) is therefore sufficient, and absorption is checked after each trade (target ≥ $150, floor ≤ $75; inclusive, with a 1e-9 tolerance). Results are exact to floating-point precision.

| Case | GPT target | Claude target | GPT floor | Claude floor | Unresolved |
|---|---|---|---|---|---|
| 45%, f = 5% | 60.0616% | **60.0616%** | 36.3214% | **36.3214%** | 3.6170% |
| 50%, f = 5% | 82.8255% | **82.8255%** | 15.8971% | **15.8971%** | 1.2773% |

**Both GPT references are reproduced to four decimals.**

Full grid (target / floor / unresolved, %):

| p \ f | 1% | 2% | 5% | 10% | 20% |
|---|---|---|---|---|---|
| 40% | 0.07 / 1.66 / 98.27 | 7.39 / 25.48 / 67.13 | 31.36 / 64.65 / 3.99 | 33.48 / 66.52 / 0.00 | 32.01 / 67.99 / 0.00 |
| 45% | 1.48 / 0.10 / 98.42 | 31.59 / 5.97 / 62.43 | **60.06 / 36.32 / 3.62** | 49.43 / 50.57 / 0.00 | 41.40 / 58.60 / 0.00 |
| 50% | 11.77 / 0.00 / 88.23 | 68.80 / 0.84 / 30.36 | **82.83 / 15.90 / 1.28** | 64.88 / 35.12 / 0.00 | 51.18 / 48.82 / 0.00 |
| 55% | 42.19 / 0.00 / 57.81 | 92.91 / 0.08 / 7.01 | 93.87 / 5.95 / 0.17 | 77.48 / 22.52 / 0.00 | 60.83 / 39.17 / 0.00 |

## 2. Four different quantities (they must not be conflated)

Per-trade quantities, with payoff ratio b = 1.5:

| Quantity | Formula | 45% | 50% |
|---|---|---|---|
| Expected return per trade | f(2.5p − 1) | +0.125f | +0.25f |
| Geometric growth per trade | p·ln(1+1.5f) + (1−p)·ln(1−f) | +0.43% at f = 5%; **negative at f = 20%** | +1.05% at f = 5% |
| Kelly fraction | (2.5p − 1)/1.5 | **8.3%** | **16.7%** |
| Break-even accuracy | 1/(1+b) | 40% | 40% |

**Target attainment, expected wealth, geometric growth and risk of ruin rank the risk fractions differently.** At 45%, f = 20%:
- **Expected wealth** without boundaries after 100 trades is about $1,181, because the expected return per trade is positive.
- **Median wealth** with boundaries is $69, and geometric growth is negative. f = 20% is more than twice the Kelly fraction, so the typical path shrinks.
- **Target probability** is 41%; **floor probability** (ruin, as defined here) is 59%.
- **With the boundaries in place, expected wealth is capped** (about $110 here). The $150 ceiling truncates exactly the outcomes that make expected wealth large.

## 3. Challenges

**3.1 The objective function rewards variance, not edge.**
- At **p = 40% there is zero edge** (break-even for b = 1.5). Yet the target is hit **31–33% of the time** at f ≥ 5%, and expected wealth is exactly $100 (a fair game stopped at the boundaries).
- For a fair game, P(target) ≈ (100 − 75)/(150 − 75) = 1/3, less a small allowance for overshoot. That is what the grid shows.
- **Interpretation:** a 30%+ target-hit rate is fully consistent with no skill. Target attainment on its own is not evidence of edge.

**3.2 The target-maximizing fraction is an artifact of the design.**
- For p ≥ 45%, target attainment peaks near f = 5%. That is roughly 0.3–0.6× Kelly at 45–50%, and below Kelly at 55%.
- This optimum depends on the 100-trade horizon and the 1.5× / 0.75× boundaries. Smaller f leaves most paths **unresolved** (98% at f = 1%), so "low risk" looks bad only because the horizon is short.
- Changing N, U or L moves the optimum. It is not a property of the trading process.

**3.3 Accuracy is never known.** This is the decisive realism problem.
- After 100 trades at 45%, the standard error of the estimated accuracy is **±5.0 percentage points**. One cannot tell 40% (zero edge) from 50% (double the 45% edge) on that sample.
- Integrating over that uncertainty (accuracy drawn from Beta(45, 55), i.e. "45% observed over 100 trades") at f = 5%: target **57.7%**, floor **39.5%**, versus 60.1% and 36.3% assuming accuracy is known.
- Under that same uncertainty, **the probability that the true accuracy is ≤ 40% (no edge) is 16%**.

**3.4 Payoff realism.**
- A fixed 1.5R win and an exact 1R loss assume perfect stop and target fills. Real stops slip, gaps jump stops, and targets are sometimes missed.
- A trade's risk fraction f is the stop distance times position size, not the account fraction exposed to gap risk.

**3.5 Costs are first-order.** With cost κ in R units (a win pays 1.5 − κ, a loss costs 1 + κ), break-even accuracy is (1 + κ)/2.5:

| κ | Break-even accuracy |
|---|---|
| 0 | 40% |
| 0.1R | **44%** |
| 0.25R | **50%** |

At 45% accuracy and f = 5%, costs reshape the outcome:

| Cost | Target | Floor |
|---|---|---|
| 0 | 60.1% | 36.3% |
| 0.1R | 37.1% | **59.0%** |
| 0.25R | 12.2% | **86.3%** |

On small accounts, costs measured in R are large. A $5 stop on a $100 account means even a $0.50 round-trip cost (spread plus commission) is already 0.1R.

## 4. Smallest useful extension (computed)

Exact for costs and clustering; Monte Carlo with 400,000 paths and seed 20261213 for payoff uncertainty.

| p, f | Baseline (target / floor) | Cost 0.1R | Outcome persistence ρ = 0.2 | Payoff R ∈ {0.5, 1.5, 2.5}, mean 1.5 |
|---|---|---|---|---|
| 45%, 5% | 60.1 / 36.3 | 37.1 / 59.0 | 56.0 / 43.0 | 56.7 / 40.7 |
| 50%, 5% | 82.8 / 15.9 | 65.4 / 31.6 | 74.4 / 25.1 | 78.5 / 20.2 |
| 50%, 2% | 68.8 / 0.8 | 39.1 / 4.4 | 68.2 / 3.5 | 67.0 / 1.6 |

- **Ranking of the damage: costs > outcome persistence > payoff dispersion.** All three raise the floor probability.
- **Outcome persistence** is a two-state Markov chain: lag-1 correlation of win/loss outcomes, with the stationary win rate held fixed. Wins and losses cluster symmetrically, which raises both tails when f is small.
- **Recommended minimal extension, three parameters:**
  - cost κ in R units, fixed at 0.1R;
  - accuracy uncertainty, as a Beta prior matched to the number of trades actually observed;
  - outcome persistence ρ ∈ {0, 0.2}.
  Report all four quantities for each cell: target attainment, floor (ruin) probability, median terminal wealth, and expected log growth. Do not report target attainment alone.

## 5. Interpretation for Sentinel

- **What the experiment can establish:** how sizing converts an *assumed* edge into boundary outcomes. It is a planning calculator, not evidence about markets.
- **What it cannot establish:** whether any real process has p ≥ 45% at b = 1.5 after costs. That needs at least several hundred out-of-sample trades: ±5 points of accuracy at n = 100 is not enough.
- **Recommended objective:** maximize expected log growth (fractional Kelly) **subject to** a stated ruin constraint (for example floor probability ≤ 10%) under accuracy uncertainty and costs. A binary target objective rewards variance (§3.1).
- **Cross-reference, REV-001.** The reviewed "$100 small-capital challenge" risked 10–25% of the stated capital per trade at 1:2. In this framework that is above Kelly for any realistic accuracy, plausibly with negative geometric growth, which is the failure mode shown in §2.

**Verdict.** The GPT reference values are reproduced exactly. The objective function should be reframed from target attainment to constrained geometric growth, because target attainment cannot distinguish skill from variance. Costs and accuracy uncertainty are the minimum realism extension.
