# RADAR-001-C1 | Multi-instrument offline terminal

Built from handoff b3ccbd0dafe20a1b556f518ecdda415fa9815267 (code 29b3619468a7f334b8cfc70e2ecdab13f39809f3). C1 tested code a06524f9e474cb7fe0cb6edec0586030d3f8bb3f. Existing releases and evidence remain untouched. Activation NONE.

## Rehearse in PowerShell

From this checkout's root, standard Python 3.12 suffices.

```powershell
py -3.12 -m unittest -q radar001.test_terminal
$out = Join-Path $env:TEMP ("RADAR_" + [guid]::NewGuid().ToString("N"))
py -3.12 -m radar001.terminal --out $out
Get-Content (Join-Path $out "session.jsonl") -Tail 6
```

Try 0.10 for the dollar loss, then 2 for ETH/USD in the built-in synthetic example. Check the full proposal and enter the displayed APPROVE token. After the simulated fill, press S in an interactive Windows console (S then Enter on Unix). Approve the new SELL token or press Enter to decline. S works before either level. A level crossing never submits an order. Declining SELL returns to observation within the existing attempt limit. Q ends offline monitoring and reports residual exposure. Replay pauses at prompts.

## Use your own offline data

For a local ORC recording and a matching, normalized broker eligibility snapshot, create a new output folder via the terminal.

```powershell
$out = Join-Path $env:TEMP ("RADAR_" + [guid]::NewGuid().ToString("N"))
py -3.12 -m radar001.terminal --raw .\raw.jsonl --snapshot .\eligibility.json --out $out
```

Use demo.json as a schema example only. It contains invented metadata. No keys or account identifiers are needed. Snapshot fields are inputs, not verified broker evidence. Use exact broker symbols, active tradable USD crypto assets, explicit account eligible_symbols, per-asset limit_ioc support, min_order_size, min_trade_increment, price_increment, buy_floor_usd and sell_floor_usd. Include max_order_size if applicable. Missing required terms exclude the pair. The account must be active and resolved, with crypto enabled, no blocks, no open orders, no positions and equal cash and equity meeting the stricter of the snapshot floor and $2,700. Only replay-clock freshness is tested offline.

The intersection with the recorded board uses exact BASE-USD to BASE/USD identity. No alternate asset, stablecoin substitution or BTC fallback. Two five-second intervals use BB continuity checks, active trades, timed quotes and displayed depth. The score is movement bp minus spread bp plus log(1 + smaller displayed USD depth) plus log(1 + trade count). Filter for feasible entry, current exit and budget before taking up to five. Any eligible pair can occupy any slot. The score has no validated probability interpretation.

The existing first-contact rule sizes the smallest modeled exitable quantity on the pair grid, retaining the $10.03 minimum cost assumptions or higher instrument floors, and the $15 maximum BUY reservation. The dollar budget sets the stop bid and can exclude an instrument. The illustrative target is 1.5 times modeled net loss. Break-even is loss divided by loss plus gain under two exact outcomes. Estimated friction assumes 25 bp each side plus spread. These levels place no protective orders or target orders. Loss can exceed the requested budget. Existing orders block submission. No blind cancellation, automatic exit or repeat submission of a partial exit.

The existing single-position ledger uses legacy BTC field names internally. The exact offline StubBroker, policy, quote, proposal hash, confirmation and order reconciliation bind the pair. No new execution kernel. The pre-existing hosted FD-TRIP path still permits only BTC/USD and requires separate release and live venue checks. No hosted multi-symbol adapter is claimed.

## Evidence and test results

session.jsonl records the screen, selection, plan, observations, confirmations, fills and outcome. orders.jsonl is the engine journal for a simulated selection. After the decision, quote_markout records the ten-second future bid versus the screened limit after assumed fees for each displayed pair, including passes. Missing or insufficient quotes are null. These are hypothetical quote labels, not fills. Keep synthetic and historical samples separate. One run cannot calibrate win probabilities.

Linux Python 3.12, 31 targeted tests passed with socket connections blocked. Five slots completed confirmed simulated round trips. Checks covered asset and account exclusion, backfill, price grids, budget, exact token, swapped quote before intent, changed constraints, missing horizon, stale data, discretionary exit, target without action, declined and partial exits and hosted refusal. A separate CLI rehearsal selected slot 2, recorded two ETH/USD intents, bought and sold 0.003382 simulated ETH and closed flat. Windows, current broker eligibility and hosted fills are unverified.

## Founder decision required

Authorize a separate offline extension of the governed Alpaca Paper BTC-only binding to the exact founder-selected, account-eligible USD spot crypto pair for one manual round trip. Bind both sides, asset ID, price and quantity grids, venue quotes, inventory, fees, journal and release to that pair. Retain the existing caps, stricter equity floor, one position, limit IOC, long only, no leverage, separate confirmations and all historical holds. No live access or orders under that extension.

Before any hosted order, independently verify that adapter and applicable WP05-R12 controls, separately authorize read-only account, inventory and fresh quote readiness, then issue a new one-use release for the exact verified commit, account and selected symbol with accepted predecessor and renewal. No existing BTC release conveys that authority.
