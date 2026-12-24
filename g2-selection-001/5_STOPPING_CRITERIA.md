# G2-SELECTION-001 · 5 · Explicit stopping criteria

Frozen with `3_PROTOCOL.md`. Applied once, in order, to the single run's report. The first match decides.

## A. Study-level stops, before or outside the run

| # | Condition | Disposition |
|---|---|---|
| A1 | Design verification is not PASS by 2027-02-19 | No execution. G2′ is recorded as partial. No redesign under deadline |
| A2 | E0 probe is not all PASS (403 rule as ruled) | **NO CONCLUSION, data inaccessible.** No paid plan, no substitute feed |
| A3 | Acquired data fails the completeness check, or more than 393 requests are needed | **NO CONCLUSION** |
| A4 | Any deviation: code not matching its verified hash, a changed parameter, a second run, or outcome data seen before the evaluator was frozen | Run **void**. Recorded, not repeated |
| A5 | Result not committed by 2027-03-19 | G2′ is recorded as partial |

## B. Decision rules on the run, first match wins

| # | Rule | Disposition |
|---|---|---|
| B1 | Usable sessions below 98% of sample sessions, failures n_C < 3,000, or the clustered SE of C above 0.5 bp | **NO CONCLUSION** |
| B2 | Mean C ≤ 0, or t(C) < 2.24 | **STOP: no reversal after confirmed failure** |
| B3 | Contrast C − H ≤ 0, or its t < 2.24 | **STOP: no failure-specific information** |
| B4 | Mean C not above the 97.5th percentile of the 10,000 random-direction means | **STOP: not distinguishable from random direction** |
| B5 | Mean C ≤ 0 in either half, or after trimming the top 1% of sessions | **STOP: unstable** |
| B6 | All of B2 to B5 passed | **P SUPPORTED (gross)**. Go to C |

## C. Declared-cost evaluation, only after B6

| # | Rule | Label |
|---|---|---|
| C1 | Mean C_net at 1.0 bp ≤ 0, or t < 2.24, or ≤ 0 in either half or after trimming | **Does not survive declared base cost** |
| C2 | C1 passed, but C_net at 2.0 bp ≤ 0 or t < 2.24 | **Survives base cost; cost-sensitive** |
| C3 | Otherwise | **Survives declared stress cost** |

## Permanence

- Every STOP is final for this rule on SPY. No rerun with other numbers, windows, instruments or costs.
- No label in B or C establishes an economic edge. None authorizes trading, a forward test, QQQ, quotes or
  optimization. Any next step needs a new founder dispatch citing this result.
- A STOP is a research decision about this rule, not an impossibility claim.
