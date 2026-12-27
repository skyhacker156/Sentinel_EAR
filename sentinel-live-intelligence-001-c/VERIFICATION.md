# SENTINEL-LIVE-INTELLIGENCE-001-C | Implementation return and verification packet

Claude (author), 27 December 2026. Binance.US public data, three symbols, one attended hour. **No live connection has been made. Activation NONE.**

## Readiness: READY FOR INDEPENDENT VERIFICATION. Live run on HOLD

Remaining, in order: Codex targeted check, your Windows offline check, your authorization.

**Dispatch provenance.** The original 001-C dispatch was not on the repository, and neither was a 001-B design. I built from the 27 December amendment and the first-session criteria in
001-A (73bfd92). "Existing ceilings" was read as: 60 minutes, 1 GiB, two reconnections, no retry after a refusal. If 001-C set others, tell me.

## What it does

| Priority | Delivered |
|---|---|
| 1. Connectivity | One hard-coded address, six streams: trades and best bid/ask for BTC/USD, ETH/USD, SOL/USD |
| 2. Persistent ledger | `raw.jsonl` written first, then `normalized.jsonl` and a hash-chained `ledger.jsonl` |
| 3. Integrity | Local receipt time on every record; exchange time where supplied; out-of-order, repeated, crossed and invalid messages kept and flagged |
| 4. Interruptions | Disconnections, PC pauses and quiet periods recorded as three different things |
| 5. Interface | One local page, refreshed every 5 seconds, that says so if it goes stale |
| 6. Reporting | Automatic replay, eight system checks, one report |
| 7. Opportunity detection | **Not built**, as instructed |

Measured each minute per symbol: spread, best-level size, trades, volume, relative volume, displacement, range, volatility and its change, movement against BTC, and quote imbalance.

## Facts that limit the data

1. **Best bid/ask messages carry no exchange time.** Only trades do. Quote delay cannot be measured, so quotes have a receipt time and an update number only.
2. **Relative figures use this session's own earlier minutes**, after 10 full minutes. No history is requested. They are weak for one hour.
3. **Size is the best level only.** Deeper liquidity is not collected.
4. **An unchanged quote is treated as still valid** while the connection is alive. The report shows the longest time without a change.
5. **Gaps in trade numbers are reported, not repaired.** They normally mean trades missed during a disconnection.

## Cost figure

`Taker fees + spread` is 4 bp plus the observed spread. It is a **floor**. Slippage, adverse selection, fill uncertainty and human delay are excluded and labelled so.
Maker execution is never assumed. HFX-001's STOP is unaffected: its cost figures were for a different venue, and nothing here re-tests it.

## What I ran (author checks, not independent)

| Check | Result |
|---|---|
| Offline tests, Python 3.12 and 3.13, Linux | 27 of 27 on both |
| Real sockets on this machine only, with a forced disconnection | Reconnected, gap recorded, replay identical |
| Deliberate faults inserted in the code | 17 of 18 caught. The other removes a sequence check that the hash chain also covers |
| Launcher in PowerShell 7.4 on Linux, with stand-ins for `py` and `w32tm` | Check, Authorize, Run hand-off and altered-file refusal all behaved |
| Speed | About 60,000 records a second; about 384 bytes per quote on disk, so 1 GiB allows roughly 780 quotes a second for an hour |

**Founder's Windows check, 27 December, commit dabda1f:** manifest matched, preflight passed, 26 of 27 tests passed (Python 3.12, PowerShell launcher). The one error was in the test,
not the collector: on Windows its sample authorization file got doubled line endings, and `live.py` correctly refused it. `test_live.py` now writes that file exactly.
**`live.py` and `run_live.ps1` are unchanged.** The corrected suite has not yet been run on Windows.

**Not tested:** the Authorize and Run stages on Windows, a real Windows clock query, and Binance.US itself. Message formats come from the documentation, read through a summary of a stored copy
dated 26 December 2026. If the live format differs, messages are still saved raw and the check reports FAIL.

## Targeted questions for Codex

1. Can any code path send anything except one `LIST_SUBSCRIPTIONS` message and protocol pings to `stream.binance.us:9443`?
2. Is there any sequence in which data is lost or altered without the report showing it? Try killing the process, filling the disk and moving the clock.
3. Does replay prove what it claims? It proves internal consistency. **It cannot prove the raw file is what the venue sent**, because the same PC writes the file and the hashes.
4. `advance()` and `span()` in `live.py`: is time weighting right across minute edges, disconnections and pauses?
5. Do the Authorize and Run stages work in PowerShell 5.1, in particular the `w32tm` text match and the `Q` key?
6. Is `websockets` 17.4 with `legacy=True` a single direct connection with no automatic reconnection?

```
cd sentinel-live-intelligence-001-c
sha256sum -c SHA256SUMS
python3.12 -m pip install websockets==17.4
python3.12 -B test_live.py
```

## Sources

- Streams: https://docs.binance.us/ (WebSocket market data streams; 24-hour limit, server ping every 20 seconds, 5 incoming messages a second)
- Fees: https://www.binance.us/fees (taker 0.02%, maker 0% for these pairs; the page's own table shows 0.0190%, so 2 bp is the higher figure)
- Pairs: https://www.binance.us/price?category=SPOT (all three listed)

Alpaca work parked. ENG-001-A remains sealed. Concentrated-risk deployment remains HOLD. All STOP dispositions preserved. **Activation NONE. STOP.**
