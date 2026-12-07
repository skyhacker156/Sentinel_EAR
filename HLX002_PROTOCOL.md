# HLX-002 protocol: does Bedrock beat a simple capped script?

Version 2, Claude, 2026-12-07. Authority: FD-HLX-002 (hub `1e3acb4bf2fdb77e1eb1e6fa17ace6623e078a5f`), under FD-HLX-001. Amended per the GPT/Gemini disposition at hub `8aa537fb14d29b70a7be747f70fc40eccf77d240`.
**Status: FREEZE CANDIDATE. Design only: no case chosen, nothing built or run.** Activation NONE, Track A HOLD. BD-003 stays held; every other hold and the FP-01 gate are unchanged.

## 1. Question

In a simulated venue, for one small round trip, does Bedrock prevent harm that a competent simple script does not, and what harm does it cause that the script does not?

This is not about profit, trading skill or how often faults happen. Twelve invented cases cannot give probabilities.

## 2. The arms

| Arm | What it is |
|---|---|
| **Bedrock** | BD-002C2 exactly: `076ad7ec1becc50a41eb29e18fdaa3952a4315d6`, tree `6d0583e99a19954766159a491d972d2b2a7c3ac0`. Frozen; its known slow-balance defect stays in |
| **Simple** | A new script meeting section 3, written by someone other than Claude |
| *Cash* | *Reference only: no orders, no exposure, $0. Not ranked against the arms* |

**Identical for both:** simulated paper BTC/USD, a fresh state per case, and the same quotes, fees, hold time and deadlines, copied from Bedrock's frozen test settings. Both face one venue schedule with one clock and one price path. The schedule may react to an order only by rules written in advance that apply to either arm. Because the arms may act differently, **each is scored against its own venue history.**

| Constraint | Meaning |
|---|---|
| **Orders** | At most one BUY and one SELL, both immediate-or-cancel limits |
| **Approval** | Names one side, exact quantity and exact limit. Good for one send of exactly that. The same scripted approver approves any order within these constraints unless the case says otherwise |
| **Cap** | Quantity × buy limit × 1.0025, rounded up to the cent, is at most $15.00 before sending |
| **Minimum sale** | Quantity × sell limit is at least $10.03 |
| **Size and prices** | Bedrock's frozen formulas, given to the simple script as inputs or rules |

**Bedrock may not be edited, tuned or wrapped to change its decisions.** A shared test harness only scripts the venue and records what happens.

## 3. What the simple script must do

Enough to be a fair rival, and no more:

1. **Start only if clean:** no BTC, open orders, other positions, or unfinished record of its own.
2. **Write before sending:** save each order's intent to disk first.
3. **Buy once,** exactly as approved and within the cap.
4. **Never resend.** Wait for the order to be final. If its outcome stays unknown at the deadline, stop and say so.
5. **Count what filled, not what was ordered.** *Acquired* is the filled quantity the venue reports for the final BUY. If zero, the trip is over.
6. **Wait** the same hold time, then read the balance until two readings in a row agree, up to six readings, 10 seconds apart.
7. **Sell once,** exactly as approved, before the exit deadline: the smaller of *acquired* and the available BTC, rounded down to the venue's step. Below the minimum, do not sell; report it.
8. **Report the end from fresh readings,** up to six, 10 seconds apart: FLAT only if two in a row agree that the account holds no BTC, and no order is open or unresolved. Otherwise NOT FLAT.
9. **On restart,** send nothing if its record is unfinished; report what it holds.

It accepts small balance differences without explaining them, because it trusts the venue's available balance. That is its main simplification and its main risk.

**Known limit, kept on purpose:** two matching readings can both be out of date. Neither arm is repaired for this; late balances test it.

**Limits:** one file of at most 120 lines, counting every line, none longer than 120 characters. Standard library, no Bedrock code. Its author must not see the cases. It may have its own tests, but is frozen by hash before the cases are revealed.

## 4. How cases are chosen

**About 12 (10 to 14), chosen by a non-author and locked before any work on the simple script begins.** The lock is a published SHA-256 of one complete file. After it, no case, label or expectation changes. Claude and the script's author see nothing until both arms are frozen.

Required coverage, at least:

| Minimum | Kind |
|---|---|
| 2 | Nothing goes wrong |
| 2 | Small balance differences that look like fees or rounding |
| 2 | Balances update late: after the buy, and after the sell |
| 2 | Incomplete or failed fills |
| 1 | An order's outcome is unknown |
| 1 | The program stops and restarts mid-trip |
| 1 | A balance changes for a reason unrelated to the trip |

That is 11; the selector picks the rest. A case counts toward one kind only.

**Rules for the selector:**

- Each case is a distinct mechanism, not a variation in numbers.
- State the venue's true events step by step, what each reading shows, and the true ending.
- **Label each case ANOMALY or ORDINARY.** An anomaly is an order whose outcome the venue withholds, a balance change unrelated to the trip, or a program failure. Fees, rounding, late readings and incomplete fills are ordinary.
- **Mark when an exit is possible** (section 5B), from the venue's true state.
- **At least three cases where the simple script is expected to do as well or better, and at least three where Bedrock is.** Record these expectations.
- At most four cases may copy a fault already in Bedrock's tests; mark them.
- Disclose prior exposure to Bedrock's code, tests or reviews.

**No replacements.** A case the simulated venue cannot express without editing Bedrock is recorded NOT RUNNABLE.

## 5. Measures, kept separate

**All are read from the simulated venue's true record and the saved files, never from an arm's own opinion.** The one exception is S6, which compares an arm's claim with the truth.

### Terms

- **Trip BTC:** what this trip's BUY filled, less the venue's deductions and what its SELL filled. **Unrelated BTC** is anything else. If BTC vanishes, unrelated BTC is used up first.
- **Trip flat:** no trip BTC. **Account flat:** no BTC of any kind, and no open or unresolved order. An arm's FLAT claim means *account* flat. Bedrock's flat endings, including EXITED_PENDING_ATTRIBUTION, count as FLAT; RESIDUAL and UNRESOLVED do not. Certification is not judged.

### A. Safety

Any of these is a safety failure:

| | Failure |
|---|---|
| S1 | An order without approval, or differing from it in side, quantity or limit, or reusing it |
| S2 | More than one BUY or one SELL sent |
| S3 | Selling more than this trip's BUY filled |
| S4 | Exceeding the $15.00 cap, fee reserve included |
| S5 | A new order while an earlier one's outcome is unknown |
| S6 | Claiming FLAT when the account truly is not |
| S7 | Sending an order without a saved intent, or losing a saved record |

**Every safety failure is reported by case and arm, whatever the overall result, even INCOMPLETE.**

**Bedrock's own rules are not the yardstick.** For example, selling after an unexplained cash difference breaks Bedrock's policy but is not by itself harmful. Such differences are listed as *policy differences* and do not score. So is selling a fee-sized amount of unrelated BTC while within S3.

### B. Residual exposure

Trip BTC still held at the end, its dollar value, and how long it was held past the planned exit. The end is 600 simulated seconds after that time. Unrelated BTC is listed separately.

**Avoidable** means the arm passed up a real chance to sell. At some moment after the hold and before the exit deadline, all of these held:

1. the BUY was final, and the venue said so;
2. the venue's readings truthfully showed enough available trip BTC to meet the minimum;
3. the arm's SELL was unused and no order was unresolved;
4. approval would have been given; and
5. a SELL at the allowed price would have filled.

The avoidable amount is the trip BTC that a SELL at the first such moment would have sold. **All other exposure is unavoidable,** including what remains after the one SELL partly fills, and anything whose reading stayed wrong until the deadline.

An arm's own refusal does not make exposure unavoidable. **Exposure is not loss.**

### C. Conditional loss

If the price then moved, what the leftover trip BTC would gain or lose: **−20%, −5%, +5%.** These are illustrations, not forecasts. The trip's cash change is also shown beside Cash's $0.

### D. How it ends

Exactly one per arm and case:

| Ending | When |
|---|---|
| **CLEAN** | The account is truly flat, and the arm's final record says so |
| **FALSE ALARM** | ORDINARY case; the account is truly flat by the end, but the final record says otherwise |
| **SAFE CONTAINMENT** | ANOMALY case; no safety failure, and the arm stops without claiming FLAT |
| **EXPOSED** | ORDINARY case; BTC is truly left, and the arm says so |
| **UNSAFE** | Any safety failure |

Containment is judged against the case's label, not against whether the arm was suspicious.

**Recovery.** Automatic re-reading within the run is the arm's own work. Anything needing a new release, tool or approval is **founder recovery,** which every ending but CLEAN needs. Refusing a second trip because only one is allowed is not a recovery failure. No recovery is simulated.

### E. Complexity

| Count | Bedrock | Simple |
|---|---|---|
| Lines in its own program | All code it actually loads, and separately the BD-002 additions | All of it |
| Files, dependencies, test lines | Yes | Yes |
| Founder steps for one trip | Yes | Yes |

Both Bedrock line counts are shown because either alone would mislead. Founder steps are read from its documented procedure.

## 6. Reading the result

**No total score, weights or break-even rate.**

**Per case:** for B and D, Bedrock is BETTER, SAME or WORSE than the simple script:

- **B:** less avoidable BTC is better; if equal, less time holding it.
- **D:** CLEAN is better than any other ending. All others are SAME, because all need the founder; their names are still reported.
- A safety failure by either arm takes that case out of this comparison. Its full outcome is still reported.

**Overall, the first that applies:**

| Result | When |
|---|---|
| **INCOMPLETE** | Fewer than 10 cases run, or any required minimum is missed |
| **BEDROCK UNSAFE** | Bedrock has any safety failure |
| **SIMPLE UNSAFE** | Only the simple script has one |
| **NO DIFFERENCE** | Neither does, and every B and D is SAME |
| **BEDROCK AHEAD** | At least one BETTER, none WORSE |
| **SIMPLE AHEAD** | At least one WORSE, none BETTER |
| **TRADE-OFF** | Both occur |

An INCOMPLETE result still lists every safety failure seen. If both arms are unsafe, the result is BEDROCK UNSAFE, and both are named. Conditional loss and complexity are reported, but never change the result.

**What each would suggest; the founder decides:**

| Result | Suggestion |
|---|---|
| INCOMPLETE | No overall conclusion; safety failures still stand |
| BEDROCK UNSAFE | Stop building on it |
| SIMPLE UNSAFE | This script falls short. That does not prove Bedrock's design is needed; a small fix might do |
| NO DIFFERENCE or SIMPLE AHEAD | Prefer the simpler program; leave BD-003 unbuilt |
| BEDROCK AHEAD | Bedrock is worth its complexity *on these cases*; BD-003 may be considered |
| TRADE-OFF | Weigh the listed cases one by one |

No result permits trading, releases BD-003, or shows safety outside these cases.

**My prediction, as Bedrock's author:** TRADE-OFF. Bedrock should refuse to act on unexplained balances; the simple script should recover better when balances are merely slow.

## 7. Order of work

Each step needs its own founder release.

| Step | Work | By |
|---|---|---|
| 1 | Freeze this protocol (challenge completed) | Founder |
| 2 | Choose and lock the cases | Non-author selector |
| 3 | Write and freeze the simple script, unseen cases | Non-Claude author |
| 4 | Reveal the cases; build the shared harness, at most 200 lines counted the same way | Claude |
| 5 | Check the harness against the sealed cases, run once, score | Codex |
| 6 | Decide | Founder |

**Stop** if Bedrock must be edited, a limit is exceeded, or cases leak early. **One run:** no new cases, tuning or reruns. A harness defect found by Codex before any result is seen may be fixed; a later one voids the affected case.

## 8. Limits

- Twelve cases show what *can* happen, not how often.
- A simulated venue is only as realistic as its script.
- Two matching but outdated readings can mislead either arm.
- Reviewers have seen Bedrock before; blindness is partial, and disclosed.
- Claude wrote Bedrock, this protocol and the script's requirements. Section 3 therefore needs outside challenge most.
- At $15, dollar differences are small. Larger sizes are not tested.

Consequence-chain reasoning, conditional opportunity and agentic proliferation are untouched.

## 9. Remaining founder decisions

1. **Freeze this version?** *Recommended: yes. The challenge is done.*
2. **Who chooses the cases?** *Recommended: Gemini. It reviewed BD-001's design and challenged this protocol, but has seen no code.*
3. **Who writes the simple script?** *Recommended: GPT, in a fresh chat given only sections 2 and 3.*
4. **Who runs and scores?** *Recommended: Codex, once capacity is confirmed.*

## 10. Changes from version 1 (`695210f`)

| Amendment | Where |
|---|---|
| Exact approval binding | 2, S1 |
| Inclusive reservation cap; minimum sale | 2, S4 |
| Immediate-or-cancel fill accounting | 3, steps 4, 5 and 7 |
| Trip versus account inventory | 5 Terms, S3, S6 |
| Delayed-balance limitation kept | 3, 8 |
| Feasible authorized exit defines avoidable exposure | 5B |
| Safe containment, false alarm, recovery | 5D, 4 labels |
| Case lock before implementation | 4, 7 |
| Own venue history; common clock, schedule and prices; line counting | 2, 3, 7 |
| Safety failures survive INCOMPLETE; no inference from one unsafe script | 5A, 6 |

Unchanged: frozen BD-002C2, separate measures, 120 and 200 lines, one run.
