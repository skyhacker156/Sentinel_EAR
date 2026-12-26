# RESEARCH-LEVERAGE-001-A | Where earlier stopping was possible, and what follows

Sentinel Labs / Subutai · Claude · 25 December 2026. Repository evidence only. No new data, simulation, implementation or reopened line. All STOPs preserved.
**Activation NONE.**

## Answer

1. **Several market studies were built before anyone checked whether their design could answer the question.** The facts needed for that check were usually already written down.
2. **A short pre-build check could stop such designs earlier.** It should reject a *design*, never a *hypothesis*.
3. **Its false-rejection rate cannot be measured from this record.** No Sentinel market study has produced a supported effect, so there is no true positive for a screen to
   lose. Any claim that a screen is "safe" would be unfounded.
4. **None of this is new.** It is power analysis, feasibility review, futility stopping and stage gates. Sentinel already adopted most of it in SL-GOV-FOUNDATION-001.
5. **No acceleration is shown.** The savings below are hindsight.

**Read with care.** I wrote much of the work judged here, so this is an author assessment and has not been independently reviewed. Commits are a rough proxy for effort. Founder
time is not recorded in Git. The Ripeness repository, where HFX-001 lives, was not opened; its figures come from records here. CCR-001-E's output was never published.

## 1 and 2. What could have stopped earlier, and what was known

| Study | Outcome | Known before the expensive stage | Earliest defensible stop |
|---|---|---|---|
| **CCR-001** (BTC, 24 h) | INCONCLUSIVE | Planned standard error 27 to 36 bp. The "bounded null" verdict needed a 95% interval inside ±50 bp, but the planned interval was ±53 to ±71 bp. **On planning values that verdict could not be reached.** | At design. A redesign, not a rejection |
| **MARKET-RADAR-001-B** | INCONCLUSIVE, twice | The design said about 69 independent units were needed and at most 40 existed, and called INCONCLUSIVE "a likely and acceptable outcome" | At design |
| **MARKET-005 to 012** (one session) | INCONCLUSIVE | `MARKET-005-B`: "Ending in INCONCLUSIVE is the expected result at current data volume." Seven more commits followed | After 005-B, for any inferential claim |
| **MARKET-012**, stable-pair arm | Uninformative | A count without outcomes would have shown that almost no pairs qualified (234 of 243 and 266 of 270 excluded) | Before the run |
| **BB-004** (three 180 s recordings) | INSUFFICIENT DATA | P2 stated at most two primary points a recording. Three recordings give at most six against a minimum of five, so almost any missing point ends it. Each rule ended with 2 to 4 | Before recording |
| **PRED-001A** (15 minutes, BTC) | STOP | At most 14 decision points. 12 feature and symbol cells were examined | Before analysis. Cheap anyway: 3 commits |
| **PRED-002** (30 s order book) | Captured 1 of 50 sessions | "Power: not computed." At 84 usable rows a session, the minimum needs about 36 sessions. **For trading use, cost already ruled it out** (below). It was framed as prediction, not economics | At design, for any economic purpose |
| **COUNTERPOSITION-001** (SPY) | Verified STOP | Prior under 10%. The nearest published test showed 0.1 to 0.7 bp before costs, against 0.5 to 0.6 bp cost | **No fact ruled it out.** It was run because G2′ rewarded completion. That was a fair reason |

**The cost bound for PRED-002.** HFX-001 (adopted 7 December) put a BTC round trip at 52.68 bp and the hour-long moves in the best tenth of windows, chosen with hindsight, at 109.36 bp.
Scaled by the square root of time, that is about 10 bp at 30 seconds. Even with perfect foresight, trades in that best tenth would lose on average. The scaling is approximate, but the gap is fivefold.

**Good early stops already happened.** ECC-002 stopped on documents (stale data, wrong start date). ABS-001, CCR-002 and MARKET-013 stopped before any build. HFX-001 closed
CSL-001 before it ran. The habit exists. It was applied unevenly.

## 3. Reusable parts

| Part | Evidence of reuse |
|---|---|
| Date-bounded, capped, one-pass downloader | The MARKET-014-A probe was reused in COUNTERPOSITION and the pilot |
| Integrity checks, custody chain, single-use locks, code-bound permits | Carried from Version C to D unchanged |
| Session-clustered statistics, random-direction benchmark, ordered verdict code | Same |
| NYSE session list 2016 to 2026, synthetic fixtures, deliberate-fault suite | Same, with counts updated |
| Windows run procedure: separate prompts, pinned blocks, evidence copy | Used for W1, E3 and E4 |

Seven of nine source modules went from C to D byte-identical, so Codex could review a small difference. **That is reuse inside one study.** Reuse across different questions is not yet shown
beyond the probe. The scan and return rules are specific to this study.

## 4. Where effort went unnecessarily

- **Building before settling a known conflict.** ENG-001-A sealed 2025 and 2026 on 18 December. COUNTERPOSITION's sample ran to November 2026. Codex flagged the overlap at 20:00 on
  24 December. The Version C code was published at 21:37 and went through two more HOLD rounds before the end date was ruled on the next day. That caused Version D, its correction, a second
  implementation and a second verification.
- **Order of work.** 33 of COUNTERPOSITION's 42 commits came before the first study data. The download and its evidence took about 4 minutes, the evaluation and its evidence about 1.
  **Computation was not the constraint. Preparation was.**
- **My errors.** A wrong 25% figure was one of two findings behind a HOLD. A quoting defect wasted one founder-run Windows attempt. The stability rule in MARKET-012 was my specification error.
- **Work that did not reach a review.** Five exploratory packets on 25 December pushed the queue to 6 of 3 and were parked unread.
- **The trading apparatus.** The SL-PT line and its successors account for about 475 of 1,297 commits (37%), mostly before HFX-001 tested whether the venue's cost could be cleared. Its stated aim was
  governed execution, not profit, so this is not simply waste. As a route to an economic result, the cost question should have come first.
- **Not waste:** the HOLDs. Codex's reviews of the Version C code found three real defects before any data was touched.

## 5. Can a general early-rejection procedure be written?

**Partly.** Five checks can be applied before building, using only facts available then:

| Check | Rule | On failure |
|---|---|---|
| **R1 Reachable verdicts** | On planning values, every verdict in the decision table can occur | Redesign |
| **R2 Capacity** | The data can supply the required independent units, with a margin for losses | Redesign or wait for data |
| **R3 Cost bound** | *Only if the claim is economic:* the best tenth of moves, chosen with hindsight, exceeds the round-trip cost on average | Stop the economic claim. A scientific claim may continue |
| **R4 Asset conflict** | The sample overlaps no sealed, exposed or licence-held data | Founder ruling before any code |
| **R5 Blind count** | Eligibility rules are counted without outcomes before the run | Redesign |

**What keeps false rejection low, and what does not**
- R1, R2, R4 and R5 reject the design. The idea survives and can return with more data. They are arithmetic, so they are only as good as their inputs.
- R3 uses an upper bound, so it rejects only what picking the best tenth in hindsight could not save on average, *if* the cost and move figures hold for that instrument. BTC figures do not bind thin altcoins.
- **Do not turn policy thresholds into gates.** HFX-001's 10% rule would have rejected COUNTERPOSITION at a planning ratio of 0.103, and HFX-001's own 24-hour cell missed by about 1%. Small input
  errors flip such rules.
- **Do not reject on a low prior or an author's hunch.** That is where good ideas would be lost.
- **A counterexample to R1.** MARKET-012 would have failed it, yet it gave a useful finding: about a quarter of MARKET-011's effect came from choosing quiet controls. A failed check should therefore permit a
  study openly labelled descriptive.

**Retrospective against prospective.** Section 1 was written knowing the outcomes. The rules use only prior facts, but I chose them after seeing which studies failed, so they fit this record by
construction. They have not been tested on anything.

## 6. Beyond established methods?

**No.** From general knowledge, without a literature search, as the scope required:

| Here | Established equivalent |
|---|---|
| R1, R2 | Power analysis, equivalence-test planning |
| R3 | Feasibility bound, perfect-information bound |
| R4, R5 | Data-access review, blinded pilot counts |
| An early look at outcomes | Group-sequential futility stopping (Wald and later) |
| Cheap checks first | Screening, stage-gate and value-of-information planning |

The combination may be convenient for a one-founder, multi-model workflow. That is a practical claim, not a research contribution, and it is untested.

## Opportunities, ranked

**1. Add the five checks to the front of every proposal.** *Evidence: strongest here. Seven cases in Section 1, plus the seal conflict. Cost: about one page a study, no code.*
It extends SL-GOV-FOUNDATION-001, whose F2 and F5 already cover part of R2 and R3. R1, R4 and R5 are the additions. Risk: paperwork that is filled in without thought. Guard: any
check may be answered "fails, proceeding as descriptive".

**2. Freeze the COUNTERPOSITION toolkit as a shared base and review only differences.** *Evidence: moderate, one study. Cost: a separate authorization, some refactoring and one full review.*
It pays only if another study needs one-minute US equity bars. **None is planned, so it should wait** for one.

**3. For economic questions only, take one early look on a slice set aside for it, before building the full apparatus.** *Evidence: weakest, a calculation. Cost: moderate, and it uses up data.*
Using COUNTERPOSITION's planning error, one year of nine gives a standard error of about 0.34 bp. A rule "stop if the 95% upper bound is under the 1.0 bp cost" would stop a true zero effect about 90%
of the time and wrongly stop a true 1.35 bp effect about 0.4% of the time. It would also stop a real but untradeable 0.35 bp effect about 61% of the time. So it suits money questions and would
damage scientific ones. It assumes a stable effect and normal errors, and it must be written into the protocol before any look.

## Recommendation

Adopt opportunity 1 as a one-page trial on the next proposal, whenever there is one. Record for each check whether it changed the decision and whether it was right in the end. After several
studies that would give the first real evidence. Leave 2 and 3 on file. **This is not a reason to start a new study.** No decision has been made on any of them.
