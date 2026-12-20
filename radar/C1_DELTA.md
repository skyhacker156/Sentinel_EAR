# MARKET-RADAR-001-A-C1 — Targeted corrections (Claude)

Founder dispatch SUBUTAI — MARKET-RADAR-001-A-C1, 2026-12-20, after Codex static verification HOLD.
Base candidate `a2b14c4`. Corrections only, no redesign. Activation NONE. Economic STOPs preserved.

## Corrected candidate
`radar/market_radar_001.pine` — SHA-256 `abdde6eb0eecd0e3796ba042168bb7c230d3b736afacac7c3a933c99c799bffb` (previous `d92744f1…a9ed`).
Diff: 1 file, +10 / −6 lines.

| # | Finding | Change |
|---|---|---|
| 1 | Plotted VWAP used the forming bar | New `cVwap = conf(vw)`. Plot now draws `cVwap`, titled "VWAP (last confirmed bar)" |
| 2 | Divergence-age counters and their dashboard flags used the forming bar | `bSinceBull = conf(ta.barssince(bullDv))`, likewise for bear. `barssince` still runs on every bar, and `conf()` drops the forming bar. The dashboard "●" for rows 4–5 reads these counters |
| 3 | Venue and quote mismatch undisclosed | Defaults unchanged (`BINANCE:BTCUSDT`, `BINANCE:ETHUSDT`). Tooltips on both inputs and a code comment state that, on a Coinbase USD chart, the default comparison is cross-venue and cross-quote unless the inputs are set to `COINBASE:BTCUSD` / `COINBASE:ETHUSD` |

Unchanged: all other logic, inputs, thresholds, plots and the 2 `request.security()` calls.

## Recompile
Pine Editor console, founder layout on `COINBASE:LTCUSD` 1m, untitled unsaved script:
"Compiling..." 6:54:31 PM, then **"Compiled."** 6:54:34 PM ET (2026-12-20). The add-to-chart step was again
refused by the Basic 2-indicator limit. Founder layout studies were the same before and after: Overlay,
VWAP auto-anchored, Volume, RSI divergence indicator. Symbol and resolution were not changed.
- An intermediate attempt at 6:53:27 failed with "grpV is already defined". The editor had restored the
  earlier untitled draft and the paste appended to it. The editor was cleared and pasted once. This is a
  tooling artifact, not a script defect.
- Note: the untitled draft persists in the browser's Pine Editor. It is not saved to the account.

## Delta verification packet (Codex, static, items 1–3 only)
1. SHA-256 of `radar/market_radar_001.pine` equals `abdde6eb0eecd0e3796ba042168bb7c230d3b736afacac7c3a933c99c799bffb`?
2. Is the plotted VWAP series derived only from confirmed bars?
3. Do `bSinceBull`, `bSinceBear` and the row 4–5 flags exclude the forming bar?
4. Do the BTC/ETH inputs disclose the Binance USDT vs Coinbase USD mismatch?
5. Is anything outside items 1–3 changed? Check with `git diff a2b14c4 -- radar/market_radar_001.pine`.

PASS / FAIL / CANNOT CHECK, one line each, to `codex/market-radar-001-a-c1-v`. No browser.
