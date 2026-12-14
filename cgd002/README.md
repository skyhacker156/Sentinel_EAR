# CGD-002 | Synthetic growth and survival

Reviewed [CGD-001-V](../CGD-001-V.md) at a91d01e951d8215aaf01115cb702227133ba92d2. HFX-001 STOP. Activation NONE. No market observations, estimated trading edge or deployment recommendation.

## Findings

Assume 45% wins, 1.5R gross reward and 0.1R round-trip cost. Arithmetic break-even is 44%. At 5% risk, log break-even rises to 45.5372%. Expected log growth peaks at 1.6234% risk and crosses zero at 3.2511%. A one percentage point overestimate of 45% erases positive growth at every positive fraction. With zero cost the same 5% risk gives +0.4333% expected log growth per trade.

Independent outcomes, starting at $100. Terminal wealth runs all n trades. Hits are cumulative, may overlap and include subsequent reversals. The g column shows 100 times mean log return per trade.

| Risk | n | g (%) | Median $ | Mean $ | Hit ≤75 | Hit ≥150 | Hit ≥200 |
|---:|---:|---:|---:|---:|---:|---:|---:|
|1%|100|+0.01728|101.74|102.53|1.20%|0.148%|0.000003%|
|1%|250|+0.01728|103.12|106.45|9.54%|5.65%|0.083%|
|1%|1000|+0.01728|118.86|128.40|31.45%|44.41%|15.43%|
|2%|1000|+0.01917|121.14|164.85|63.65%|67.07%|45.28%|
|5%|100|−0.06673|93.54|113.31|64.52%|44.89%|21.36%|
|5%|250|−0.06673|79.54|136.66|78.74%|60.59%|40.41%|
|5%|1000|−0.06673|51.31|348.76|91.52%|75.68%|61.89%|

At 5% risk over 1,000 trades, only 26.68% reach $200 before $75 despite 61.89% ever reaching $200. Large winners lift the mean while the median falls. At 1% risk, clustering raises the 1,000-trade floor probability from 31.45% to 42.08% and the $200 probability from 15.43% to 23.45%, with identical g.

**Preservation screen.** Borrow the illustrative 10% maximum probability of ever touching $75 from the prior discussion. This is a modeling choice. Require positive g and the cap under both dependence assumptions. Among the six fractions, maximize worst-case g, breaking ties toward smaller f. For the example, the selected grid fractions are 1%, 0.5% and 0.25% at 100, 250 and 1,000 trades. With true accuracy allowed to fall to 40%, none qualifies. Across the 120 comparable (p ≥ 40%, b, c) combinations, 64 admit some fraction at nominal accuracy and 53 survive the five-point stress at each horizon. These counts depend on grid design and have no empirical frequency interpretation.

## Specification and outputs

- [grid.csv](grid.csv) contains 5,040 rows. Cartesian product of p = 35 to 65% by 5 points, b = 0.5, 1, 1.5, 2, 3, f = 0.25%, 0.5%, 1%, 2%, 5%, 10%, c = 0, 0.1, 0.25, 0.5R, rho = 0 or 0.2, n = 100, 250, 1000. Probabilities and fractions use decimal units. Values between grid points follow the formulas below.
- Current wealth W, gross loss budget R = fW. Binary gross payoffs +bR and −R. Deduct cR in either case. Reinvest after each trade with constant f, continuous sizing, no cash flows, interest, taxes, gaps or extra costs. All multipliers are positive. The $75 floor is absolute, measured after each trade, with no intratrade observations or trailing drawdown. It does not imply bankruptcy.
- Write A = b−c, H = 1+c, u = ln(1+fA), d = ln(1−fH). Expected log return g = pu+(1−p)d. Column ng is E[ln(W_n/100)] = n g. Positive growth requires p > p_zero = −d/(u−d). Changing p by Δ shifts g by Δ(u−d). Growth is strictly concave in f. Its derivative has sign p(1+b)−H−fAH. If A=0 or p(1+b)≤H, all positive f shrink geometric wealth. Otherwise growth decreases above [p(1+b)−H]/(AH). [reversals.csv](reversals.csv) lists all six grid triples with g positive at 0.25% and negative at 10%, with the second zero found by bisection.
- Stationary binary Markov outcomes start with win probability p. P(win | loss) = p(1−rho), P(win | win) = p(1−rho)+rho. Lag-one correlation rho = 0 gives independence. Constant marginal p preserves g by linearity. No adjustment to sizing based on prior outcomes.
- With k wins W_n = 100 exp(ku+(n−k)d). Propagate win and loss probability masses by (time, k, last outcome), starting with a stationary fictitious previous outcome. A win increments k. Median is the first W with cumulative mass ≥0.5. Mean uses the same two-state transition on wealth-weighted masses followed by multiplication by the corresponding return factors. Under independence this reduces to 100[1+f(p(1+b)−H)]^n.
- hit75, hit150, hit200 each absorb at just that barrier. Separate two-barrier runs report firstX (target first), floorX (floor first), openX (neither) by n for X = 150 or 200. Each triple sums to one. Inclusive tolerance $1e−9. No simulation. Double precision, 12 significant digits, extreme tails may underflow or round to zero or one.
- [preservation.csv](preservation.csv) tests nominal p and a separate downside case covering p and p−0.05, held fixed per path. Omit stress below the grid. These endpoints bound intermediate probabilities because each transition increases with p, so common uniform draws produce ordered outcomes. No posterior or confidence level is assumed. NONE means no qualifying grid fraction. Blank metrics then refer to no selection.

## Execution economics

Fixed c means cost is proportional to R. For position notional Q and fractional stop distance s, idealized Q = fW/s. A fixed proportional fee q on round-trip reference notional costs qQ, so c = q/s only when q and s are fixed. With ticket fee F and additional dollar impact I(Q), c = q/s + [F+I(Q)]/(fW). For example, a hypothetical $0.10 fee alone at $100 consumes 0.1R at 1% risk and 0.02R at 5%. At $75 and 1% it consumes 0.1333R. Variable spreads, exit notionals, minimum sizes, rounding and capital limits can also change payoffs or feasibility. Such state-dependent economics require a different transition model and are excluded from the grid.

## Reproduce

From this directory using GCC 14.2 and Python 3.12.16 standard library on Linux, run

```sh
g++ -std=c++17 -O3 growth.cpp -o growth
./growth > grid.csv
python3 summarize.py
sha256sum -c SHA256SUMS
```

Checks include probability conservation, nested barriers, log and wealth moments against the unrestricted distribution, the independent mean formula and both CGD-001-V 100-trade reference pairs. Floating-point libraries can vary in final digits. These are internal checks only.
