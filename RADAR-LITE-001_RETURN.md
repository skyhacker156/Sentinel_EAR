# RADAR-LITE-001 | FD-LITE-BUILD return (Claude, author)

Candidate: `claude/radar-lite-001` `bf24a9751e74a55ce43854cb46c89a64ded8498b` (tree `4de30c38da44d554aad565ac0e295ca6fb595aa6`), parent C3 `26363549fb2260264aa638bbcb7cca2a6064a84c`.
Files added: `radar001/lite.py`, `radar001/test_lite.py`. No existing file changed.
Activation: NONE until independent (non-Claude) acceptance and the FD-RECON-STANDING and FD-READ-STANDING records.
No network was used during implementation. All historical holds are preserved.

## What it does (five authorized changes)

1. **Advisory screening.** Alpaca asset grids only; the flat/cash=equity gate is not applied. Open positions are listed as disclosed exposure.
2. **Continuous bounded WebSocket.** Coinbase public feed (matches, heartbeat, ticker), subscribed only to Coinbase products that are Alpaca USD pairs. Limits: 1-240 min, 1 GiB raw, a 30 s no-frame stop. raw.jsonl uses the existing ORC format and can be replayed. Re-screen every 10-600 s (default 30).
3. **Alpaca repricing.** Keyless quote per candidate (top 15 Coinbase ranks), checked for venue identity, two-sided quote and freshness ≤ 5 s. The plan is RADAR `plan()` on the Alpaca quote: entry limit, quantity, intended loss, stop, target, gain, estimated costs, break-even win rate. The spread ratio against Coinbase is shown. Stale, mismatched, unsupported or friction-infeasible proposals are refused with a reason. At most 5 candidates.
4. **Read-only post-entry intelligence.** Positions and account via GET only (`--live-read`) or founder-entered (`--position`). Every position is tagged EXTERNAL_UNGOVERNED; LTC is additionally tagged FD-LTC-EXT-1. Shown: value at bid after fee, estimated P&L, and distance to founder stop and target (`--levels`, informational only). Open or closed is taken from each read, never assumed.
5. **Output.** `start.json`, `lite.jsonl` (every refresh), `latest.json`, `raw.jsonl`. A concise terminal table. Keys 1-5 focus a candidate, Q quits. Ctrl+C or the duration limit also stops it. The output folder opens automatically on Windows, outside the repo.

No order capability. lite.py imports no broker, order or p21 module (checked in a separate process). Account access goes only through `ReadOnlyTransport`, which emits GET only. Credentials come only from the shell environment and are never written.

## Labels in every refresh

- `ranking`: HEURISTIC.
- `validated_probability`: null.
- `breakeven_win_rate`: an arithmetic requirement, not a forecast.
- Standing counterarguments: HALF-LIFE, venue difference, costs.

## Tests (executed by Claude, the author: not independent)

| Suite | Python 3.12 | Python 3.13.18 |
|---|---|---|
| `radar001.test_lite` (11 new) + `test_terminal` + `test_adapter` + `test_pd2x` | 59/59 OK | 59/59 OK |

Run with `-W error::ResourceWarning`. The websockets 17.4 sync API signature (`connect` open_timeout/close_timeout/max_size/proxy, `recv(timeout)`) was checked locally. No real connection was made.

## Operational notes

- **Narrow loss window.** Quantity stays at the RADAR first-contact minimum (~$10 notional, exit floor $10.03). The feasible intended loss is narrow: in synthetic data at a 4 bp spread, about $0.055-$0.156. Wider Alpaca spreads raise the lower bound. A budget outside the window is refused with the window printed. Start at `--risk 0.10`.
- **Strict freshness.** Alpaca latest quotes on thin pairs may be older than 5 s and will be refused. This is intentional.
- **Unverified on Windows and against live services.** The independent verifier should run the demo on Windows and one short attended live session.

## Founder decisions

1. Independent acceptance of `bf24a97` (Codex or GPT exact-pin run of the 59 tests plus the demo).
2. FD-RECON-STANDING and FD-READ-STANDING. Templates are in RADAR-LITE-001_FOUNDER.ps1.txt; they take effect only after step 1.
3. FD-LTC-EXT-1 (unchanged): LTC trade external; hold or close at founder discretion.
