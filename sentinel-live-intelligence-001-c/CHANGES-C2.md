# Change ledger | 001-C-C1 to 001-C-C2

Base fe5367e. Corrects the one blocker in Codex's HOLD b6b61a15. C1's storage, authorization, late-frame and duplicate-quote code is unchanged.

| Change | Why | Where |
|---|---|---|
| **The clock is checked first when a receive times out** | Codex's finding: a receive that returned at 3,600.05 s was followed by a new ping. Now nothing further is sent or recorded, and the session goes straight to closing | `live.py`, `Session.listen` |
| **The library's own background pings are off** (`ping_interval=None`) | Found while tracing the rule. `websockets` sends its own ping every 20 s from a separate thread, which cannot see our limit. Our own check after 30 s of silence still detects a dead link | `live.py`, `dial` |
| **Silence unresolved at the end fails the system check** | In Codex's case the last 30.05 s were silent and never explained, yet the result was PASS because replay succeeded. The end reason stays `duration_expired`; the check now reads FAIL | `live.py`, `State.event` |
| Version label, and the PASS branch name now ends in `-c2-v` | A PASS must name this candidate. The old branch holds the C1 HOLD | `live.py`, `grant.py` |

Seven source lines changed or added in `live.py`, comments included, and one in `grant.py`. `run_live.ps1`, `test_live.py` and `test_launcher.py` are byte-identical to C1.

**What may still happen after 3,600 s:** closing the connection (at most 2 s for the library's close wait), automatic replies to the server's own pings until it closes, the closing record,
and the offline report. None is a new probe, subscription, connection or market-data write.
