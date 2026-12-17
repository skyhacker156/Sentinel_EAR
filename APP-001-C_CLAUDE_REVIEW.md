# APP-001-C — Practical capability selection (Claude)

Sentinel Labs / Subutai / APP-001 · 16 December 2026 · Independent feasibility review; documents only. No experiment, code, replay, data access or trading. MINI closed. HFX-001 STOP. Activation NONE.

Dispatch: `BND_CLOSEOUT.md` and `APP-001_Claude.txt` on `dispatch/app-001-c` at efc4cc2643f93c5187c47e7db748b8b12270205f.

Documents read, by pin:

- 250d983 `trx001_mini011/PLAN.md`
- 45cb8f8 `trx001_mini011_e/README.md` and `run/aggregate.json`, summary fields only: status COMPLETE, verified seeds [1, 2, 3], C1–C9 all pass, class SIGN-MISMATCH DOMINANT, no problems
- e12af8f `mini-rep-001/README.md`

## 1. Research efficiency (MINI-011)

- **Operator's action:** abort the remaining seeds after a failure.
- **Baseline:** the frozen run. It is serial, uses all three seeds, and runs within the one-launch, 1,200-second budget.
- **Earliest admissible evidence:** the first seed result, or the first mandatory-control result, that violates a necessary condition.
- **What an early failure fixes.** The positive class is a conjunction. It requires:
  - both source directions CONFIRMED with strictly positive lower bounds in every seed;
  - P0 SUPPORTED;
  - every control passing.

  So one failing seed or control logically fixes "primary target not met" for every admissible remaining observation. A positive result can never be fixed early, because it needs the last seed and the last control.
- **What it does not fix: the required output.** PLAN.md requires the actual class or the withholding reason, every seed, source intervals, reassigned gains, and P8 diagnostics. Incomplete evidence must stay under HOLD.
- **First point where a shortcut changes the required output:** reporting "not SIGN-MISMATCH DOMINANT" after a failing seed 1. That answers a narrower question and replaces the required class-or-reason and per-seed report.
- **Cancellable downstream work:** none. The plan forbids follow-on runs and closes the series after reporting, whatever the outcome.
- **Saved work net of overhead:** at most the remaining seed compute, which is under 1,200 seconds in total. An interim evaluator, plus verification of that new code, would cost more than this, and a mid-run gate breaks the frozen protocol. Under the existing protocol the admissible saving is 0.
- **Comparable measure:** none realized. MINI-011-E passed every seed, so an early-stop rule would never have fired.
- **Existing fast-fail point:** the cheap early decision already exists. The preflight refused before launch over four omitted inputs, which cost no compute.
- **Decisive failure case:** stopping after a failing seed withholds the class and diagnostics the protocol requires.

## 2. Financial research

- **Operator's action:** reject a candidate early in an offline screen.
- **Baseline:** none pinned. APP-001-C named no screen protocol, and none was identified.
- **Missing dependency:** a pinned screen whose rejection rule is a conjunction of gates, whose required output does not include later gate results, and whose per-gate compute is logged. A suspension rule would also need a contemporaneous baseline and stated costs for missed gains and false alarms; none exist.
- **Comparable measure:** compute saved per rejected candidate, provided the final screen decision is identical.
- **Decisive failure case:** the same as §1. If later gates are reported fields, an early rejection changes the required output.
- **Status:** HOLD FOR NAMED EVIDENCE — that pinned screen. It is not admissible now.

## 3. Aviation

- **Operator's action:** flag that the flight cannot depart before D.
- **Baseline:** the published estimated departure at the time.
- **Earliest admissible evidence:** a time-stamped display, judged at receipt time.
- **Missing dependency:** a no-substitute constraint that holds through D − τ_min, a hard turn floor, and archived displays. None of these is public, and acquiring them is excluded. Monthly final records cannot reconstruct what was visible at T.
- **Comparable measure:** lead time over the estimate, with zero false flags.
- **Decisive failure case:** a hidden swap; BND-003-A/004 show it is admissible.
- **Status:** STOP.

## Top candidate and verdict

Research efficiency is the only candidate with pinned artifacts. It still fails the dispatch's test: the earlier knowledge changes no permitted action and saves no admissible work.

- **Observable decision:** a seed-level conjunction failure.
- **Proof criterion:** a conjunction is monotone, so one failure fixes "target not met" across all remaining observations, mandatory controls included.
- **Saved work:** 0 under the frozen protocol; an unknown, small amount under a new one.
- **Falsifier:** any protocol that requires per-seed reporting, as MINI-011's does.

**Verdict: STOP.**

**What would change it:** a pinned future protocol that declares in advance a reduced report on early failure, with compute costs large enough to matter. That would move research efficiency to HOLD FOR NAMED EVIDENCE.
