# BB-001-V — Claude independent verification return

Repository: skyhacker156/Sentinel_EAR
Candidate: 49218d8d7f0c5685e8a6654db4f27ee9e85b8010 (branch codex/bb-001, 2 commits over main, files bb001/board.py and bb001/test_board.py only)
Provenance: dispatch relayed by the founder in chat. No BB-001 dispatch exists on gpt/strategic-dispatches (INDEX active = OFC-103).
Scope: offline only. No live capture, broker access or execution.

## Verdict: PASS (offline acquisition readiness)

## Checks Claude ran itself
- Author suite on CPython 3.12 and 3.13, with `-W error`: 5/5 OK.
- Separate probe with sockets blocked (connect, create_connection and getaddrinfo raise an error):
  - GET-only: there is one `conn.request` call. It is hard-coded to 'GET' against api.exchange.coinbase.com and sends no auth headers. The only hit on the string "key=" is `key=lambda`. Symbols go through quote(safe='').
  - Arithmetic: checked against an independent recomputation on a shuffled random 65-bar series. ret1/5/15/60, acceleration (ret5 minus prior ret5), relative volume (last 5m ÷ mean 5m of preceding 60m) and RV60 (60 log changes) match to 1e-9.
  - The bar in progress at the cutoff is excluded. A duplicate timestamp drops both copies. NaN, negative, string and bool values are rejected.
  - A 429 with an HTTP-date Retry-After is parsed. A second 429 ends that request as http_429.
  - A transport hang returns timeout and stops all later requests (transport_timeout).

## Acquisition blockers
None found.

## Acceptable exploratory limitations (recorded, not blockers)
1. **Exit 2 is expected in normal runs.** Coinbase omits candles for minutes with no trades, so illiquid USD pairs come back partial and complete65 < USD. Read summary.txt instead of treating exit 2 as a failure. Exit 0 needs every product to be complete.
2. **Quotes are skewed in time.** Tickers are fetched only after all candles, so quotes can trail the cutoff by minutes. Each row records ticker_at.
3. **The time budget is tight.** Each request opens a fresh TLS connection with at least 0.125 s spacing, and there are 2N+1 requests. With a few hundred USD pairs the run may hit the 480 s duration_limit near the end of the ticker phase. That stop shows as stop=duration_limit and in each row's state. It is honest, not silent.
4. **One hang ends the run.** A single transport hang stops the whole run. This is conservative and acceptable.
5. **--out parent must exist.** --out must be a new directory whose parent already exists (mkdir has no parents=True).

## Not verified
- Live endpoint behaviour, the real product count and the real duration. Verifying these would need live capture, which is not authorized.
- Execution on Windows. Statically: the code uses datetime.UTC (3.11+), CSV with newline='', binary raw output, ASCII output, and a utf-8-sig summary that is harmless to the tests.

## PowerShell 5.1 (offline tests)
```
git fetch origin codex/bb-001
git checkout --detach 49218d8d7f0c5685e8a6654db4f27ee9e85b8010
Push-Location bb001; py -3.12 -m unittest -v test_board; Pop-Location
```
Expected: `Ran 5 tests ... OK`
