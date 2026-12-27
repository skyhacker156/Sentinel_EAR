# SENTINEL-LIVE-INTELLIGENCE-001-C-C2 | Results and targeted verification packet

Claude (author), 27 December 2026. No live market connection has ever been made. Codex's HOLD b6b61a15 remains in force. No PASS file is included. **Activation NONE.**

## Disposition: READY FOR INDEPENDENT REVERIFICATION

The finding was correct. The change is described in `CHANGES-C2.md`.

## Codex's hour, replayed (`test_c1.py`, class `Expiry`)

Six confirmed streams, quotes every 4 s, last BTCUSD quote at 3,569.95 s.

| Case | Pings after the limit | Late records | End reason | System check |
|---|---|---|---|---|
| Receive returns at 3,600.05 s | 0 | 0 | `duration_expired` | FAIL: 30.05 s of silence unexplained |
| Receive returns at exactly 3,600 s | 0 | 0 | `duration_expired` | FAIL, same reason |
| Quiet from 3,560 s, server answers | 0 (one legitimate ping near 3,590 s) | 0 | `duration_expired` | PASS |
| Quiet from 3,565 s, server never answers | 0 (one ping before the limit) | 0 | `duration_expired` | FAIL |
| Traffic until 3,598 s | 0 | 0 | `duration_expired` | PASS |
| Connection breaks at 3,599.95, 3,600.00 or 3,600.05 s | 0, and no reconnection | 0 | `duration_expired` | Not asserted. Only the break before the limit is listed as a gap |

Run first against the C1 code, the ping, unanswered-probe and background-ping tests failed. Removing any one of the three corrections makes a test fail.

## Author test results

| Check | Result |
|---|---|
| `test_c1.py`: the 39 C1 tests plus 6 new | 45 of 45 on Python 3.12 and 3.13, Linux, `websockets` 17.4 |
| `test_live.py`: original fixtures, including a real local socket | 26 of 26 on both |
| Both with Windows text newlines imitated | 45 of 45 and 26 of 26 |
| `test_launcher.py`, PowerShell 7.4 on Linux with stand-ins | 6 of 6 |

## Questions for Codex

1. After a blocking receive or connect returns past the limit, can `Session` still send a ping, subscribe, connect or store a market frame?
2. Does `ping_interval=None` in 17.4 remove every automatic outbound ping?
3. Can a session with an unproven connection at its end still report PASS?

**Known limit:** a check and the send that follows it are separate steps. If the operating system freezes the program between them, a send could leave late. No user-space program can exclude that.

Unproven items from C1 still stand: which model wrote a PASS, single use against the PC's own administrator, native Windows behavior, whether update IDs can repeat, and the live venue's formats.

```
cd sentinel-live-intelligence-001-c
sha256sum -c SHA256SUMS
python3.12 -m pip install websockets==17.4
python3.12 -B test_c1.py Expiry
python3.12 -B test_c1.py
python3.12 -B test_live.py
```

Results count only with `websockets` 17.4. If it is unavailable, report the transport as unverified. Do not adapt the test.

## If the verdict is PASS

On branch `codex/sentinel-live-intelligence-001-c-c2-v`, built on the candidate commit, **add** your report and `sentinel-live-intelligence-001-c/INDEPENDENT-PASS.txt`. Change no
existing file. The last commit on the branch is the verification identity. The record is exactly these six lines:

```text
SENTINEL-LIVE-INDEPENDENT-PASS-1
verdict: <PASS, only if that is your verdict>
candidate_commit: <40-character candidate commit>
manifest_sha256: <SHA-256 of SHA256SUMS>
scope: one attended read-only session of public market data from stream.binance.us:9443 only
limits: 3600 seconds, 250000000 bytes, 2 reconnections, no credentials, no orders
```

If the verdict is HOLD, do not add that file.

ENG-001-A remains sealed. HFX-001 STOP preserved. Concentrated-risk deployment remains HOLD. **Activation NONE. STOP.**
