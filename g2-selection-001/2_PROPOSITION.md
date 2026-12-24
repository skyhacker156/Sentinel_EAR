# G2-SELECTION-001 · 2 · Exact scientific proposition

Study: **MARKET-COUNTERPOSITION-001-B** (the frozen successor to the 001-A design, `cfa2befa`). Activation NONE.

## Phenomenon

In SPY's regular session, a price sometimes breaks the range of the previous 30 minutes, then closes back inside it
five minutes later. The question is whether such a confirmed failure carries information about the next nine minutes
that is **not already spent** by the time the failure is visible.

## Proposition P

> Among SPY one-minute rolling-range breakouts, 4 January 2016 to 30 November 2026, whose minute-5 close is back across
> the broken level, the return against the breakout direction, from the open at minute 6 to the close at minute 15, is:
>
> - **P1:** greater than zero;
> - **P2:** greater than the same return after breakouts that held at minute 5;
> - **P3:** greater than the same return in a random direction at the same moments;
> - **P4:** greater than zero in each half of the sample, and after the best 1% of sessions are removed.

All four are tested **gross of cost**, on the definitions in `3_PROTOCOL.md`.

## Declared-cost evaluation (secondary, as authorized)

> **Q:** If P holds, does the mean return in P1 still exceed zero after a declared round-trip cost of **1.0 bp** (base),
> and also at **0.6 bp** and **2.0 bp**?

## What a result would and would not mean

| Outcome | Means | Does not mean |
|---|---|---|
| P fails | No detectable failure-specific reversal under this one rule | That no breakout effect exists in any form |
| P holds, Q fails | A real but uneconomic price pattern | A trading opportunity |
| P and Q hold | The pattern exceeds declared costs in history | An economic edge. Fills, latency, impact and live behaviour are untested |

No outcome authorizes trading, a forward test, parameter changes or another instrument.

## Prior expectation, recorded before any data

My judgement is under a 10% chance that P holds. The closest published tests are negative before or after costs
(001-A, Stage 1). Under A6′, G2′ is judged on completion, so a clean STOP is a complete result.
