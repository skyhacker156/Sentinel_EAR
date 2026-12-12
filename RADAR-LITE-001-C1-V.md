# RADAR-LITE-001-C1-V | PASS (offline delta)

Candidate 8a17108a306794afb36609d8ed311c9be515c875 against 5b6a99ffd8325dd515427472c47d1f670c0204d2. No material blocker in the four corrections. Activation NONE. All prior holds remain. No broker, live feed or order activity. Windows untested.

Python 3.12.16, 15/15 passed with ResourceWarning as error. Reproduce with `py -3.12 -W error::ResourceWarning -m unittest -q radar001.test_lite`.

- Exact grant, pin, scope and UTC window checked at startup. Interactive live required for reads. The earliest expiry remains enforced during operation. No ongoing file revocation monitor.
- After a simulated seven-second delay, one-second quotes passed, eleven-second quotes yielded zero plans and no position bid. Six-second Coinbase lag removed all five plans at publication.
- Inventory plus frames reached the reduced 100-byte cap exactly. Next byte refused. Expiry during a blocked fixture GET ended the wait and refused follow-up. The deadline is cooperative. Already-started I/O may complete, and synchronous discovery and socket setup/close can delay shutdown.
- At refresh 10, injected 1 then Q produced refresh, focus, refresh, STOP.

## Inactive founder templates

Only after separate founder approval, save each block alone as the named UTF-8 file outside the repository. Replace placeholders with approved ISO UTC timestamps ending in Z. Issue time must be no later than launch, expiry strictly later than launch and at most eight hours after issue. Both templates refused unchanged and passed with synthetic dates under a historical test clock. Never reuse the original templates.

### FD-RECON-STANDING.txt

```text
FD-RECON-STANDING
decision: AUTHORIZE
candidate_commit: 8a17108a306794afb36609d8ed311c9be515c875
scope: continuous Coinbase public WebSocket plus keyless Alpaca market quotes, founder-attended sessions only
limits: <= 240 min per run, 1 GiB raw, no credentials, no orders
issued_utc: <ISSUED_UTC>
expires_utc: <EXPIRES_UTC>
```

### FD-READ-STANDING.txt

```text
FD-READ-STANDING
decision: AUTHORIZE
candidate_commit: 8a17108a306794afb36609d8ed311c9be515c875
scope: GET-only Alpaca Paper /v2/account, /v2/positions, /v2/assets?asset_class=crypto during attended sessions
keys: shell environment only, never written; no order endpoints
issued_utc: <ISSUED_UTC>
expires_utc: <EXPIRES_UTC>
```
