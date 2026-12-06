# OFC-203 — Single-START scope closure (Claude; **author results only**)

Activation NONE. No credentials, broker I/O, usable releases or orders. Founder PowerShell NONE. No self-acceptance.

## Corrected successor

| | |
| --- | --- |
| Branch | `claude/ofc-199-single-start` |
| Commit | **`4e8a2d6d153d5aa8b44cdede4b50d090f7c18d94`** |
| Tree | **`952f263230a0c371da48d43e837220a121f06323`** |
| Parent | `8b577a3` |

**Delta: 2 files, +101 / −21.** `harness/sl_pt_001i/p21_paper.py` (+28 / −5) and `ofc199/test_single_start.py`. Nothing else changed.

## Corrections (exactly the two findings)

**1. The predecessor is bound to the exact OFC-197 attempt.**
- New constants: `AUTHORIZED_PREDECESSOR_CLOSURE = 962e94dc…8734` and `AUTHORIZED_PREDECESSOR_RELEASE = 3332fc3d…a5d`.
- At the **gate**, before any credential is read, a START record naming any other predecessor is refused.
- In `verify_predecessor`, before the START marker and before any send, all of these must hold:
  - the closure digest equals the authorized one;
  - the anchor scope is the **manual** `D13_ONE_ROUND_TRIP`, with the authorized release;
  - the existing re-verification against the local journal, latest-attempt, NO_ENTRY and no-later-trading checks pass.

**2. No chaining and no id reuse.**
- START is refused if **any** `D13S_SINGLE_START_ROUND_TRIP` experiment exists in the journal. This holds even after a ZERO START with a fresh digest and a fresh renewal.
- Switching to the manual path does not help: a manual D13 after a START cannot become a predecessor, because it is not the authorized closure.
- The successor `experiment_id` must differ from every prior D13 or START experiment, including the predecessor's.

## Targeted author evidence (synthetic FakeAlpaca; sockets refused)

**Single-start suite: 11/11.** The 7 tests from before were adapted: the predecessor is now the historical shape, so POST counts are counted after its single canceled BUY. Four tests are new.

| Test | Result |
| --- | --- |
| **E1** positive control | Historical shape: the manual BUY is **approved** and the IOC is **canceled with zero fill**, giving NO_ENTRY. START then proceeds: a buy and a sell. |
| **E2** | Successor reusing the predecessor's experiment id is refused; only the predecessor's canceled BUY was POSTed. |
| **E3** | After a ZERO START, a new START naming the START closure is refused (not authorized). Re-using the original predecessor is refused (not latest / START exists). A gate record naming the START closure is refused. No extra POST. |
| **E4** | ZERO START, then a manual D13 NO_ENTRY, then a START naming the manual closure: refused (not authorized). |
| A1 (extended) | A malformed or unauthorized predecessor digest is refused at the gate. |

**Affected suites:** C 31/31 and intraday OK.

**Mutations** (restored byte-identical afterwards):

| Mutation | Detected by |
| --- | --- |
| Ma: experiment-id check removed | E2 |
| Mb: all three predecessor identity checks removed | E3, E4 |
| Mc: gate predecessor check removed | A1, E3 |
| Md: only the closure-digest constant check removed | **Not detected** |

Md survives because the overlapping scope and release check, and the gate, still refuse. It is a redundant layer, disclosed.

## Operational package re-pinned

- **Checker:** `ofc200/succ_check.py` is re-pinned to `4e8a2d6` / `952f2632`, and calls `verify_predecessor` with the successor experiment id.
  - Package commit **`1d89b3a00ed62253653f2ca95ace3a8ee0e92955`**.
  - Checker SHA-256 **`4306735aa3b63934f83d5a23960ee493fcb88c6c1ffc512785a5a4ce8455bd18`**.
  - It was re-validated against the corrected candidate with identical results: pre 21, stepf-post 24, admit 24, post 28 PASS, and every negative FAIL.
- **FD-D13S template:** re-pinned to the corrected candidate (SHA-256 `5c656db8c0140c930c2a22801a12420033b4dad95a1e9040009aad957a16188b`). It still refuses by construction (verified).
- **Runbook:** `OFC200_CLAUDE_SUCCESSOR_RUNBOOKS.md` has been updated in place (pins, package commit, checker hash, and a re-pin note).
  - The experiment stays **`SLPT001-P21-RT02`**, distinct from the predecessor's `SLPT001-P21-RT01`.
  - The record still names `962e94dc…`, with the $15 ceiling per FD-C-7R.

Everything else is unchanged: FD-C-7R, FD-AUTH-1, the deadlines, the cap, latency, the manual path, the prior journal bytes and full certification. Next: Codex targeted closure of the two defects at `4e8a2d6`.
