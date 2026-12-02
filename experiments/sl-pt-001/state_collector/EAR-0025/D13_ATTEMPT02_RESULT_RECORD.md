# SL-PT-001 · D13 attempt 02: result record (founder console; recorded by Claude)

**Outcome: NO_ENTRY. Mandatory STOP (T3).** Exposure FLAT, reconciliation failures 0, AMBIGUOUS 0, LEDGER_HALT 0. Authority lock released. Journal verified.

| | |
|---|---|
| Run folder | `mode_a_run_2026-12-02T045837Z_bae419` |
| `run_result.json` | `366b4587f398a16e3b49b8c0ab3c7ef0bdc36fae610decd78d79c26d48cc171e` |
| `run_terminal.txt` | `7fb9073d9fb67eadb1262184ba4ff8ef98472dd632db975857393d79e62105a0` |
| `journal_snapshot.jsonl` | `bb138d64cf57a255d13c3586d04e7e5670bca74dab53ffc5b3f58a95345c9b62` |
| Attempt 01 pre-check | 27/27 PASS, `ATTEMPT 01 VERIFIED CLEAN (NO_ENTRY)`; return sha256 `bfc7e43b…a8a1` (local, unpublished) |
| Pre-START probe | PASS: minimum 0.00001676 unchanged; q × L $1.010178; 04:58:23Z |
| Whole-journal counts | SEND_INTENT **1**, TERMINAL 0, AUTHORIZATION_KILLED 1, AMBIGUOUS 0, LEDGER_HALT 0 |

## BUY proposals (founder console)

| # | Created (UTC) | Decision bar | Limit | Typed | Inferred result (counts + timing; **UNVERIFIED** until the journal is read) |
|---|---|---|---|---|---|
| 1 | 04:58:38 | 04:57 | 60118.31 | its own token, before 04:58:56 | Passed the gates → **SEND_INTENT**. No TERMINAL and no AMBIGUOUS, so the outcome is NOT_SENT or REJECTED. Not yet determined. |
| 2 | 04:58:56 | 04:57 | 60120.773 | its own token, after 04:59:00 | Bar superseded → AUTHORIZATION_KILLED (R21) |
| 3 | 04:59:21 | 04:58 | 60092.52 | **proposal 2's token** | Token mismatch → DECLINED → entry phase ended |

## Open question (blocks any further attempt)

What happened to the one SEND_INTENT: NOT_SENT (refused locally before the first byte) or REJECTED (refused by the venue)?

To be read from the journal, offline. Whether a defect exists depends on the answer.
