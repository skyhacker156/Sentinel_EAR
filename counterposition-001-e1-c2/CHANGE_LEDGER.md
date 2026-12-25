# MARKET-COUNTERPOSITION-001 | C1-to-C2 change ledger

C1 `c95e3eaa99462e516a76718ffe9d50456f94002f` · HOLD `bbd48f9096c79ac042e86c8b963f5bad3897425c` · Version C
`ed4205912b1648d210592dfec0148f30b6018beb`, unchanged. The E1 and C1 folders are untouched. Full diff:
`git diff --no-index counterposition-001-e1-c1 counterposition-001-e1-c2`.

## The correction

| Requirement | C1 | C2 | Code |
|---|---|---|---|
| 1 to 3. One read, authenticated and validated | Three opens: hash, parse, evaluator | One open. The bytes that are hashed are parsed as strict JSON and checked against the frozen schema | `cp_main.authorized_summary` |
| 4, 5. Carry it forward | Evaluator reopened the file without checking it | `preflight` returns the authorized summary and `run_evaluate` uses that object only | `cp_main.preflight`, `run_evaluate` |
| 6. Check the actual log | Against whatever digest the reopened file held | Against the authenticated digest, on the bytes parsed, at the gate and again after the lock | `cp_integrity.read_log` |
| 7. Detect early, else VOID | Pages were not checked at the gate | Pages are checked against the log before the lock. After the lock, a changed or missing log or page, or an integrity result unlike the authorized one, is A4 VOID | `cp_integrity.pages_match`, `cp_main.run_evaluate` |
| 8. Single execution | Lock before any outcome | Unchanged. A VOID keeps its lock and a second attempt is refused | `cp_main.consume` |

## One disposition changes with it

**An altered page found at E4 used to give A3. It is now refused at the gate, or VOID after it.** Requirement 7 calls for this:
once an authorized summary says these pages passed, a mismatch means the inputs changed. A3 therefore arises only at E3. A
failed acquisition is still A3. Neither result ever permitted a rerun or said anything about P.

## Consequential edits

| Edit | Reason |
|---|---|
| Version string, in the constants and the schema | New version |
| `cp_report.conform` split out of `dumps` | The gate uses the same schema check |
| Launcher runs `test_c2.py`; new manifest hash | New regression suite |
| Baseline tests: the altered-page test, the gate stub in one C1 test, the golden digest | Follow from the above. E1's golden digest is still reproduced |

## Unchanged

Byte-identical to C1: `cp_core.py`, `cp_calendar.py`, `cp_stats.py`, `cp_decide.py`, `cp_acquire.py`, `SESSIONS.txt`,
`CALENDAR.json`, `requirements.txt` and `vendor/`. So events, statistics, verdict order, request rules, calendar, thresholds and
costs cannot have changed. In `cp_const.py` only the version string differs. E3 acquisition behaviour is unchanged.
