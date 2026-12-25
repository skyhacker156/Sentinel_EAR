# G2-SELECTION-001 · 2 · Exact scientific proposition · Version D

Study: **MARKET-COUNTERPOSITION-001-D** (Version C, `ed42059`, with an earlier sample end; C corrects 001-B, `60ff3d4`, after the HOLD at `baf91f1`; 001-A design
`cfa2befa`). Activation NONE.

## Phenomenon

In SPY's regular session, a price sometimes breaks the range of the previous 30 minutes, then closes back inside it
five minutes later. The question is whether, in the historical record, such confirmed failures were followed by further
movement against the breakout over the next nine minutes, measured from a price available after the failure is visible.

## Population 𝓔

𝓔 is the set of events that `3_PROTOCOL.md` §2 **records**: nonoverlapping breakouts, in usable sessions, with every
bar from k−30 to k+15 present. SPY only, 4 January 2016 to 31 December 2024.

**Membership in 𝓔 is decided in hindsight.** Two of its conditions cannot be known at the entry, the open of bar k+7:

- the session has at most 7 missing minutes over the **whole day**, and a bar at m ≥ 385;
- bars k+7 to k+15 are all present.

Both can select on later market activity, in either direction. The size and sign of that selection are unknown.

| Kind of claim | Status |
|---|---|
| **Historical conditional association within 𝓔** | What this study tests |
| **Prospective, entry-time identifiability** | **Not tested and not claimed.** A trader at bar k+7 could not know whether the event belongs to 𝓔 |

The breakout, its level and the failure flag are all known by the close of k+5. The limit concerns eligibility only.

## Proposition P

> Within 𝓔, among events whose minute-5 close is back across the broken level, the mean return against the breakout
> direction, from the open at minute 6 to the close at minute 15, is:
>
> - **P1:** greater than zero;
> - **P2:** greater than the same mean among events in 𝓔 that held at minute 5;
> - **P3:** greater than the random-sign benchmark: the 97.5th percentile of the mean when each event keeps its realized
>   move and receives an independent artificial sign;
> - **P4:** greater than zero in each half of the sample, and after the best 1% of sessions are removed.

All four are tested **gross of cost**, on the definitions in `3_PROTOCOL.md`. P1 and P2 use t ≥ 2.24 under the
dependence assumption in `3_PROTOCOL.md` §4.2.

**P3 is a benchmark, not an inference about breakout directions.** It holds the realized sizes fixed and ignores the way
events within a session move together. Passing it does not show that actual breakout directions were informative. P4 is
a stability screen and carries no significance guarantee.

## Declared-cost evaluation (secondary, as authorized)

> **Q:** If P holds, does the mean return in P1 still exceed zero after a declared round-trip cost of **1.0 bp** (base),
> and also at **0.6 bp** and **2.0 bp**?

## What a result would and would not mean

| Outcome | Means | Does not mean |
|---|---|---|
| P fails a test | **Insufficient support** for that part of P within 𝓔, under this one rule | That the effect is zero, or that no breakout effect exists in any form |
| P holds, Q fails | An association within 𝓔 whose net return is **not supported** at the declared cost | That the pattern is uneconomic at every cost, or a trading opportunity |
| P and Q hold | The historical association within 𝓔 exceeds the declared cost | An economic edge, or an effect identifiable at entry. Fills, latency, impact and live behaviour are untested |
| NO CONCLUSION | The question was not answered | Evidence for or against P |

No outcome authorizes trading, a forward test, parameter changes or another instrument.

## Prior expectation, recorded before any data

My judgement is under a 10% chance that P holds. The closest published tests are negative before or after costs
(001-A, Stage 1). Under A6′, G2′ is judged on completion, so a clean STOP is a complete result.
