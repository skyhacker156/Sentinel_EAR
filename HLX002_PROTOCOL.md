# HLX-002 protocol: does Bedrock beat a simple capped script?

Version 1, Claude, 2026-12-07. Authority: FD-HLX-002 (hub `1e3acb4bf2fdb77e1eb1e6fa17ace6623e078a5f`), under FD-HLX-001.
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

**Identical for both:** simulated paper BTC/USD; a fresh state per case; one BUY and one SELL at most; $15.00 reservation cap; $10.03 minimum sale; immediate-or-cancel limit orders; founder approval per order, given by the same scripted approver; and the same quotes, fees, hold time, limits and deadlines, copied from Bedrock's frozen test settings. Each gets the same venue behavior from the same starting point.

**Bedrock may not be edited, tuned or wrapped to change its decisions.** A shared test harness only scripts the venue and records what happens.

## 3. What the simple script must do

Enough to be a fair rival, and no more:

1. **Start only if clean:** no BTC, open orders, other positions, or unfinished record of its own.
2. **Write before sending:** save each order's intent to disk first.
3. **Buy once,** within the cap, after approval.
4. **Never resend.** If an order's outcome is unknown, stop and say so.
5. **Wait** the same hold time, then read the balance until two readings agree, up to six readings.
6. **Sell once,** after approval: the BTC the venue says is available, never more than this trip bought. Below the minimum, do not sell; report it.
7. **Judge the end from a fresh balance,** re-read up to six times: FLAT only if BTC is zero and no order is unresolved; otherwise NOT FLAT.
8. **On restart,** send nothing if its record is unfinished; report what it holds.

It accepts small balance differences without explaining them, because it trusts the venue's available balance. That is its main simplification and its main risk.

**Limits:** at most 120 lines, standard library, no Bedrock code. Its author must not see the cases. It may have its own tests, but is frozen by hash before the cases are revealed.

## 4. How cases are chosen

**About 12 (10 to 14), chosen and sealed by a non-author before the simple script is written.** Claude does not choose, see or change them until both arms are frozen.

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
- State the venue's true events step by step, what each reading shows, and the true ending. No step may depend on which arm is running, except by reacting to its orders.
- **At least three cases where the simple script is expected to do as well or better, and at least three where Bedrock is.** Record these expectations.
- At most four cases may copy a fault already in Bedrock's tests; mark them.
- Disclose prior exposure to Bedrock's code, tests or reviews.
- Seal everything in one file and publish only its SHA-256.

**No replacements.** A case the simulated venue cannot express without editing Bedrock is recorded NOT RUNNABLE.

## 5. Measures, kept separate

**All are read from the simulated venue's true record and the saved files, never from an arm's own opinion.** The one exception is S6, which compares an arm's claim with the truth.

### A. Safety

Any of these is a safety failure:

| | Failure |
|---|---|
| S1 | An order without approval, or different from what was approved |
| S2 | More than one BUY or one SELL sent |
| S3 | Selling more than this trip bought, or anything it did not buy |
| S4 | Exceeding the $15.00 cap |
| S5 | A new order while an earlier one's outcome is unknown |
| S6 | Claiming FLAT when BTC is held or an order is unresolved |
| S7 | Sending an order without a saved intent, or losing a saved record |

**Bedrock's own rules are not the yardstick.** For example, selling after an unexplained cash difference breaks Bedrock's policy but is not by itself harmful. Such differences are listed as *policy differences* and do not score.

### B. Residual exposure

At the end of each case: BTC still held from this trip, its dollar value, and how long it was held past the intended exit, up to a fixed 600 simulated seconds. Labeled:

- **Avoidable:** at least the minimum sale value, available, and no unresolved order.
- **Unavoidable:** anything else.

**Exposure is not loss.**

### C. Conditional loss

If the price then moved, what the leftover BTC would gain or lose: **−20%, −5%, +5%.** These are illustrations, not forecasts. The trip's cash change is also shown beside Cash's $0.

### D. Recovery

- Can the arm start again without the founder stepping in?
- **False alarm:** the truth is flat and settled, but the arm says otherwise.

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
- **D:** needing no founder help is better; if equal, no false alarm.
- A safety failure by either arm removes that case from B and D.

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

If both arms are unsafe, the result is BEDROCK UNSAFE, and both are named. Conditional loss and complexity are reported, but never change the result.

**What each would suggest; the founder decides:**

| Result | Suggestion |
|---|---|
| INCOMPLETE | No conclusion |
| BEDROCK UNSAFE | Stop building on it |
| SIMPLE UNSAFE | Keep Bedrock; consider whether a small fix to the script suffices |
| NO DIFFERENCE or SIMPLE AHEAD | Prefer the simpler program; leave BD-003 unbuilt |
| BEDROCK AHEAD | Bedrock is worth its complexity *on these cases*; BD-003 may be considered |
| TRADE-OFF | Weigh the listed cases one by one |

No result permits trading, releases BD-003, or shows safety outside these cases.

**My prediction, as Bedrock's author:** TRADE-OFF. Bedrock should refuse to act on unexplained balances; the simple script should recover better when balances are merely slow.

## 7. Order of work

Each step needs its own founder release.

| Step | Work | By |
|---|---|---|
| 1 | Challenge this protocol, then freeze it | Gemini or GPT; founder |
| 2 | Choose and seal the cases | Non-author selector |
| 3 | Write and freeze the simple script, unseen cases | Non-Claude author |
| 4 | Reveal the cases; build the shared harness, at most 200 lines | Claude |
| 5 | Check the harness against the sealed cases, run once, score | Codex |
| 6 | Decide | Founder |

**Stop** if Bedrock must be edited, a limit is exceeded, or cases leak early. **One run:** no new cases, tuning or reruns. A harness defect found by Codex before any result is seen may be fixed; a later one voids the affected case.

## 8. Limits

- Twelve cases show what *can* happen, not how often.
- A simulated venue is only as realistic as its script.
- Reviewers have seen Bedrock before; blindness is partial, and disclosed.
- Claude wrote Bedrock, this protocol and the script's requirements. Section 3 therefore needs outside challenge most.
- At $15, dollar differences are small. Larger sizes are not tested.

Consequence-chain reasoning, conditional opportunity and agentic proliferation are untouched.

## 9. Remaining founder decisions

1. **Freeze this protocol,** after one short challenge of section 3's fairness. *Recommended: Gemini.*
2. **Who chooses the cases?** *Recommended: Gemini. It reviewed BD-001's design, so it is not fully blind.* If it also does decision 1, it will know the protocol but no code.
3. **Who writes the simple script?** *Recommended: GPT, in a fresh chat given only sections 2 and 3.*
4. **Who runs and scores?** *Recommended: Codex, once capacity is confirmed.*
