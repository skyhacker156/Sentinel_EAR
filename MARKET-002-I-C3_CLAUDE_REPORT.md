# MARKET-002-I-C3 — Evidence-integrity closure (Claude)

Sentinel Labs / Subutai / MARKET-002-I-C3 · 17 December 2026 · Base candidate b3fc3a9, independently verified (11/11 checksums, 56/56 tests, ledger hashes unchanged; C2 B1/B2 closed). Targeted changes to `report.comparative_report` only.

- Observer calculations, ledger hashes, thresholds and economic holds are unchanged. No new features.
- Activation NONE.

`MARKET-002-I-C2.sha256` is superseded by `MARKET-002-I-C3.sha256`.

## B1 — One comparison row per session

**Defect.** One session carrying twenty identical comparison rows yielded REPORTABLE, with "20 sessions" and 200 disagreements.

**Fix.** For the requested (pair, outcome, latency), every supplied session must contain **exactly one** matching row. Zero or more than one gives **STOP**, with no D. The comparison identity (session_id, pair, outcome, ℓ) is therefore unique.

- Counting and aggregation now use only those single rows; the earlier pass over all rows is gone.
- An explicit check makes STOP fire if included sessions ever exceed the number of unique supplied session_ids.
- Rows for other pairs, outcomes or latencies in the same session are unaffected.

## B2 — Canonical identities

| Field | Requirement | Implementation |
|---|---|---|
| `session_id` | Lowercase 64-character SHA-256 hex | `[0-9a-f]{64}`, full match |
| `et_date` | Canonical ISO calendar date | `YYYY-MM-DD` digits, parsed with `date.fromisoformat`, and round-trip equal to `isoformat()` |

Both must be unique across sessions. Any failure gives STOP before aggregation.

## Controls (10 new; 66 tests pass on Python 3.12.3 and 3.13)

**Positive:**

- 20 valid sessions → REPORTABLE.
- Extra rows for other ℓ and outcomes do not interfere.
- Real fixture reports carry exactly 12 unique comparison rows (3 pairs × 2 outcomes × 2 latencies).
- Leap date 2028-02-29 is accepted.
- A valid lowercase hex id is accepted.
- The validators accept real report ids.

**Adversarial:**

- One session with 20 identical rows → STOP.
- A duplicate row with a different D_s → STOP.
- A session missing the row → STOP.
- Ten invalid dates → STOP: 2027-02-30, 2027-1-05, 20270105, 2027-13-01, 2027-00-10, a leading space, a datetime string, a non-digit, None, and an integer.
- Seven invalid ids → STOP: uppercase, non-hex, 63 characters, 65 characters, a leading space, None, and an integer.
- 2026-02-29 is rejected by the validator.

All 56 prior tests pass unchanged.

**Ledger hashes are unchanged:**

| Fixture | Hash |
|---|---|
| example1 | `c3fc5249…a811` |
| example2 | `37371f30…39bd` |
| example3 | `32d10b14…97c3` |

## Commands (Windows PowerShell 5.1, repository root)

```powershell
git fetch origin claude/market-002-i-c3; git checkout claude/market-002-i-c3
py -3.12 -m unittest -v market002.test_market002
```

## Limitations

The C1 and C2 limitations stand. In particular, session identity is validated for form and uniqueness, but it is not re-derived from the ledger it claims to summarize. A fabricated but well-formed report remains outside what the gate can detect.
