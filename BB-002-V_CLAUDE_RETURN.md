# BB-002-V — Claude independent verification return

Repository: skyhacker156/Sentinel_EAR
Candidate: f096273274f39e62b06619a531d8dec50f3a2bc6 (branch codex/bb-002)
Files added: bb002/stream.py and bb002/test_stream.py only.
Provenance: dispatch relayed by the founder.
Scope: offline only. No live acquisition, credentials, broker access or execution.

## Verdict: PASS (offline), conditional on one invocation pin
websockets==17.4 must be installed, as in the PowerShell section below. That is an invocation step and needs no code change.

## BB-001 unchanged
`git diff 49218d8d..f096273 -- bb001` is empty, and the bb001 suite still passes 5/5 at f096273.

## Checks Claude ran itself (CPython 3.12)
- **Author suite** (`-W error`): bb002 5/5 OK.
- **Trade continuity**:
  - A normal sequence gives `active`, trades=1.
  - A missed trade id gives `active_partial`/`gap_or_invalid` with trades blank.
  - Duplicates and ids that go backwards count as faults, and the duplicate trade is not counted again.
  - The cross-check holds: matches_seen = end_id − start_id.
- **Heartbeat freshness**:
  - Heartbeats more than 5 s apart are faults, giving `unknown`/`gap_or_invalid`.
  - A read more than 5 s after the last heartbeat is received gives `stale_or_clock`.
  - Heartbeats that go backwards or repeat are rejected as faults.
- **Interval arithmetic**:
  - Each publish covers the interval from the previous boundary heartbeat to the latest heartbeat.
  - Volume is rebased at each boundary, so matches after the last heartbeat roll into the next interval.
  - move_pct is computed only when trades lie within 5 s of both boundaries. That logic was reviewed, and the author tests cover it.
- **Inactivity discrimination**: `inactive` (trades=0) requires a confirmed subscription, fresh heartbeats that advance, no faults and an unchanged last_trade_id. No heartbeat, no progress, stale data or an unconfirmed subscription each produce `unknown` with a distinct reason. None of them produce inactive.
- **Subscription coverage**:
  - Only products that are online and not trading-disabled are subscribed.
  - A product counts as acknowledged only if it is listed under both `matches` and `heartbeat`.
  - An `error` frame stops the run with exit 2.
  - Unsubscribed products stay on the board as `unknown`.
- **Finite limits**:

  | Limit | Value |
  |---|---|
  | Inventory | 20 s |
  | WebSocket open | 8 s |
  | Watch duration | 180 s, hard cap 183 s |
  | Frames | 500k |
  | Raw bytes | 192 MiB |
  | Products | 2000 |
  | Frame size | 1 MiB |
  | Queue | 32 |

  Frame, storage and duration stops were exercised by the author tests.
- **End-to-end offline run**: run against a local WebSocket server on 127.0.0.1 with fixture inventory (no internet). It returned exit 0 and stop=duration. The board showed an active, an inactive and an offline/unknown product as intended.

## Windows / Python 3.12 dependency
- `websockets` is **not declared** in the repository.
- The code needs `websockets.asyncio.client.connect(..., proxy=None)`. The `proxy` parameter is absent in 14.2 (checked) and present in 15.0 and 17.4 (checked).
- With websockets < 15 the run fails closed with a TypeError: exit 2 and no stream data. Pinning `websockets==17.4` resolves this. 17.4 is the version used for the end-to-end run.
- Other requirements met: `asyncio.timeout` and fromisoformat with 'Z' need 3.11+, which 3.12 has.
- Execution on Windows itself is not verified.

## Recoverability of intermediate boards from raw data
- board.csv is replaced every 10 s, so only the final board persists.
- raw.jsonl keeps the inventory and every received frame, each stamped with its receive time.
- The intermediate boards are **exactly recoverable** if the publish timestamps printed to stdout are captured. Replaying raw frames through `dispatch`/`read` at those timestamps reproduced the final board exactly in the offline run.
- Without stdout, boards can still be recomputed from raw at any chosen boundaries, but not the exact published ones.
- The capture is therefore teed to a log in the invocation below.

## Acquisition blockers
None in the code. The single invocation condition is the websockets pin.

## Acceptable exploratory limitations
1. **Strict ordering checks may flag false gaps.** A match whose time is before the heartbeat time, or that arrives after a heartbeat already covering its id, is counted as a fault. The interval then becomes `active_partial` with trades blank. This fails conservatively, but the live rate of such flags is unknown.
2. **The tail may be unpublished.** Up to about 5 s at the end of the run may not be published. Those frames remain in raw.
3. **One connection, no reconnect.** A disconnect stops the run with exit 2.
4. **Live acceptance is unverified.** Whether the server accepts one subscription of all online USD products, and whether `matches`/`heartbeat` are available unauthenticated, has not been checked live. An error frame fails closed.
5. **Do not open board.csv during the run.** On Windows, a file lock (for example, Excel holding the file open) makes the atomic replace fail, which ends the run.
6. **move_pct is blank on thin products.** It is mostly blank for thinly traded products because it needs fresh trades at both boundaries.

## PowerShell 5.1 (from the Sentinel_EAR repository root)
```
git fetch origin codex/bb-002
git checkout --detach f096273274f39e62b06619a531d8dec50f3a2bc6
git rev-parse HEAD
py -3.12 -m pip install "websockets==17.4"
py -3.12 -m unittest -v bb002.test_stream
```
Expected:
- `git rev-parse HEAD` prints f096273274f39e62b06619a531d8dec50f3a2bc6.
- The tests end with `Ran 5 tests ... OK`.

Live acquisition only under a separate founder authorization (not granted by this return):
```
$out = "bb002_run_" + (Get-Date -Format "yyyyMMdd_HHmmss")
py -3.12 -m bb002.stream --out $out | Tee-Object -FilePath "$out.log"
"exit=$LASTEXITCODE"
```
Do not open `$out\board.csv` while the run is in progress.

## Holds
- No broker connectivity, account access, orders, live capital, automatic execution, deployment or runtime adoption.
- Tracks A and B are unchanged.
- Public data only; this return confers no trading authority.
