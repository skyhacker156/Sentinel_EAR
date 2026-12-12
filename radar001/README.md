# RADAR-001 | Manual BTC paper terminal

Offline candidate 29b3619468a7f334b8cfc70e2ecdab13f39809f3 on WP05-R12 branch 127933b83e3c568cfcb1aafd712bcb38afc29f83. BB-001 board and BB-002 stream copied unchanged from 9e2d65409c2927809f4d30990ada18654cf22033. No release included. All holds remain.

## Rehearse from repository root in PowerShell

```powershell
py -3.12 -m unittest -q radar001.test_terminal
$out = Join-Path $env:TEMP ("RADAR_" + [guid]::NewGuid().ToString("N"))
py -3.12 -m radar001.terminal --out $out
Get-Content (Join-Path $out "session.jsonl") -Tail 4
```

Choose 1 and try 0.10 on the synthetic board. Enter the displayed APPROVE token exactly to buy. After the fill press S in an interactive Windows console (S then Enter on Unix), then enter the new SELL approval token. Enter alone declines. A declined SELL returns to monitoring within the existing attempt limit. Q ends offline monitoring with residual exposure reported. Always wait for the prompt before entering a key. Replay time pauses for approval. Use a new output directory each time.

For a private existing ORC recording, add `--raw "C:\path\to\raw.jsonl"`. No credentials or downloads required for replay. It uses simulated account balances and fills at the limit, never historical execution evidence.

## What the display means

The screen reads the first 10 seconds of a local stream after inventory discovery. It uses BB-002 continuity and two adjacent five-second windows, online USD products with ticker acknowledgement, active flow, recent timed quotes and observable movement. Zero to five candidates in descending order of movement bp minus spread bp plus log(1 + smaller displayed side in USD) plus log(1 + trades). This heuristic has no validated predictive probability. Other symbols are observation-only. BTC may be absent. Skip that screen if so.

BTC sizing uses the existing first-contact rule. The engine fixes the smallest modeled exitable quantity. The dollar budget determines the intended stop bid, rounded up and rejected if infeasible at that quantity. Estimated friction includes limit versus bid and estimated fees of 25 bp per side. The illustrative target is 1.5 times net planned loss. Break-even is loss / (loss + gain) for two exact outcomes. Actual fills, fees, partial fills and manual delays can change outcomes. The stop is not a maximum loss. No broker stop or target is placed.

The monitor refreshes about once a second plus read latency. S is available regardless of price. The reason records the level observed when S was requested. Crossing either level never submits anything. Existing open orders, including protective orders, block submission. RADAR has no authority to cancel them. No retry of a submitted SELL. An incomplete fill, unresolved account or expired exit window can leave exposure. Check the governed journal and obtain separate disposition before further action.

## Paper route remains on hold

Only the explicit --trip suffix accepts existing P2.1 manual trip arguments, after --raw and --out. Recorded ranking is historical context only. No recorded price authorizes submission. The broker path requires fresh Alpaca quotes, bound account and policy, one-use FD-TRIP release, clean pinned checkout, valid predecessor, fresh Step F renewal, session and journal checks. It accepts no START path. The paper engine retains its BUY ceiling, equity floor and stricter adopted limits. The terminal checks quote age again at confirmation. A refusal can consume a release. No past release is reusable.

The optional runner hook replaces scheduled waiting with manual observation, preserving the existing attempt, settlement and closure paths. The screen never widens symbol authority. Historical RT04-X reported flat, uncertified. Current account state unknown. Confirm WP05-R12 acceptance, validate this package independently and run separately released read-only readiness before requesting one new manual BTC/USD trip. No other symbol or account authority assumed.

## Author verification

Python 3.12.16 Linux, 18 targeted tests passed with socket connections blocked. Covered synthetic and recorded-format replay, empty and capped rankings, symbol refusal, dollar and exit floors, stale confirmation, foreign positions, open-order conflict, early profit, target without action, manual target exit, declined and partial exits, no duplicate submission, journal and release refusal. Interactive prompt sequence also exercised with a synthetic subprocess. No Windows runtime, real recording, actual account, hosted paper fill or released positive P2.1 integration was tested. No live acquisition or financial execution.
