# OFC-199 — FD-AUTH-1 single-START offline successor (Claude; **author results only**)

Activation NONE. No credentials, broker I/O, usable release, execution or orders. Founder PowerShell NONE. This is not acceptance.

## Successor candidate

| | |
| --- | --- |
| Branch | `claude/ofc-199-single-start` |
| Commit | **`8b577a331d9fcf1074227e460904a20d8594864d`** |
| Tree | **`f7a0e1c5b635774cf422c03f5a8becb050b61cdd`** |
| Parent | accepted `b4a9233` (historical; its consumed releases stay consumed) |

**Delta: 3 files, +307 / −29.**
- `harness/sl_pt_001i/p21_paper.py` (+175 / −29).
- New `ofc199/test_single_start.py`.
- One disclosed expectation change in the accepted `ofc164/test_p21_paper.py` B2: the order-capable branch line is now `if args.command in ORDER_COMMANDS:`, and B2 asserts `ORDER_COMMANDS == ("run", "start")`. `paper_broker(` still appears once, in that branch only.
- No other module changed: lifecycle, transports, binding, Mode A, `f3_operational` and `d11r_f3` are untouched. Strategy and order parameters are unchanged.

## What changed

**1. New command `start`, released by FD-D13S** (scope `D13S_SINGLE_START_ROUND_TRIP`). It is the **same D13 round trip**, with the same order:
- release gate, then credentials;
- binding to the renewal receipt, registered root and account;
- admission: 300 s handoff, journal and provenance linkage, no superseding record;
- PRE_START raw eligibility and X2;
- entry and exit deadlines at the final send boundary;
- one entry attempt, then an exit on venue-reconciled inventory;
- order resolution before any further risk-reducing exit;
- no top-up, retry, second entry, recovery or continuous execution;
- closure with a terminal anchor.

**2. Release record.** The keys are the D13 set plus `predecessor_closure_sha256` (hex64) and `max_buy_reservation_usd` (`d.dd`, > 0). The FD-C-4 deadlines are identical. A START record cannot release `run`, and vice versa.

**3. No per-order prompt.** After the one released START, proposals are approved programmatically: `AUTO <side> <id12> … (single START)`.
- Each `AUTHORIZATION` record carries `approver = "SINGLE_START:<release sha256>"`. A human per-order approval is **never** claimed.
- A `P21_START_AUTHORITY` record stores the release, the START time, `human_order_prompts: 0` and the cap.
- The approval itself still passes the unchanged engine checks: the token and the 90 s window.

**4. The cap never widens.** A BUY whose reservation R exceeds `max_buy_reservation_usd` is refused (`P21_PROPOSAL_REFUSED`). All policy limits (R7/R8/R12, and R20 via the policy) still apply unchanged.

**5. Continuity without reset.** Before its marker, `start` requires `--predecessor-closure`. The named closure file must:
- have the SHA-256 the record names;
- re-verify against the **same local journal**;
- be the **latest** D13 attempt;
- carry a different release;
- show the outcome **NO_ENTRY**, with nothing bought, sold or unresolved;
- have no trading record after its terminal anchor.

History is read, never changed; a test confirms the journal bytes up to the successor are unchanged. The successor uses its **own experiment id** (e.g. `SLPT001-P21-RT02`), and therefore its own Step F renewal under that id.

Single entry is mission-wide: an entry filled under any D13 attempt blocks any further entry.

**6. Latency instrumentation.** `P21_LATENCY.json` is exported with the START closure and re-derived by `verify_latency` from the attempt records. No new clock reads are made. For each order it records:

| Field | Clock |
| --- | --- |
| quote → proposal | cross-clock |
| proposal → authorization | human on the manual path, machine under START |
| authorization → intent | host |
| intent → send boundary | host (`METADATA_TRANSPORT_GATE gate_utc_ns`, after connect and before any request byte) |
| quote → send boundary | cross-clock |
| START → send boundary | host |

The clock basis is stated in the file: host times come from the engine UTC clock, and the quote time is the venue timestamp. The closure projection is unchanged, so the OFC-197 predecessor closure still verifies.

## Targeted author evidence (Linux, CPython 3.12.3; FakeAlpaca and synthetic sealed asset; sockets refused)

**Single-start suite: 7/7.**

| Test | Checks |
| --- | --- |
| A1 | START gate: valid record; malformed cap / zero cap / malformed predecessor / entry + 301 s refused; missing key refused; START record refused for `run` |
| B1 | A real manual NO_ENTRY predecessor, then START. Buy and sell POSTs **with zero human prompts** (any prompt raises). Approver is always `SINGLE_START:<sha>`, never "founder". One `P21_START_AUTHORITY` with `human_order_prompts=0`. Journal history byte-prefix preserved. Closure FLAT `certified=no`. Latency verifies with all six fields. The predecessor still verifies afterwards. A further START is refused with no extra POST. |
| C1 | Wrong predecessor digest refused; a re-manifested tampered predecessor refused (outcome does not re-derive); 0 POSTs |
| C2 | A filled predecessor is not a NO_ENTRY and is refused. Step F would also refuse it through X2. |
| D1 | Cap 10.00 below R ≈ 10.21: BUY refused, NO_ENTRY, 0 POSTs |
| D2 | Entry deadline already passed: 0 POSTs, NO_ENTRY |
| D3 | Manual `run` path unchanged: two typed prompts, approver "founder", no latency file |

**Affected suites (author):** C 31/31 and intraday 415 OK. A, B and the other stages were not rerun because their modules are unchanged.

**Mutations.** Each was detected and restored byte-identical:

| Mutation | Detected by |
| --- | --- |
| M1: approver override removed | B1 |
| M2: cap check removed | D1 |
| M3: predecessor verification removed | C1 |
| M4: START prompts a human | B1 |
| M6: NO_ENTRY requirement removed | C2 |

## Material ambiguities for founder or GPT (not silently resolved)

1. **FD-C-7 P-A** was adopted for the *first* trade only. Using the single venue-reported inventory basis for this successor needs **explicit renewed adoption**. The code cannot enforce that, and I did not assume it.
2. **The reservation cap value** is the founder's choice. All three live observations showed R = 10.21; a cap below R refuses entry. The cap only narrows: the R20 daily stop (min of $15 and 3 % of equity) remains the policy limit.
3. **The successor experiment id and its fresh Step F** (FD-STEP-F under the new id) are separate founder releases. FD-D13S is one more.
4. **Acceptance basis for this candidate:** FD-V-2, or a targeted Codex check of this delta.
5. **New runbooks and checkers are needed after acceptance.** The OFC-189 and OFC-190 checkers pin `b4a9233` and require "no D13 attempt yet".
6. **The approval window remains 90 s** (R13). Under START the machine approves within milliseconds, so it is not binding.

Nothing here claims a fill or a cause for the OFC-197 non-fill. The measured human approval time there was 14.87 s, out of 16.87 s from quote to intent.

## Unchanged

FD-C-3 full certification is still unattainable without positive attributable fee evidence, so filled closures stay `certified=no`. The fee-evidence limits, FD-V-2, the D2R digest, the X2 requirement and the registered root and binding are all unchanged.
