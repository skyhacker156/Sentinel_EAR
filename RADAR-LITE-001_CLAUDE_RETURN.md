# RADAR-LITE-001 | Claude return: reuse map and essential gaps

Base: RADAR-C3 26363549fb2260264aa638bbcb7cca2a6064a84c; ORC collector 9e2d65409c2927809f4d30990ada18654cf22033.
Offline reading only. No acquisition, broker access, orders or implementation. All holds and evidence unchanged.

## Reusable now (existing commands)

| Need | Existing component | Status |
|---|---|---|
| Parse WebSocket market data | `orc002.collect --out DIR` (Coinbase public matches, heartbeat and ticker into raw.jsonl), `--check` | Records only. Needs live-acquisition authorization (FD-ORC002-R2) |
| Screen eligible instruments, 0-5 candidates | `radar001.terminal --raw raw.jsonl --snapshot eligibility.json --out DIR` | Works on recordings. Screens at **about t0+10 s of the recording**, not its end |
| Measurements | score, move_bp, spread_bp, depth_usd, trades, bid, ask, quote_utc, plus limit, quantity, reservation per candidate | Present in `session.jsonl` `screen` event |
| Entry, quantity, intended loss, stop, target, friction, break-even | `terminal.plan()` | Computed per candidate but **printed and logged only for the selected candidate** |
| Continuous observation after selection | `Panel.monitor` (fresh quote, move, distance to stop and target, S) | Runs only after a **simulated** fill, and only until the recording ends |
| Venue-quote scan (Alpaca REST, alternative) | `sl_pt_001i.preflight scan --live-read-only`, `observe --duration-s 600`, `volatility --symbol X/USD --scan-report ...` | GET-only. Needs FD-RADAR-RO-1. Produces scan_report.json |
| Terminal plus JSON | stdout, `session.jsonl` | Present |
| Heuristic labelling | "Rank heuristic only"; README: score has no validated probability interpretation | Present |

## Essential missing functionality (only these)

- M1. **Live source.** `Feed` accepts any `(receive_ts, msg)` iterator. A generator that wraps the existing bb002 connection, instead of a file, gives current data. It is small (one function) but is acquisition, so it needs authorization.
  Zero-code interim: start the collector, then after about 30 s run RADAR against the growing raw.jsonl. Candidates are then about 20-40 s old. Unverified on Windows. A partially written last line ends the run as HOLD (no orders involved).
- M2. **Candidate plan fields in JSON.** Attach the existing `plan()` result (stop, target, loss, gain, friction, breakeven) to each pick, not only to the selected one. About 3 lines.
- M3. **Evidence and counterarguments.** A deterministic function over the measurements already computed. Examples: spread versus move, depth versus notional, trade count, a single-coin concentration flag, and the standing findings below. About 30 lines.
- M4. **Observe-only mode for TradingView execution.** After selection, skip the simulated broker. You enter your actual TradingView fill price and quantity (or "none"), and the existing monitor tracks levels until Q or the end of the feed. Small, reuses `monitor` and `crossing`.

Without M2-M4 the current tool still works today as: screen → select → simulated shadow trip (fills are simulated, not yours).

## Labelling rules (keep)

- The score is a heuristic ranking only.
- "Break-even" = loss/(loss+gain): the win rate needed under an assumed two-outcome model. It is arithmetic, not a predicted probability.
- No validated probabilities exist: BB-004 closed INSUFFICIENT DATA; VANISH and HALF-LIFE showed no robust advantage.

## Standing counterarguments every output should carry

- HALF-LIFE-001: profitable exit snapshots lasted about 1 s; no profitable full-quantity exit 5-30 s after onset. Manual TradingView latency likely exceeds that.
- Costs: 25 bp per side plus the spread. Most 10-60 s moves in the record do not clear them.
- 00-USD dominated the positive cases. Treat single-coin concentration as a warning.
- A Coinbase signal is not an Alpaca fill: the venues differ, so reprice on the TradingView/Alpaca quote.

## Founder decisions required

1. **FD-LITE-1: execution path.** Manual TradingView paper orders sit outside the Sentinel journal, reconciliation and one-SELL controls. The C2 README said not to place parallel orders there. Decide: TradingView manual orders are permitted on the paper account only when no harness trip is open; evidence = TradingView/Alpaca order-history export after each trade. Harness holds remain unchanged.
2. **FD-ORC002-R2** (recording) and/or **FD-RADAR-RO-1** (REST scan). Live data under this dispatch is not authorized.
3. Optional: **authorize M2-M4** (and M1) as a bounded offline build by Codex or Claude, with no broker code.
