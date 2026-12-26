# MARKET-COUNTERPOSITION-001-D-I1 | Implementation change ledger

Claude, 25 December 2026. Synthetic data only. No key, market request, historical price or holdout access. **Activation NONE.**

| Basis | Commit |
|---|---|
| Design, D-C1 | `ca34294b8a78034ee31cbfafb89c95287995c785` |
| Its independent PASS | `f01ecfe0767fe67e347d45ae6deff251ac7d5aaa` |
| Code started from, Version C | `682bc4b17c46a7968530b82c29240b43174fe6ba`, folder `counterposition-001-e1-c2/`, untouched |
| That code's PASS | `7a19b3ff6b608603c3618420252ceb88d7bf7935` |

Full difference: `diff -r counterposition-001-e1-c2 counterposition-001-d-i1`

## Production changes

| # | File | Change | Why |
|---|---|---|---|
| 1 | `src/cp_const.py` | `LAST_DATE` 2026-11-30 to **2024-12-31**; `SESSIONS_COUNT` 2,721 to **2,246**; `MAX_REQUESTS` 393 to **324** | D-C1 |
| 2 | `src/cp_const.py` | Version string; commit and hash pins for protocol, stopping rules, data requirements and design PASS; PASS date 2026-12-25 | Identity |
| 3 | `src/cp_const.py`, `src/cp_acquire.py` | **New refusal.** `WINDOW` is written out as 2016-01-04T05:00Z to 2025-01-01T04:59Z. `Guard` refuses any request outside it before it is counted, logged or sent | Dispatch items 7 and 8 |
| 4 | `src/cp_acquire.py` | One comment: "request 394" to "request 325" | Accuracy |
| 5 | `data/SESSIONS.txt` | First 2,246 lines of C's list. SHA-256 `7b3b18a8ecf99a522de94d637d62c58f29361541dcbb53d49f4e3a03c2702c76`, as the protocol states | D-C1 |
| 6 | `data/CALENDAR.json` | Entries and sources after 2024 removed | D-C1 |
| 7 | `data/OUTPUT_SCHEMA.json` | Version and pins only | Identity |
| 8 | `run_counterposition.ps1` | First-line label and manifest hash only | Identity |

**Change 3 departs from the design ledger,** which expected `cp_acquire.py` to stay byte-identical. Without it, one constant is all that keeps requests
out of the sealed period. The added check does not use that constant, so one wrong date cannot open the seal. It can only refuse, never allow more.
A refusal ends as A3, like the guard's other shape checks.

## Byte-identical to verified Version C

`cp_calendar.py`, `cp_core.py`, `cp_stats.py`, `cp_decide.py`, `cp_integrity.py`, `cp_report.py`, `cp_main.py`, `vendor/`, `data/requirements.txt`,
`tests/oracle.py`, `tests/synth.py`, `tests/launcher_check.sh`.

So the scan, returns, statistics, thresholds, costs, benchmark, decision order, A3 and A4 handling, custody and locks are the same bytes. Two texts in
`cp_decide.py` still say "Version C". They are a comment-level docstring and an internal error message that no output shows. I left them, to keep the
file identical. `cp_main.py` checks its time-zone data using a November 2026 date. That is clock arithmetic and requests nothing.

## Test changes

- **Numbers that follow from the design:** counts, dates, halves and request totals in `test_quick`, `test_c1`, `test_c2`, `test_full`.
- **New in `test_quick`:** the session list's hash and split; the window against the derived intervals; refusal of holdout, pilot, reversed and missing
  dates; a wrong `LAST_DATE` stopped at the seal; partly filled pages exhausting 324 and ending at A3; a sealed bar inside a response ending at A3.
- **Report digest:** new, because the version changed. The same test puts C's version and pins back and still gets the original E1 digest.
- **`differential.py`** compares C with D. **`mutation.py`** gains six faults for the new constants and refusal.
- **Not carried over:** `records/defects.py` and `records/substitution.py`. Their cases are in `test_c1` and `test_c2`.

## Dispatch requirements

| # | Requirement | Evidence |
|---|---|---|
| 1 | Sample ends 2024-12-31 | Changes 1, 5, 6; `test_universe`, `test_intervals` |
| 2 | 2,246 sessions; first half ends 2020-07-01 | List hash and split tests |
| 3 | 324 hard ceiling, completeness not promised | `test_request_325_is_never_sent`, `test_partly_filled_pages_end_at_a3` |
| 4 | Pagination, integrity, time and single-use controls | Identical modules; all C1 and C2 regression tests |
| 5 | A3 and A4 precedence | `cp_decide.py` and `cp_main.py` identical; existing tests |
| 6 | Statistics, thresholds, costs, benchmark | Identical modules; `records/differential.txt` |
| 7 | Holdout sealed | Change 3 and its tests |
| 8 | No accidental Version C run | `records/cross_version.txt` |
| 9 | Pilot isolation | No code names or reads the pilot folder. Pilot dates are refused. The run folder is separate |
| 10 | Reproducible evidence | `FROZEN_CODE.sha256`, `SHA256SUMS`, `records/` |

## Version C and Version D together

They share one run folder and one set of locks. The real code of each was tested against the other: neither accepts the other's authorization record, and
neither can start a stage the other has started.

**Known limit.** Version C's code would still accept a record deliberately written with C's own code hash, in a clean folder. Nobody should write
one. The Windows rehearsal's last block deletes that code.

## Other limits

- I wrote the code and its tests. Independent verification is still needed.
- **Windows PowerShell 5.1 is untested.** The launcher was tested in PowerShell 7 on Linux with a stand-in for the live step.
- **Deliberate faults:** 147 of 147 were caught (`records/mutation.txt`). That tests the tests. It does not prove the code correct.
- Live use needs a founder-local run. Nothing here shows that Alpaca will return complete pages.
