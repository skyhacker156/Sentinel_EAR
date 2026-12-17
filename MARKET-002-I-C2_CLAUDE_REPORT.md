# MARKET-002-I-C2 — Evidence-gate corrections (Claude)

Sentinel Labs / Subutai / MARKET-002-I-C2 · 17 December 2026 · Base candidate 9ccbf91, independently reproduced (10/10 checksums, 48/48 tests, all three ledger hashes). Targeted corrections to `report.comparative_report` only.

- Observer arithmetic, fixtures, ledger hashes, thresholds and holds are unchanged.
- Activation NONE.

`MARKET-002-I-C1.sha256` is superseded by `MARKET-002-I-C2.sha256`.

## B1 — Duplicate session admission

**Defect.** Twenty copies of one session report satisfied the session and discordant-decision minimums.

**Fix.**

- `session_report` now carries `session_id = sha256(et_date | final ledger hash)` and `et_date`.
- Before any other check, `comparative_report` returns **STOP** (no D) unless every session has:
  - a valid 64-hex `session_id`;
  - a valid `YYYY-MM-DD` `et_date`;
  - and both are **unique** across the supplied reports. That is one session per trading date.

Rejection happens before aggregation.

## B2 — Excluded-session contamination

**Defect.** Discordant decisions from a session excluded from the estimate (D_s = None) counted toward the 200 minimum.

**Fix.**

- `discordant_resolved` now counts only rows that contribute to the primary estimate (D_s not None).
- Excluded-session discordant decisions are reported separately as `discordant_in_excluded_sessions`, together with `sessions_supplied`.
- **Missingness surveillance still covers all supplied sessions,** including excluded ones.

## Controls (8 new; 56 tests pass on Python 3.12.3 and 3.13)

| Control | Type | Expected | Result |
|---|---|---|---|
| 20 copies of one session | negative | STOP | pass |
| 20 distinct sessions | positive | REPORTABLE | pass |
| Same et_date, different id | negative | STOP | pass |
| Missing id; empty date | negative | STOP | pass |
| Real fixture reports | positive | Distinct 64-hex ids | pass |
| 20 included × 9 discordant + 1 excluded × 20 | negative | INSUFFICIENT; counted 180, excluded 20 | pass |
| 20 included × 10 discordant + 1 excluded × 20 | positive | REPORTABLE; counted 200; 20 of 21 supplied | pass |
| Excluded session with an unexplained 20-point missing gap | negative | STOP (without it: REPORTABLE) | pass |

All 48 prior tests are unchanged and pass. The existing gate tests now give each fake session a unique identity.

**Ledger hashes are unchanged** (the reports are not part of the ledger):

| Fixture | Hash |
|---|---|
| example1 | `c3fc5249…a811` |
| example2 | `37371f30…39bd` |
| example3 | `32d10b14…97c3` |

## Commands (Windows PowerShell 5.1, repository root)

```powershell
git fetch origin claude/market-002-i-c2; git checkout claude/market-002-i-c2
py -3.12 -m unittest -v market002.test_market002
```

## Limitations

The C1 limitations stand. In addition:

- **Identity is self-reported by the session report.** The gate checks validity and uniqueness. It does not re-derive `session_id` from the ledger.
- **One session per date is enforced.** A legitimate second session on the same date, such as a split session after a reconnect, would be rejected and must be merged upstream.
