# SL-PT-001 FIRST CONTACT: HANDOFF (SUPERSEDED)

**Superseded by `OPERATIONAL_HANDOFF.md` (OFC-011). Kept for history; read that file first.**

**Maintained by:** Claude (Primary Operational Lead). **Last update:** OFC-010, 2026-12-03 ≈01:50Z.

**Purpose.** If Claude is unavailable, Codex assumes coordination from this file (OFC-010). Keep **author verification** (Claude's own tests and tools) separate from **independent verification** (Codex). Never relabel the first as the second.

**Repository:** `skyhacker156/Sentinel_EAR`. **Folder:** `experiments/sl-pt-001/state_collector/EAR-0025/`. Claude's branch is `claude/ear-0025-bounded-closure`.

## 1. Pins

| Item | Value |
|---|---|
| Accepted implementation | `1f157ece60dc231979ee00f596b97c7dc17f2cc7`, tree `283626bfb2f04bbd3648a37afb39dcaf36adf388`. Package `harness/sl_pt_001i`. **Unchanged since EAR-0025.** |
| Adopted policy (current D2) | `e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b` (founder `cc71b5d`). Its D11 report expires **2026-12-03T04:01:31Z**. To be replaced by D2R. |
| Founder evidence branch | `founder/ear-0025-d11-evidence` @ `91d82fd45dbea3625965dbc5e1cbde5c184de342` |
| Codex branch | `codex/ear-0025-independent-closure` @ `a0cbbae20df90a16e7ff4d412052d16eb9bffe49` |
| State root (private, founder PC) | `C:\Users\gosur\sentinel_paper_3000` (account-bound, registered) |
| Binding domain (private) | `%LOCALAPPDATA%\SentinelEAR` (key, registry, receipts, lock) |

## 2. Gates

| Gate | State | Evidence |
|---|---|---|
| C0 Windows custody | PASS | Codex `0b67cfef` (FOUNDER_C0_VERIFIED.md) |
| D11 (2026-12-02T04:01:31Z) | PASS 14/14; receipt recorded | founder `79af3ba` (Tier 2 export) |
| D2 `e4f5…` | ADOPTED | founder `cc71b5d`; Codex reconstruction `e08c188` |
| D15 | **CLOSED** | founder `91d82fd`; Codex `a0cbbae`; `D15_CLOSURE_RECORD.md` |
| Step F (pre-release feasibility) | PASS 2026-12-02T04:49:18Z (founder-reported) | `D13_FOUNDER_RELEASE_RECORD.md` |
| D13 attempt 01 | **NO_ENTRY** ("BUY" typed instead of the token; gate held); verified clean 27/27 by founder-run A1 | `D13_FOUNDER_RELEASE_RECORD.md`; OFC-009; A1 return local at `C:\Users\gosur\EAR-D13A1V-41ea736b…` (to be published with DX-P) |
| D13 attempt 02 | **NO_ENTRY; STOP T3; UNRESOLVED.** 1 SEND_INTENT, outcome NOT_SENT or REJECTED (computed from the release of the reservation) | `D13_ATTEMPT02_RELEASE_RECORD.md`, `D13_ATTEMPT02_RESULT_RECORD.md`, `OFC-010_RESUMPTION.md` §1 |
| Codex D13 READY | **Never issued.** The founder released D13 explicitly without it. | release records |
| Independent post-execution reconciliation | **DEFERRED** (Codex) | — |
| D11R / D2R / D15R / attempt 03 | Not released; to be prepared and run on **2026-12-03 UTC** | OFC-010 §5 |

## 3. Authorization state now

**Nothing is authorized.**
- No order-capable command may run while attempt 02 is unresolved.
- Recovery operations need separate founder authorization.
- No subsequent entry after a completed round trip.

**Standing constraints:**
- Alpaca Paper only; BTC/USD only; long-only IOC limit orders.
- Individual token approval of the BUY and of each EXIT.
- One completed round trip.
- No automatic orders; no live money.
- No silent gate waivers.

## 4. Next immediate waypoint

1. **Founder runs Block DX** (OFC-010 §2), offline, and returns the lines.
2. **Classify the boundary** using the table fixed in OFC-010 §3:
   - NOT_SENT: operational;
   - REJECTED 422: correction;
   - anything else: HOLD.
3. **Founder publishes the returns** (DX-P). **Codex** independently verifies the diagnosis (OFC-010 Codex role).
4. **Renewal on 2026-12-03 UTC** (OFC-010 §5): D11R → D2R export → D2R sign → D15R. All of it, and the attempt 03 start, must happen **before 2026-12-03T23:00Z**.
5. **Attempt 03 handoff and new written release**, including the OFC10-F1 recovery-clause decision (§4 of OFC-010).

## 5. Founder-executable commands (where each one is)

| Step | Location | Network |
|---|---|---|
| DX diagnostic / DX-P publish | `OFC-010_RESUMPTION.md` §2 | offline / GitHub |
| D11R | `OFC-003_D11_FOUNDER_COMMANDS.md` §4 (unchanged) | Alpaca GET-only |
| D2R export | `OFC-004_STAGE_D_AND_D2.md` D-0 to D-3, with `$Ev = …\founder_evidence_20261203` and branch `founder/ear-0025-renewal-20261203` | offline / GitHub |
| D2R sign, D15R, attempt 03 | to be published by Claude (or by Codex on succession) once the new digest is on GitHub. Patterns: `OFC-005_D2_ADOPTION_AND_D15.md` §3 and §5; `OFC-009_D13_ATTEMPT_02.md` §6 | — |
| Stage H export | `OFC-006_D13_PREPARATION.md` §9 (H-1/H-2), with the H-2 staging count adjusted | offline / GitHub |

## 6. Founder tooling (state collector; not part of the pinned harness)

| Tool | sha256 | Role |
|---|---|---|
| `ofc004_stage_d_export.py` | `71d33833…1776` | D11 Tier 2 export and unsigned D2 |
| `ofc005_venue_minimum_probe.py` | `f49c42bd…ab12` | **Retired after 2026-12-02** (day hard-coded) |
| `ofc010_venue_probe.py` | `52aacf8c85a9e02c1c5cd5775b6814369781f3edac15e1ad5eec4101d89c3992` | Feasibility probe v2 (`--utc-day-end` required) |
| `ofc006b_d15_verify.py` | `c8ed6949…4138` | D15 offline verifier (used) |
| `ofc009_attempt1_verify.py` | `7d517404…4315` | Attempt 01 offline verifier (used) |
| `ofc010_attempt02_diagnose.py` | `7a8d23e62a67cd3e0331ffc266ac2405641d6c3a5b382aca77da1c9bbebefa58` | Attempt 02 offline diagnostic |
| `export_round_trip_evidence.py` | `bb36ecb6…ec66` | Stage H export |
| `ofc006_export_sanitize_check.py` | `5903dbad…bd98` | Stage H id scrub |

**Verification status.** Every tool has author tests only (offline simulations on the pinned engine with a fake venue). Codex has independently reviewed `ofc006b` (`a0cbbae`); none of the others.

## 7. Unresolved findings

| Id | Severity | Status |
|---|---|---|
| Attempt 02 SEND_INTENT outcome | **Blocking** | Awaiting DX |
| OFC10-F1 OPEN-after-ack never re-read in-run | P1 latent; simulated | Founder decision (a) recovery clause / (b) CX-09; Codex to assess |
| Dynamic venue minimum, zero exit headroom | P1, disclosed | Bounded by same-UTC-day and the probe |
| CX-08 entry sizing from the live price | P1 proposal | Not implemented |
| OFC6-F4 intraday BTC fee → exit kill loop | P1, UNVERIFIED | Recovery by re-run (needs authorization) |
| OFC6-F5 engine permits entry after completion | P1 | Procedural bar (no re-run) |
| Paper fee posting / accounting final | open | End-of-day L-2 check, later gate |
| Approval-timing usability (R21 window = rest of the minute) | P2 | Operational rule (OFC-010 §5) |

## 8. Evidence index (this folder)

| Topic | Files |
|---|---|
| D11 → D15 | `OFC-003…`, `OFC-004…`, `OFC-005…`, `OFC-006…`, `OFC-006B…`, `D2_FOUNDER_DECISION_POPULATED_UNSIGNED.md`, `D15_CLOSURE_RECORD.md` |
| D13 | `OFC-008_D13_HANDOFF.md`, `D13_FOUNDER_RELEASE_RECORD.md`, `OFC-009_D13_ATTEMPT_02.md`, `D13_ATTEMPT02_RELEASE_RECORD.md`, `D13_ATTEMPT02_RESULT_RECORD.md` |
| Resumption | `OFC-010_RESUMPTION.md` |

`CLAUDE_STATE.json` holds the machine-readable state, and `SHA256SUMS.txt` the file hashes.
