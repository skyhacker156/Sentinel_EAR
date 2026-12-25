# MARKET-COUNTERPOSITION-001 | E1-to-C1 change ledger

E1 `02ae6e1b63be9e77c0a5afcc423c5fbbc8b57a4b` · HOLD `31c41e2175c55453596e26f5930b70ccdd1d78e0` · Version C
`ed4205912b1648d210592dfec0148f30b6018beb`, unchanged. The E1 folder is untouched. Full diff:
`git diff --no-index counterposition-001-e1 counterposition-001-e1-c1`.

## Corrections

| # | Defect or safeguard | E1 | C1 | Code |
|---|---|---|---|---|
| 1 | Repeated page token | Sent, then failed I3 | Refused before sending; ends as `DUPLICATE_REQUEST`, A3. The key is the interval's start and end plus the token, so reuse in another month is fine | `cp_acquire.Guard` |
| 2 | NaN and infinities in JSON | Accepted | Rejected at decoding anywhere in the response. The first such page ends the acquisition; I2 fails, A3 | `cp_integrity.strict_json`, used by `Guard` and `read_page` |
| 3a | One contributing session | Rounding residue could pass as an SE | Undefined, `SINGLE_CLUSTER`, for means and contrasts | `cp_stats.clustered_se`, `contrast_test` |
| 3b | Nonfinite values | Share above zero reported as 1.0 | Share, mean win and mean loss are undefined if any input is nonfinite. Every reported number and every decision input is screened | `cp_stats.arm`, `finite`; `cp_report.finite_only`; `cp_decide.decide` |
| 4 | Code identity at E3 | Checked before only | Checked again just before the lock and after the run. A change gives A4 VOID, exit 11, over PASS or A3. Acquisition failure stays A3, exit 10. E4 refuses either | `cp_main.run_acquire`, `preflight` |
| 5 | Request-log custody | Summary pinned, log not | The summary records the log's SHA-256 and record count; the log holds every page's digest. E4 checks it at the gate and again on the bytes it reads | `cp_integrity.log_custody`, `read_log`; `cp_main` |

## Consequential edits

| Edit | Reason |
|---|---|
| Version string; `custody` field; `DUPLICATE_REQUEST` and `CUSTODY_BROKEN` in the schema | Needed by 1, 4 and 5 |
| Launcher runs `test_c1.py` as well, with a new manifest hash | New regression suite |
| Baseline tests: identity passed to `run_acquire`; single-session SE examples given a second session; NaN and infinity price cases moved to `test_c1.py`; new golden digest | Behaviour changed on purpose. The old golden digest is still checked, with the new field and version string removed |
| Fake identity in tests | `run_acquire` now verifies code itself |

## Unchanged

Calendar, session list, clock, intervals, event scan, returns, formulas, draws, seed, percentile, halves, trims, thresholds,
costs, precedence, request ceiling, 403 rule, vendored probe and package pins. `cp_core.py`, `cp_calendar.py`, `SESSIONS.txt`,
`CALENDAR.json`, `requirements.txt` and `vendor/` are byte-identical to E1. In `cp_const.py` only the version string differs.
