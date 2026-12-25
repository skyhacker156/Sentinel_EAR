# G2-SELECTION-001 · 5 · Explicit stopping criteria · Version C

Frozen with `3_PROTOCOL.md`. Applied once, in order, to the single run's report. The first match decides.

## Outcome classes

| Class | Meaning | Says anything about P? |
|---|---|---|
| **STOP** | A defined statistic failed its threshold: insufficient support within 𝓔 | Yes |
| **P SUPPORTED (gross)** | Every defined test passed, under the dependence assumption in Protocol §4.2 | Yes |
| **NO CONCLUSION** | The data or a required statistic could not support a test | **No, in either direction** |
| **VOID** | The run broke the protocol | No |

- **Precedence:** A1, A2, A3, then B1 to B6, then C. **A4 overrides every other label, whenever the deviation is found.**
- NO CONCLUSION is never reported as a STOP, and a STOP is never softened to NO CONCLUSION. Neither permits a rerun.
- A5 concerns G2′ accounting only. It does not change a scientific label.
- Every completed evaluation gets exactly one class from the table above. If no row matches, the evaluator is defective
  and the run is VOID.

## A. Study-level stops, before or outside the run

| # | Condition | Disposition |
|---|---|---|
| A1 | Design verification is not PASS by 2027-02-19 | No execution. G2′ is recorded as partial. No redesign under deadline |
| A2 | E0 probe is not all PASS. Strict 403 STOP, no retry | **NO CONCLUSION, data inaccessible.** No paid plan, no substitute feed |
| A3 | Any acquisition-integrity check I1 to I7 fails (`4_DATA_REQUIREMENTS.md`), including any 403 or a need for more than 393 requests. Missing minutes alone never trigger A3 | **NO CONCLUSION, acquisition integrity.** B is not evaluated |
| A4 | Any deviation: code not matching its verified hash, a changed parameter, a second run, or outcome data seen before the evaluator was frozen | Run **void**. Recorded, not repeated |
| A5 | Result not committed by 2027-03-19 | G2′ is recorded as partial |

## B. Decision rules on the run, first match wins

| # | Rule | Disposition |
|---|---|---|
| B1 | Usable sessions (𝒰) below 98% of sample sessions (𝒮), failures n_C < 3,000, the clustered SE of C invalid, or that SE above 0.5 bp. Checked in that order | **NO CONCLUSION, data quality** |
| B2 | Mean C ≤ 0, or t(C) < 2.24 | **STOP: insufficient support for reversal after confirmed failure** |
| B3-V | n_H = 0, or the contrast or its SE is undefined or invalid | **NO CONCLUSION, contrast undefined** |
| B3 | Contrast C − H ≤ 0, or its t < 2.24 | **STOP: insufficient support for failure-specific information** |
| B4-V | The random control is undefined | **NO CONCLUSION, control undefined** |
| B4 | Mean C not above the 97.5th percentile of the 10,000 random-direction means | **STOP: does not exceed the random-sign benchmark** |
| B5-V | Either half, or the trimmed set, has no failures or an undefined mean | **NO CONCLUSION, stability undefined** |
| B5 | Mean C ≤ 0 in either half, or after trimming the top 1% of sessions | **STOP: unstable** |
| B6 | No earlier row applied, and B2 to B5 were all evaluated and passed | **P SUPPORTED (gross)**. Go to C |

- Each "V" row is checked immediately before the decision it protects. A STOP already reached at an earlier row stands,
  whatever is undefined later.
- The B1 limits, 2.24 and the percentile are unchanged from B. The 98% test is computed in integers: 100 |𝒰| < 98 |𝒮|.

## C. Declared-cost evaluation, only after B6

| # | Rule | Label |
|---|---|---|
| C0 | Any quantity needed for C1 is undefined | **Q NOT EVALUABLE.** P SUPPORTED (gross) stands |
| C1 | Mean C_net at 1.0 bp ≤ 0, or t < 2.24, or ≤ 0 in either half or after trimming | **Net return not supported at declared base cost** |
| C2 | C1 passed, but C_net at 2.0 bp ≤ 0 or t < 2.24 | **Survives base cost; cost-sensitive** |
| C3 | Otherwise | **Survives declared stress cost** |

- If only a 2.0 bp quantity is undefined after C1 passes, the label is **Survives base cost; stress not evaluable**.
- The 0.6 bp result is reported separately and carries no label.
- **No outcome in C can change the P result.** "Survives" describes historical returns within 𝓔, not feasibility.

## Permanence

- Every STOP is final for this rule on SPY. NO CONCLUSION and VOID also end this authorization. No rerun with
  other numbers, windows, instruments or costs.
- No label in B or C establishes an economic edge. None authorizes trading, a forward test, QQQ, quotes or
  optimization. Any next step needs a new founder dispatch citing this result.
- A STOP is a research decision about this rule, not an impossibility claim.
- Whether a committed NO CONCLUSION counts as a finished study under A6′ is a founder question. This packet does not
  decide it.
