# PRED-002-I — Claude implementation return

Base: `codex/pred-002-cap` @ `e99c3bcac7d2e4290dae1b6fc1de8e3bbf07e818`. Branch `claude/pred-002-i`.
Offline only. **No capture was run, no network was used and no observations were accessed.** No broker access, execution or optimization. PRED-001A STOP and all historical holds are preserved.

## Delivered

| File | Purpose |
|---|---|
| `pred002/capture.py` | Capture-only ORC sibling: one socket; BTC/ETH/SOL; matches, heartbeat and level2_batch; verbatim raw with `ord`, `session`, `utc_ns` and `mono_ns` stamped immediately after recv; 9-way acknowledgement or stop; venue error stops; byte accounting before write; frame, byte, duration and message ceilings; reuses `orc002.collect.overloaded/sample` unchanged; refuses to start without `--authorization` or beyond CAP ceilings. No REST, ticker or reconnect. |
| `pred002/replay.py` | Deterministic book reconstruction with exact Decimal; invalidation with reasons; liquidity accounting; depletion classification; refill; causal 10 s grid; feature rows. |
| `pred002/evaluate.py` | Frozen primary test (OLS, symbol intercepts, Newey–West), stdlib only. |
| `pred002/test_pred002.py` | 30 synthetic offline tests. |
| `pred002/PRED-002-I_PROTOCOL.md` | Frozen hypothesis, baseline, horizon, acceptance and the sizing trial. |
| `pred002/MANIFEST.sha256` | SHA-256 of the files above. |

## Net change vs. identifiable cancellation and execution

The **primary** feature uses only **net** visible size changes at fixed price levels. Depletion explicitly includes executions and is never relabelled. Classification is secondary and conservative:
- **exec_attributed** needs an observed match at the same maker side and price, strictly inside the batch interval.
- **cancel_inferred** is only the remainder in an unambiguous, trade-continuous interval. It is labelled *inferred*, because batch data have no order IDs and within-batch churn nets out.
- Boundary ties, late matches, trade-ID faults and executions masked by refills all go to **ambiguous**.
- Classification waits for the next batch, so it never backfills features.

## Tests (executed by Claude)

- `python -m unittest pred002.test_pred002`: **30/30 OK**. The tests cover book rules (absolute sizes, zero deletes, whole-batch validation, missing initialization, crossed book, malformed numbers and sides, snapshot replace without merge, duplicate levels, recovery needing a snapshot plus a heartbeat); attributed execution vs. inferred cancel; waiting for the next batch; boundary ties and late matches marked ambiguous; masked executions; pre-batch band membership; migration identity; out-of-band changes; refill completion and censoring; trade-ID skip, repeat and reversal; heartbeat disagreement; taker sign; `last_match` ignored; stale heartbeat; late frame; clock discontinuity; ordinal break; incomplete acknowledgement; **causality** (features at t are unchanged when frames after t differ); outcome epoch guard; byte-identical determinism; capture subscription, raw format, acknowledgement, error, frame and storage limits, and refusals; capture→replay round trip; evaluator accepting a planted effect, rejecting the null, wrong sign, small samples and low coverage, plus the solver.
- **Mutation check:** 8 targeted mutants. 7 were killed: taker sign, post-batch band, boundary tie, heartbeat gate, snapshot merge, grid peeking at the next frame, and the outcome epoch check. 1 was equivalent: a redundant late flag, which was then removed from the code. The post-batch-band mutant initially survived; the `test_band_membership_uses_pre_batch_mid` test was added and it now fails as intended.
- Existing suites `orc002.test_collect` and `bb002.test_stream`: OK (13 tests, 1 skipped). The `bb001.test_board` import error is pre-existing: that test imports `board` directly and only runs from inside `bb001/`. It is unchanged here.
- **Not tested:** a live websocket connection (`websockets` was not installed here and network use was not authorized); real Coinbase snapshot sizes and rates; behaviour at 4 h scale.

## Known limits

- Public `level2_batch` uses 50 ms netted batches with no independently checkable book sequence. Silent loss cannot be ruled out, and a healthy trade stream does not certify the book.
- Executions vs. cancellations can only be inferred, never observed.
- Power for the primary test was not computed (no prior effect size).
- Capture has no hard preemption of in-flight I/O, and its stop on a disk failure depends on exceptions surfacing.

## Next action (founder)

Decide whether to authorize the single 900 s sizing trial in protocol section 6. Nothing else is proposed.
