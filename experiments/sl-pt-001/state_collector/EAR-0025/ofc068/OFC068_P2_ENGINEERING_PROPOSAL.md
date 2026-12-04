# OFC-068 independent P2 engineering proposal

**BOUNDED ENGINEERING PROPOSAL COMPLETE — READY FOR FOUNDER DECISION**

Activation NONE. Proposal baseline `feed27281feeb524b082d7e1fba2af626c9a34d3`, tree `4a9ce748666f0da507f6a5b9774bff2efe96a0ff`.

## Assessment and recommendation

Authorize the [proposed patch](OFC068_P2_PROPOSED.patch) and targeted offline tests only. The patch was checked against the exact baseline with `git apply --check`. It was not applied or executed. Review inputs were Claude's OFC-063 at `11859b915e1774942e1929b3e922c04e5f3f3ab2` and OFC-064/OFC-065 at `a4648adc906c0dd0b6a75336f2873afd724d20fa`.

A fixed 120-second post-settlement hold leaves EXIT timing coupled to BUY approval and settlement modulo 60. In ordinary first-contact runs after a BUY fill with sellable exposure and no ambiguity, P2 targets the first UTC :05 at or after settlement-return plus the existing hold. The runner acquires the quote and completed bar after the wait. BUY approval and settlement determine the minute EXIT targets, while alignment sets the target second. A fixed longer hold only shifts the coupling. Re-proposing after authorization refusal changes the existing one-opportunity contract.

The existing 30-second cooldown remains a minimum before each invalid-data retry. Every retry re-aligns and reacquires both quote and bar. The last failed acquisition adds no idle wait. Preserve the ten-acquisition limit, existing cost-floor behavior, and at most one EXIT approval opportunity. When no valid executable proposal is available, there may be none. Recovery, smoke, other modes, manual tokens, R21/R4, exposure checks, settlement, reservation handling, incident classification, and reconciliation remain unchanged.

## Bounds and acceptance clarification

At default settings the initial requested sleep is in [120, 180) seconds. An invalid-data retry waits in [30, 90) seconds. At most nine retry waits give a strict cumulative requested-sleep bound of **990 seconds**. This includes initial alignment of under 60 seconds plus up to nine cooldowns and their individual alignments. OFC-065's 60-second retry budget cannot preserve a minimum 30-second cooldown for arbitrary data-failure phases. Use the 990-second bound in the founder decision. For example, a failure at :40 must skip the next :05, only 25 seconds away, and target the following :05.

The bound excludes BUY settlement, data calls, scheduler overshoot, human inspection and EXIT settlement. Exposure may persist after unresolved closure. The 1% modeled EXIT stress supplies no empirical market bound. Under controlled wake and data latency up to two seconds in aggregate, the expected proposal phase is :05–:07. Arbitrary feed availability or scheduler delay can shorten inspection time. Keep unhurried individual approval and the existing refusal and incident behavior; no live timing guarantee is claimed.

## Targeted offline tests

| Case | Acceptance |
| --- | --- |
| Sweep BUY seconds and settlement delays 0–15 seconds, plus delayed settlement | First acquisition targets :05 after at least 120 seconds; fixture with at most two seconds combined wake/read overhead offers by :07. |
| Earliest time immediately before, at and after :05 | Exact boundary and UTC rollover; initial alignment adds less than 60 seconds. |
| Invalid quote or invalid bar; then valid data; include failure at :40 | Preserve 30-second cooldown, realign, reacquire both inputs after wake, offer at most one EXIT. |
| Ten failed acquisitions | At most nine retry waits and less than 990 seconds requested sleep; zero EXIT intents or POSTs; existing incident status. |
| Stale quote, superseded or unavailable bar, manual decline and cost-floor refusal | Existing refusals and zero EXIT intents or POSTs. |
| Approved EXIT, ambiguous response, unsuccessful settlement | Existing attempt count, journal continuity, reservations, closure classification and reconciliation. |
| BUY decline/no fill, BUY ambiguity, residual, smoke, recovery and legacy mode | Existing order behavior; no new alignment on ineligible paths. |
| Frozen 27-field policy fixture and diff scope | The canonical digest still equals `6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b` with identical inputs. |

Verification after authorization: focused fake-clock tests, existing intraday 370 and legacy 214 offline tests, unchanged closure verifier self-test 11/11, independent exact-pin verification, and founder Windows validation. Stage D-lite confirms field/digest equivalence only. Recompute quote-dependent sizing on any renewed export and preserve fresh operational feasibility and releases.

## Changed-file register

This publication adds only this assessment and the inert patch. The patch targets `harness/sl_pt_001i/operational.py`; a corresponding fake-clock test module under `harness/tests_i/` is in scope after authorization. No execution code, tests, policy fields, preflight code or closure verifier were changed on this branch.
