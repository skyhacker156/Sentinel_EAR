# PRED-002-I-C3 — sizing admission correction (delta vs `7567ae7`)

Branch `claude/pred-002-i-c3`, built on `7567ae7783e67f424a502ef0800fd297e6e6dfe6`. It responds to Codex independent verification `codex/pred-002-i-c2-v` @ `75e9f42a625f0551eb837a76ca2b4fffa0c08a00` (sizing HOLD).
New candidate digest: `fcce235779375b7a7bb2773f78f3b897124031d33be3b77212ef619f4c2e0003` (replaces `a9ee8229…bce4`; any authorization written for C2 is refused).
Offline only: no capture, network, broker access, execution or optimization. The 15-minute protocol, hypothesis, features, horizon, baselines and thresholds are unchanged. PRED-001A STOP and all historical holds are preserved.

## Changes

1. **Frame ceiling (Codex blocker), `capture.py`.** `frames >= max_frames` is now checked at the top of the loop, before the next `ws.recv()`. The post-receive check was removed. No frame beyond capacity is received and discarded.
2. **Count-only sizing evidence check, `campaign sizing-check ROOT`.** This writes `sizing_check.json` and prints PASS/FAIL per item. It covers:
   - **Purpose and authorization:** sizing purpose; authorization hash equal to the session record; authorization valid at session start.
   - **Raw integrity:** no unparseable outer lines; ordinals equal to the line number from 0; one session only; final newline present; `summary.json` raw bytes = file bytes = streamed bytes; summary frames = line count; raw SHA-256 recorded.
   - **Unparseable inner bodies:** any one fails the gate. Replay would otherwise count such a frame while keeping the book valid (Codex finding).
   - **Book validity, 10 s denominator:** valid share over **all 10 s snapshots** per symbol, at least 95%. It is not computed from `valid_rows`, which counts 30 s decisions.
   - **Remaining section 6 items:** stop = `duration`; 9/9 acknowledgements; zero trade-continuity faults; lag p99 < 1 s; largest frame < 16 MiB; frames and bytes below half the 900 s limits; eligible rows ≥ 68.

   It reports only counts and booleans, never features, returns or model output.
3. **Pre-evaluation hold HOLD-TS1 (equal timestamp).** `snapshot_grid(t)` runs before a frame received at exactly t is applied, so the snapshot excludes it, while protocol section 3 says "≤ t". This is recorded in the protocol and in `evaluate.PRE_EVALUATION_HOLDS`. `evaluate.py` and `campaign evaluate` refuse to run while it is open. The current behaviour is pinned by a test. **It has not been resolved:** that is a founder choice between the code and the text. The exclusive cutoff carries no future leakage.

## Tests (executed by Claude; affected suite only)

- `python -m unittest pred002.test_pred002`: **48/48 OK** (C2 had 43).
- **Codex controls reproduced:** with a two-frame ceiling and ACK + `{}` + `{}`, and with ACK + `{}` only, both cases give an immediate `frame_limit`, **exactly 2 receives** and **2 preserved lines**.
- **Sizing evidence:** a clean synthetic 900 s session passes, with 89 or more 10 s snapshots per symbol and 84 eligible rows. An unparseable body, an ordinal gap and a byte mismatch each fail the gate. Stalled BTC heartbeats fail the 10 s validity share.
- **Hold:** evaluation is refused while the hold is open, and the equal-timestamp exclusion behaves as recorded.
- **Mutation:** 5 of 5 killed: cap after receive (the C2 behaviour), unchecked body parse, decision-row denominator, unchecked raw bytes, hold removed.
- **Not executed:** the unaffected ORC/BB suites; a live connection.

## Open before any campaign

The single-use rule for sizing remains founder-controlled across output directories, as Codex notes. The founder seals the raw SHA-256 independently. HOLD-TS1 must be resolved before evaluation, but does not block the sizing trial.
