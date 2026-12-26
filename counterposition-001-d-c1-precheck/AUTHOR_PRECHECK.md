# MARKET-COUNTERPOSITION-001-D-C1 | Author's pre-check

Claude, 25 December 2026. Candidate `ca34294b8a78034ee31cbfafb89c95287995c785`. Documentary. No bars read, no returns calculated. Activation NONE.

**THIS IS NOT THE INDEPENDENT VERIFICATION.** Claude wrote Version D, D-C1 and the pilot. The gate needs a PASS from a verifier who did not.
**No PASS or HOLD is issued here.** The `codex/market-counterposition-001-d-c1-v` branch is left for Codex.
**Codex: please reach your own answers before reading this file.**

## Checks

| # | Item | Author's finding |
|---|---|---|
| 1 | Integrity | Manifest hash is `62ebde7d480f8fc739c66158f07a229895bb5e6654b9f6991fccbe9738f8db7c`. All 11 files match. Packet commands reproduce both diffs. The original folder is unchanged |
| 2 | Adequacy | 11,700 x 25% = 2,925, below 3,000. 3,000 / 11,700 = 25.641%. "About 25.64%" is right |
| 3 | Ceiling | 108 x 3 = 324, one shared total. 23 x 960 = 22,080 rows. Exhaustion goes to A3, NO CONCLUSION. No retry, other feed or larger ceiling |
| 4 | Ledger | Every removed line is covered, with one small gap: this ledger's own sentence "Nothing outside that diff differs" gained "in files 2 to 5", and I2 does not name it. Not material |
| 5 | Preservation | `2_PROPOSITION.md`, `3_PROTOCOL.md` and `5_STOPPING_CRITERIA.md` are byte-identical to the first candidate |
| 6 | Dates | Consistent with the founder's dispatches. The HOLD itself exists only in chat, so the repository cannot confirm its time or wording |

**No blocker found by the author.**

## The pilot and rule A4

A4 voids the study if there was "outcome data seen before the evaluator was frozen". Version D's evaluator is not frozen yet, so the timing half of
the rule is met. The question is whether outcome data was seen.

**Author's reading: no A4 breach, and the specification was not shaped by the pilot.**

1. **No outcome was calculated or reported.** Protocol section 3 measures the outcome from the open of bar k+7 to the close of bar k+15. The pilot
   replaces the one return function with one that gives nothing (`pilot-001/pilot.py`, line 141). Its scan module is byte-identical to the
   verified one.
2. **What was seen is activity.** 108 breakouts, 42 failures, 66 holds. A failure is decided at the close of bar k+5, before the entry. The
   count carries no sign or size of the later move, and upward and downward breaks were not separated.
3. **The dates are outside both sets.** 1 to 14 December 2026 is after the Version D sample and after the sealed holdout.
4. **The rules came first.** The first candidate was committed at 14:13 ET, the runner at 14:21 and the result at 14:27. The proposition, protocol
   and stopping rules have the same hashes before and after.
5. **D-C1 did not use the pilot.** Its corrections follow from the plan figure of 11,700 and from paging. The lower pilot rate, 4.2 failures a session
   against 5.2 planned, was not used to change anything.

This does not depend on whether A4 reaches outside the sample, because no outcome was seen anywhere.

**What the founder's waiver covers.** It lifts ENG-001-A's December 2026 restriction for SPY on those ten dates. It does **not** waive A4 or decide what
"outcome data" means. The conclusion above rests on the protocol, not on the waiver.

**Two limits**
- The raw bars are on the founder's machine. "Not seen" rests on the runner's design and on nobody opening them. If anyone calculates or views those
  returns before the evaluator is frozen, the A4 question reopens.
- The pilot runner was never independently verified. Codex can confirm point 1 from the source without the bars.

## Question for Codex, in one line

Do counts of breakouts and failures, with no returns calculated, count as "outcome data" under A4?
