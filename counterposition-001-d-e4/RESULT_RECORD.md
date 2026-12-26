# MARKET-COUNTERPOSITION-001-D | Final result

Recorded by Claude, 25 December 2026, from the founder's pasted window text. **Verdict: STOP, row B2, cause MEAN. The one evaluation is spent.**

> Insufficient support for reversal after confirmed failure.

`REPORT.json` SHA-256: `40e40ed258865f9a4c8e89d2cc50d17be51becb687c02490d05f4a3e6afc6f7a`. The report, its digest file and the evidence text in `evidence/`
were rebuilt from the pasted text and match their printed hashes. Awaiting independent verification.

## What was asked

When SPY broke its 30-minute range and closed back inside five minutes later, did price tend to keep moving against the breakout over the next nine minutes?

## What was found, 2016 to 2024

| Measure | Result | Needed |
|---|---|---|
| Usable sessions | 2,241 of 2,246 (99.78%) | at least 98% |
| Confirmed failures | 10,006 | at least 3,000 |
| Standard error | 0.119 bp | at most 0.5 bp |
| **Mean move after a failure, before costs** | **-0.053 bp** | **above 0** |
| **t** | **-0.44** | **at least 2.24** |

The quality gates passed, so this is a STOP and not a NO CONCLUSION. The mean was not above zero, so the test ended at B2.

Reported by the evaluator but **not used for the verdict**:

| Measure | Result |
|---|---|
| Failures minus breakouts that held | -0.097 bp, t -0.65 |
| Rank among 10,000 random-direction means | 3,298. The 97.5th percentile is 0.229 bp |
| First half, second half | +0.030, -0.130 bp |
| Without the best 1% of sessions | -0.275 bp |
| After 1.0 bp cost | -1.053 bp |

## What it means

- **Under this one rule, SPY showed no usable reversal after a failed breakout.** The average move was indistinguishable from zero.
- The design could see an effect of about 0.35 bp 80% of the time by its planning figures. The realized standard error was close to plan (0.119 against 0.113 bp).
- **It does not prove the effect is exactly zero,** or that no breakout pattern exists in any form.
- It rests on Protocol 4.2: negligible covariance between sessions, untested.

## Numbers in the report that should not be chased

| Number | Why not |
|---|---|
| Long-only subset, +0.312 bp, t 1.83 | Descriptive only by the frozen protocol. Below 2.24, and below the 1.0 bp cost |
| "Reverse everything", +0.216 bp, t 2.44 | A descriptive arm, not the hypothesis, and about a fifth of the base cost |
| I0 +7.0 bp and I1 +9.7 bp, t above 40 | They measure from prices that could not be traded. The same illusion appears on pure random data in the synthetic tests |

Testing any of these on SPY would be a new choice made after seeing the result.

## Consequences, already fixed by the protocol

- **Final for this rule on SPY.** No rerun, and no other numbers, windows, instruments or costs under this authorization.
- The rule may not be confirmed on the 2025 to 2026 holdout. **That holdout stays sealed and unspent.**
- The verdict matches the prior recorded before any data: under a 10% chance that P would hold.
- HFX-001 STOP and all other STOPs preserved. No trading. **E4 activation has ended. Activation NONE.**

## Custody

Code identity, integrity summary, request log and all 217 raw pages were unchanged after the run. The founder's raw data stays local and closed.
`check_report.py` re-derives the verdict from the report with the frozen decision code. Its ten checks pass.
