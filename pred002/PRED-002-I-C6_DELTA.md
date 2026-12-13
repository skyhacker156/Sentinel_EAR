# PRED-002-I-C6 — B1 stale slot authorization (delta vs `2e12aff`)

Branch `claude/pred-002-i-c6`, built on `2e12aff67ebdfdb42e44d63dd09dc56556e9c40a`. It responds to Codex `0e2e449a6ca44d9aa93ee7b3437c55ded775dddc` (C5-V, B1).
**C6 candidate digest: `efa41111bdfb6b9535eddeed14c6317bda064c7ca61c28e85d7e83aa1fc093da`.**
Offline only. `capture.py`, `replay.py`, `admission.py`, `evaluate.py` and the frozen protocol are byte-identical to C5. SZ-2 compatibility still holds: the pins match. The exclusive timestamp convention, the PRED-001A STOP and all historical holds are preserved.

## Change (`campaign.cmd_slot` only)

If `ROOT/auth/slotKK.json` already exists, it is parsed and compared **in full** with the freshly derived authorization: schedule hash, sizing release ID and raw hash, digest, window, limits and index. Any difference, or an unparseable file, is refused before capture is called. The refusal names the differing keys and leaves the file unchanged. An identical file is reused as is.

## Tests (executed by Claude; affected suite only)

`python -m unittest pred002.test_pred002`: **58/58 OK** (C5 had 56). The capture step is replaced by a stub that calls the real `capture.admit` and stops before any connection; the clock is inside slot 1; the sizing archive and the 50-slot schedule are synthetic and pass their checks.
- **Exact reuse (positive control):** the first `slot` writes `slot01.json` and passes admission. A repeat reuses the identical file, passes again, and leaves the file's bytes unchanged.
- **`schedule_sha256` mismatch:** refused before capture is called, with the file unchanged and no `slot01` folder created.
- **`sizing_raw_sha256` mismatch:** refused the same way.
- **Mutation:** removing the comparison is killed.
- **Not executed:** the unaffected suites; any live connection.

Remaining prerequisites (unchanged): the founder verifies the SZ-2 raw hash locally, re-runs `sizing-check` under this candidate, and publishes the frozen schedule before slot 1. No new sizing capture is indicated.
