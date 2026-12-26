# MARKET-COUNTERPOSITION-001 | C-to-D change ledger, corrected candidate D-C1

C: `ed4205912b1648d210592dfec0148f30b6018beb`, folder `g2-selection-001-c/`, untouched. The exact text change is `C_TO_D.diff`.
Nothing outside that diff differs in files 2 to 5. The step from the first D candidate to D-C1 is listed at the end.

## Changes that alter a rule

| # | File | C | D | Why |
|---|---|---|---|---|
| 1 | 2, population; 3 §1 | Sample ends 2026-11-30 | Ends 2024-12-31 | Founder ruling |
| 2 | 4, span; I1 | Intervals cover to 2026-11-30 | Cover to 2024-12-31 | Follows from 1 |
| 3 | 4, ceiling; I3; 5 A3 | 393 requests | 324 requests | Follows from 1: an allowance of three a month on average over 108 months. A hard total, not a guarantee of completeness |

## Statements added or refreshed. No rule changes

| # | File | Edit |
|---|---|---|
| 4 | 3 §1 | States \|𝒮\| = 2,246, the list's SHA-256 and the split date. All follow from the frozen definitions |
| 5 | 3 §6 | Quotes the ENG-001-A ruling |
| 6 | 4, constraint 7 | States the sealed period. A request past it is already a changed parameter under A4 |
| 7 | 3 §6 | Planning SE shown for both versions |
| 8 | 4 | Expected size, 290 MB to 240 MB |
| 9 | 2 to 5 | Version labels, and pointers to C's files and this ledger |
| 10 | 4, ceiling row and new section | States that the ceiling is a planning allowance and that exhausting it leads to A3. **Added in D-C1** |

## Values that move without any text change

| Value | C | D |
|---|---|---|
| Split between halves | after 2021-06-15 | after 2020-07-01 |
| Usable sessions needed at 98% | 2,667 | 2,202 |
| Random draws | 10,000 by C's failure count | 10,000 by D's failure count. Same seed and rule |

**One effect worth noticing:** the first half now runs from 2016 to mid-2020 and the second from mid-2020 to 2024. P4 needs a positive
mean in each. The split is mechanical and was not chosen.

## Unchanged, byte for byte

Protocol §2 (event scan), §3 (returns), §4 (statistics) and §5 (report). Proposition P and Q, their meanings and the prior. Stopping
rules B and C, and Permanence. Rows A1, A2, A4 and A5. So the costs (0.6, 1.0, 2.0 bp), t ≥ 2.24, the 3,000-failure floor, the 0.5 bp SE
limit, the 98% test, the 1% trim, the seed and all deadlines stand.

## Code changes this will need. None is made

Against `682bc4b17c46a7968530b82c29240b43174fe6ba`, only after a design PASS and a founder dispatch:

| Where | Change |
|---|---|
| `src/cp_const.py` | `LAST_DATE`, `MAX_REQUESTS` 324, `SESSIONS_COUNT` 2246, version, protocol and design-PASS pins and date |
| `data/SESSIONS.txt`, `data/CALENDAR.json` | Cut at 31 December 2024 |
| `data/OUTPUT_SCHEMA.json` | Version and pin constants |
| `run_counterposition.ps1`, `FROZEN_CODE.sha256` | Labels and new hashes |
| `tests/` | Expected counts, dates and digests in `test_quick`, `test_c1`, `test_c2`, `test_full` and `differential` |

`cp_calendar.py`, `cp_core.py`, `cp_stats.py`, `cp_decide.py`, `cp_integrity.py`, `cp_acquire.py`, `cp_report.py` and `vendor/` should stay
byte-identical. `cp_main.py` should too: its time-zone self-check names a November 2026 date but requests nothing.

## First D candidate to D-C1

From `3569e1b6de5f3bb1eae7e241601a303238513ea1`, folder `counterposition-001-d/`, untouched. The exact text change is `D_TO_D_C1.diff`.

| # | Type | File | Edit |
|---|---|---|---|
| F1 | **Finding 1** | 1, sample adequacy | "A quarter of plan" becomes about 25.64% (3,000 ÷ 11,700). The 3,000 floor is unchanged |
| F2 | **Finding 2** | 4, ceiling row and new section; 1, calendar table and note; this ledger, rows 3 and 10 | Planning allowance separated from guaranteed completeness. 324, A3, A4 and NO CONCLUSION are unchanged |
| R1 | Requested date fix | 1, sequence; 6, header | 26 December plan reconciled with the accelerated 25 December review |
| I1 | Incidental | 1, status | "No data has been requested or seen" was out of date after PILOT-001-B. Now limited to the sample and the holdout |
| I2 | Incidental | 1, 6 and this ledger | Candidate labels, folder paths, pins and pointers to the new files |
| I3 | Incidental | 6, questions 4 and 5 | Reworded to ask about the corrected statements |
| I4 | Incidental | `C_TO_D.diff` | Regenerated, because file 4 changed |
| I5 | Incidental | 4, ceiling row | "Monthly chunks of up to 10,000 rows" was loose: 10,000 is the page limit, not the month's |

**Byte-identical to the first candidate:** `2_PROPOSITION.md`, `3_PROTOCOL.md`, `5_STOPPING_CRITERIA.md` and `WINDOWS_PROCEDURE.md`. So the
proposition, statistics, thresholds, session universe, holdout boundary and every stopping rule are the same bytes.
