# Change ledger | 001-C to 001-C-C1

Base 22df4bd. Only the four blockers in Codex's HOLD 6f7552da. Venue, symbols, streams, metrics and architecture are unchanged.

| Blocker | Cause | Change | Where |
|---|---|---|---|
| **C1 Storage** | I used 1 GiB from my own assumption. The authorized figure is 250 MB | One constant, **250,000,000 bytes** (decimal, the smaller reading of "250 MB"). It feeds the grant text, the collector and the report. New observations stop 2,000,000 bytes early, so closing entries, the page, its temporary copy and both reports always fit. The three record files also have a hard stop 800,000 bytes below the limit. No file is rotated | `live.py`: constants, `Store`, `page`, `verify` |
| **C2 Authorization** | The PASS was checked for shape only. The used-once marker depended on raw bytes and the chosen folder | New `grant.py`. **PASS:** must be the current tip of Codex's branch on GitHub, build on this exact commit, change no reviewed file, and hold a PASS record matching commit, manifest, scope and limits. **Grant:** identified by its meaning, not its bytes; registered when issued; moved once from "issued" to "consumed" in a fixed account folder found through the operating system | `grant.py`, `live.py` `main`, `run_live.ps1` |
| **C3 Duration** | The clock was checked before a blocking receive, not after | Every observation passes one gate that reads the clock after any wait and refuses it at or past 3,600 s. Connection, receive and retry waits are cut to the time left. Nothing is sent on a connection that completes late. The end reason is `duration_expired` | `live.py`: `Session.put`, `left`, `listen`, `attempt` |
| **C4 Duplicates** | Only lower update IDs were caught | Same ID and content: `DUPLICATE`, not counted, no figure changes. Lower ID: `STALE`. Same ID, different content: `CONFLICTING`, quote discarded and check fails. Malformed: `INVALID`. All stay in the raw and normalized files | `live.py`: `State.book`, `use` |

## Side effects

- The hour now starts at the first record, so the last minute always closes exactly at the limit.
- The closing record may be written a moment after 3,600 s. It holds no market data, and no time after the limit is measured.
- After a disconnection, the same quote seen again is put back in force (`RESTORED`) but not counted as new. Otherwise a quiet market would look unquoted.
- The authorization questions moved from PowerShell to Python, where they can be tested. The launcher can no longer write a grant.
- The code folder must be clean: any extra, missing or changed file is refused at Authorize and Run.
- Old `FD-LIVE-BINANCEUS-001` grants are no longer readable.
- The 001-C authorization tests were replaced by stricter ones in `test_c1.py`. All other original tests remain.
