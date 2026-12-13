# Subutai | MRS-001C | Claude return | ARCHIVE UNAVAILABLE: NO RESULTS

Frozen methodology: MRS-001B @ 9ce701fce1b0c791ab01f7ea555544e6cd842277 (branch base for this return). Activation NONE. All holds are preserved. There was no collection, broker access, optimization, alternative window, predictive claim or financial execution.

## Status
* **Archive identity: UNVERIFIED (unavailable to Claude).** OP01 `raw(10).jsonl` (SHA-256 d5076ef3…c2fe27ab6b8101eec0e7aa195d5cd7f2c4f) is not on any branch of Sentinel_EAR and was not attached. MRS-001A/B state that no raw data was published. Permitted reuse cannot be confirmed by Claude. The script needs an explicit founder flag before it will run.
* **Results: NONE.** Claude computed no accepted or excluded blocks, pressure, absorption classifications, delayed responses, momentum comparison or regression on OP01. Nothing here reports or implies an outcome.
* **Delivered:** a minimal reproducible offline replay (`replay.py`, stdlib only), a synthetic-fixture test suite (`test_replay.py`) and founder-local PowerShell 5.1 instructions (`FOUNDER_COMMANDS.md`).

## Independently executed by Claude
* `python3 -I mrs001c/test_replay.py`: **PASS 10/10** on a generated fixture with no market data. Coverage:
  1. 14/14 blocks accepted.
  2. P for one block and R recomputed independently in floats.
  3. Equal-block OLS slope recomputed independently.
  4. Hash mismatch → STOP.
  5. Count mismatch → STOP.
  6. Single lag violation → that block alone is excluded, with its reason logged.
  7. Nonconsecutive BTC match ID → STOP.
  8. Decreasing receipt → STOP.
  9. Non-UTC timestamp → STOP.
  10. One-signed pressure → STOP_COVERAGE, with no P/R columns or slope published.
  11. Heartbeat last_trade_id mismatch → block excluded.
  12. Production frozen constants unchanged.

Not executed: anything on OP01.

## Frozen rules implemented (no parameters exposed)
* **Identity:** SHA-256, line counts (58,628 total; BTC 17,855 by kind), ticker keys = disjoint union of match and initialization keys, explicit-UTC timestamps, nondecreasing receipts, consecutive BTC match IDs in file order. Any failure is a global STOP with no outputs. Nothing is repaired or sorted.
* **Blocks:** BTC-USD; 14 starts 18:41:00–18:54:00 UTC, 2026-12-12. `blocks` is hard-asserted ≤ 14 for this single session. C = S+30 s, E = S+60 s. Receipt time is kept at nanosecond precision, with file order as the tie-break and boundary receipts assigned to the next interval.
* **Lag:** 0 ≤ receipt − exchange ≤ 5 s for BTC matches, tickers and heartbeats in [S,E) and for every supporting record.
* **Heartbeats:** bracketed at S, C and E. Across the chain from the last heartbeat before S to the first at or after E: gaps ≤ 5 s, last_trade_id nondecreasing and equal to the latest preceding BTC trade ID.
* **Quotes:** last non-initial BTC ticker received strictly before B. Event age 0–5 s from B; 0 < bid < ask; sizes ≥ 0 with a positive sum; a paired match received before B; quote IDs strictly increasing across S < C < E; C event after S; E event after C. No fallback.
* **Pressure:** P = Σ(sign·price·size)/Σ(price·size) over [S,C). Maker sell gives +1, maker buy gives −1. Unknown side or nonpositive price or size excludes the block. Zero turnover excludes it.
* **Measures:** R = 10⁴(mE/mC − 1), M = 10⁴(mC/mS − 1). Sign(M) is compared with sign(R) as agree, disagree or neutral.
* **Classifications:** simultaneous: sign(P)(mC−mS) against ±dS/2, giving compatible_with_absorption, aligned or contradictory. Delayed: sign(P)(mE−mC) against ±dC/2, giving muted, aligned or contradictory. P = 0 is unclassified.
* **Annotations:** starting spread, bid and ask sizes at S, (bid−ask)/(bid+ask) size imbalance, gross turnover and cut spread.
* **Scoring:** coverage first. If fewer than 2 blocks have P>0, fewer than 2 have P<0, or P has zero variance → STOP_COVERAGE. Otherwise: all accepted rows including zeros, mean R, one equal-block OLS slope and intercept, and the slope compared with zero by sign only. No significance tests, subgroups or tuning.

## Interpretations requiring GPT/founder ratification
These resolve wording in MRS-001B that a reader could take more than one way. None of them depends on outcomes, because no outcomes were seen.
1. **Heartbeat reconciliation:** "latest BTC match ID preceding it" counts the BTC initialization `last_match` ID as a preceding trade ID. Initialization records stay excluded from all measurements. In practice this matters only before the first live match, which is around 18:40:43, outside every block.
2. **Supporting-record lag** is applied to: the bracketing and intervening heartbeats, the three as-of quote tickers, and each quote's paired match.
3. **Inventory:** any line whose body is not a typed WebSocket message counts as inventory, and that count must equal exactly 1.
4. **Output on a global STOP:** no files are written. The run prints a single STOP reason line. On STOP_COVERAGE, `blocks.csv` carries coverage columns only (start, accepted, reasons, match count, turnover).

## Checksums (SHA-256)
```
97e42cdf81d3ea1972925b18a849dc6ef5cbf8e8a645a6a3f113a953fa80886f  mrs001c/replay.py
2b780b7aa31f4fcb4ef5240fee349fc3e49aebf5df4787e56a7fc60f3a0181d0  mrs001c/test_replay.py
adafdbf13f5c5a1e803057a67a29b153f9d3a103a3453786f0550158800dd5d3  mrs001c/FOUNDER_COMMANDS.md
```

## Blocker and next action
* **Blocker:** archive custody. Only the founder holds OP01.
* **Next action:** the founder follows `FOUNDER_COMMANDS.md`. That means hash check, self-test, then one run with the reuse-permission flag, followed by a push of the derived `mrs001c/results/` or a relay of the console output. Claude then verifies the output checksums and publishes the descriptive report. GPT ratifies the four interpretations above, preferably before the run.
* Publication here is not operational release.
