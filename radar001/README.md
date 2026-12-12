# RADAR-001-C2 | Selected-pair paper adapter (offline candidate)

Built from handoff 5641e1cc1a1c21d7f67b2d20451e55acf4bbb47e. C1 tested code a06524f9e474cb7fe0cb6edec0586030d3f8bb3f. Existing releases and evidence remain untouched. Activation NONE.

## Rehearse in PowerShell

From this checkout's root, standard Python 3.12 suffices.

```powershell
py -3.12 -m unittest -q radar001.test_terminal radar001.test_adapter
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

## Selected-pair paper path (HOLD)

The existing paper journal stays account-wide, including prior BTC activity. Legacy ledger and closure fields named btc denote base units of the instrument in the attempt marker. C2 records symbol and asset_id in that marker and policy. BUY fee denomination is the selected base and SELL is USD. A bounded discrepancy remains unattributed without linked fee evidence. The 25 bp estimate requires checking for the selected asset. TradingView is visual only. Do not place parallel orders there.

For hosted screening each eligible asset additionally requires the broker id (canonical lowercase UUID) and fractionable true. The demo omits IDs. Selection uses historical observations. A new Alpaca Paper quote sets the actual proposed limit and size. Snapshot constraints must match the adopted grids, maximum if supplied and modeled $10.03 cost floors. Higher required cost floors are excluded from hosted screening. BTC retains its original minimum envelope. Other pairs freeze their observed minimum. A different pair or changed asset needs a matching release. There is no automatic substitution.

After independent review, separately authorize a read-only inventory and account check, select a pair, then release FD-B-2 D11R for that pair. Use the registered account, prior receipt and existing journal. D11R, Step F and FD-TRIP records each require the same additional JSON strings symbol (e.g. ETH/USD) and asset_id. Adopt the exact D11R digest, then use separate GET-only Step F and one-use manual FD-TRIP releases with matching experiment, candidate, report, predecessor and current session capacity. The handoff expires in 300 seconds. An existing BTC release cannot authorize the selection. The account must pass current eligibility, multiplier 1, shorting disabled, flat and unblocked, with no outstanding orders or unresolved journal state. Any stricter account-derived equity gate applies.

Only after those releases, the terminal invocation takes the following form. Variables represent the actual approved local inputs. No releases, credentials or evidence paths are supplied here. Use fresh output directories outside the checkout.

```powershell
py -3.12 -m radar001.terminal --raw $raw --snapshot $snapshot --out $screenOut --trip `
  --release-record $tripRecord --release-sha256 $tripSHA --adopt-policy-digest $policyDigest `
  --d11r-report $report --journal-dir $registeredRoot --out $closureOut `
  --renewal $stepFFolder --predecessor-closure $predecessorFolder
```

Select the released symbol by its displayed number. Check the new proposed terms before approving. S requests a discretionary exit at any point in the exit window, subject to a fresh quote, sellable inventory, venue floors and explicit confirmation. One SELL intent only. Partial fills or an expired window can leave exposure requiring separate disposition.

## Verification

44 targeted tests passed on Linux Python 3.12 with socket connections blocked. C2 synthetic ETH/USD tests cover release scope, metadata, quote and bar identity, Step F export and verification, PRE_START and the BUY prompt with no order intent, position and fill linkage, fee denomination and refusals. C1 simulations exercise confirmed entry and discretionary exit on five slots. No Windows, hosted execution, venue eligibility or fill evidence is claimed. Keep session.jsonl alongside the existing journal and closure. Screening scores are heuristic and replay markouts are hypothetical.
