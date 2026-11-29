# SL-PT-001 EAR-0014 Return: I-7 Adversarial Closure

**From:** Claude  **To:** Founder  **CC:** GPT
**Baseline:** EAR-0013 (tree `f2491a60`)  **Patch:** EAR-0014
**Network, credentials, orders, push and expenditure:** none. Built and tested offline.

## 1. Disposition of GPT's findings

| ID | Finding | Change | Falsifiers |
|---|---|---|---|
| **I7-G01** | Boundary normalisation | Only the bar stamped **exactly** at `end` is set aside. A bar after `end`, off-grid or duplicated still marks the symbol INVALID. The check-mode BTC fetch shares the same path. | A bar after `end` still makes the symbol INVALID while the rest are COMPLETE. With an inclusive end, the check-mode BTC check passes and reports COMPLETE. |
| **I7-G02** | Rate-limit continuity | Every required wait becomes a **cooldown kept on the transport**, which carries across calls and slots. It is kept even when the call gives up, and no request is sent while it is active. The wait is honoured in full if it fits; otherwise the request is held as `NOT_SENT_REQUIRED_WAIT_EXCEEDS_ALLOWANCE`. | **Transport level:** after a 120 s Retry-After, a later call is held and the next request comes at least 120 s after the first. **Grid level:** a 429 with a 120 s Retry-After in slot 2 means no request in the next 120 s, slot 3 is held, and slot 4 resumes and is rankable. |
| **I7-G03** | Three deadlines | 1. **Request-start:** no request starts with less than 1 s before slot + 45 s. 2. **Admissible cutoff:** at the same instant; a snapshot whose cutoff is later is **REJECTED_OVERDUE**, kept as evidence and never used. 3. **Absolute limit:** on monotonic time, no slot starts after duration + allowance + interval. The docstrings now say the socket timeout bounds **each operation**, not a whole request. | If every request takes 20 s, whatever the timeout, both slots are REJECTED_OVERDUE, none are valid and there are no persistence runs. A held request is recorded, and that snapshot is not rankable. |
| **I7-G04** | Scheduling | The deadline is anchored to the **scheduled** slot, not to a late start. Wall time sets the schedule and the cutoffs. Monotonic time detects a sleep or clock adjustment of more than 2 s, which is recorded on the slot, and enforces the absolute limit. Idle waits are at most one interval long and re-checked against both clocks. | **Laptop sleep** (wall +200 s, monotonic unchanged): slots MISSED, a discontinuity recorded, no catch-up burst, one bar window per completed slot. **Clock set back an hour:** the session stops with ABSOLUTE_LIMIT_REACHED within the bound. **Late start (+10 s):** the deadline stays at the scheduled time + 45 s. |
| **I7-G05** | Persistence semantics | Duration claims are removed. A run now reports `consecutive_qualifying_observations`, first and last slot, first and last cutoff, `cutoff_span_s` (measured), censoring flags, and `continuous_persistence: UNVERIFIED`. | The run shows 11 observations, the actual cutoff span and UNVERIFIED, and the old duration fields are gone. |
| **I7-G06** | Attribution | Each slot has one `termination_reason` (OVERDUE_REJECTED overrides). Separately, it has `contributing_failures`: non-OK responses, held requests, incomplete pagination, and future, stale and missing quotes. It also gets the BTC refresh class and that slot's transport events. The session summary lists both for every slot. | The termination is FEED_LIMITATION and the contributing failures show 8 quotes over the age limit. |
| **I7-G07** | Precision | The radar records the unrounded close as `reference_close`, and the population record uses only that, tagged `reference_source: RAW_CLOSE`. Display-rounded metrics are never used. **Historical records** (without the tag) are left unchanged. When their 6-decimal rounding could exceed 1 bp of error, outcomes are marked `REFERENCE_PRECISION_INSUFFICIENT` instead of a number. | Prices around 3.2e-6 and 2e-8 come through exactly. The reference differs from the display value. In a historical record, PEPE (3e-6) is withheld, BTC is observed, and the input is not modified. |
| **I7-G08** | Interrupted evidence | Every file and the SHA256SUMS manifest are written to a temporary file, synced to disk, then swapped into place, so no partial file is ever visible. Ctrl+C keeps every completed slot, and the session report records the interruption. **Remaining limit:** a hard kill between a file's swap and the manifest's swap leaves that one file present but not yet listed. The manifest always describes complete files. | Interrupted at slot 2: slot 1 is kept, no partial files remain, the summary is marked interrupted, and every manifest line verifies. |

Also fixed: when the asset listing failed, the scan report had no `response_classes`, which hid a held request from attribution. Both are now recorded.

## 2. Unchanged

Thresholds are unchanged: spread 50 bp, liquidity $2,000, cost burden 1, setup required, quote age 15 s, coverage 50%. Weights, setups, indicators and execution safeguards are untouched, and there was no scanner redesign. The historical scan and outcome artifacts were not modified.

## 3. Ripeness

Recorded separately as `SL-PT-001_Research_Hypothesis_Ripeness_2026-11-29.txt`. It is a hypothesis only, with limits stated in advance and no implementation.

## 4. Standing

| | |
|---|---|
| New suite | **243/243** on Python 3.12.3 and 3.13.18 (`test_i7_observation.py`: 36 tests) |
| Frozen suite | **214/214**; frozen listing verifies; frozen paths untouched |
| Mutations | **87/87 detected on both Pythons** (13 new for EAR-0014; 5 re-targeted to moved code) |

## 5. Remaining limitations

- **Blocked requests:** a socket blocked inside one operation is bounded by its timeout of at most 15 s, not by the slot. Any snapshot that overruns is rejected, not used.
- **Monotonic clock on Windows:** whether Python's monotonic clock advances during system sleep depends on the platform. Either way, wall time detects the missed slots, and the absolute limit uses monotonic time.
- **Manifest gap:** described in I7-G08.
- **Historical outcome records:** the `outcome_record` entries for PEPE, SHIB and BONK in the four existing follow-ups stay as recorded and are superseded by this note. Re-running outcomes on those scans under EAR-0014 marks them REFERENCE_PRECISION_INSUFFICIENT.
