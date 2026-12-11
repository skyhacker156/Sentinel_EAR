# MOB-001 discretionary BTC-USD spot observer

Offline implementation. Activation NONE. Track A HOLD. This directory has no dependencies on Sentinel execution code. Python 3.12. Capture and mocked transport tests use websockets==16.0. Replay and measurement need only the standard library.

## PowerShell 5.1

From the repository root, replay the short synthetic tape into a new file:

    py -3.12 .\mob001\observer.py replay .\mob001\synthetic.jsonl .\synthetic-derived.jsonl
    py -3.12 -m unittest discover -s .\mob001 -v

Proposed future founder-local capture, unexecuted. Use a new private directory outside Git. Existing data restrictions apply. The invocation opens a single public connection and subscribes only to ticker, level2, market_trades and heartbeats for BTC-USD.

    py -3.12 .\mob001\observer.py capture "$env:LOCALAPPDATA\MOB001-take01" --seconds 330

The receive loop ends at the deadline, 20,000 iterations or after the raw file reaches 32 MiB, whichever comes first. A final frame can exceed the byte threshold; the inbound message limit is 4 MiB. Connection shutdown and local file I/O can add elapsed time. No reconnection. Raw JSONL stores UTC receive time and exact decoded text frames, including source timestamps; timeouts, clock ticks and closure are local records. Derived JSONL stores one row per record, independently replayable in original order. Terminal prints measurements by second. Use a fresh destination for replay.

## Measurement conventions

* Book quantity updates replace the size at a level; zero removes it. Best displayed bid/ask and spread are USD per BTC. Resting imbalance is (bid BTC minus ask BTC) / total BTC within an inclusive 10 basis points either side of the midpoint.
* Ticker last-price movement is the percent change from the last observation at or before each 60/300-second cutoff, using local UTC receipt time. Warmup produces null.
* Executed imbalance over the trailing 60 receipt seconds is (aggressive buy BTC minus aggressive sell BTC) / total executed BTC. Coinbase specifies maker side. Maker SELL contributes aggressive buy, maker BUY contributes aggressive sell. Initial historical trade snapshot is excluded. Zero volume yields null.
* Five-second freshness is a conservative observation rule. It can suppress valid quiet markets. Clock synchronization matters. Missing snapshots withhold dependent outputs; missing heartbeat withholds all. Sequence, timestamp, malformed payload, duplicate trade, heartbeat continuity, stale established channel or disconnect faults suppress all further measurements for this capture. First fault is retained; later frames and terminal reason remain available in raw. No automatic recovery. Exact replay presumes intact raw lines. No exchange-side book checksum, wire-level packet archive, independent venue validation or prediction.
* Subscription and schema sources: https://docs.cdp.coinbase.com/coinbase-app/advanced-trade-apis/websocket/websocket-endpoints and https://docs.cdp.coinbase.com/coinbase-app/introduction/changelog (2025-07-30 maker-side clarification).

## Offline evidence

Author run: CPython 3.12.16, Linux, websockets 16.0. Six targeted tests passed, including 300-second generated tape, inverted maker sides, book band, snapshot failure, duplicate/gap/stale/loss, fake socket, byte-identical replay and truncated-session handling. Windows execution and live exchange conformance remain unverified. Short fixture replay output SHA-256: 58d8574dfbcac72a6df1a4cdd7d53c0a9486ac7dde543e9bcd5074f0d9452dad.
