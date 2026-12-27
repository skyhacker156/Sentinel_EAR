# Runbook | One attended Binance.US observation session

Windows PowerShell 5.1. Read-only public data. No account, keys, money or orders. **Do not run steps 3 and 4 until Codex has published a PASS.**

## 1. Get the files (about 2 minutes)

```powershell
cd C:\Users\gosur\Sentinel_EAR
git fetch origin +refs/heads/claude/sentinel-live-intelligence-001-c:refs/remotes/origin/claude/sentinel-live-intelligence-001-c
git worktree add --detach ..\Sentinel_Live origin/claude/sentinel-live-intelligence-001-c
cd ..\Sentinel_Live\sentinel-live-intelligence-001-c
(Get-FileHash SHA256SUMS -Algorithm SHA256).Hash.ToLower()
```

The last line must equal the manifest checksum in Claude's return. If not, stop.

If `Sentinel_Live` already exists, delete it first with `git worktree remove ..\Sentinel_Live` from the first folder.

## 2. Offline check (about 2 minutes, safe now)

```powershell
py -3.12 -m pip install "websockets==17.4"
powershell -ExecutionPolicy Bypass -File .\run_live.ps1 -Stage Check
```

Expected last lines: `Ran 27 tests`, `OK`, `CHECK OK. Nothing was sent to the network.` The install line needs the internet; the check does not.

## 3. Authorize one session (after verification)

```powershell
powershell -ExecutionPolicy Bypass -File .\run_live.ps1 -Stage Authorize
```

Enter the 40-character commit of the verification PASS, then type `AUTHORIZE`. The record lasts 8 hours, works once, and only for this exact code.

## 4. Run (60 minutes)

Plug in the PC and turn off sleep. Then:

```powershell
powershell -ExecutionPolicy Bypass -File .\run_live.ps1 -Stage Run
```

- A page opens in your browser and refreshes every 5 seconds. Keep the PowerShell window open.
- **Press Q in the PowerShell window to stop early.** Avoid clicking inside that window: selecting text can pause the program.
- It stops by itself after 60 minutes, then replays the recording and prints a report.

**It also stops at once if** the venue refuses the connection, the feed drops a third time, storage nears 1 GiB, the clock looks wrong, or the server confirms the wrong streams.
It will not retry. A new session needs a new authorization.

## 5. Afterwards

Files are in `C:\Users\gosur\SentinelEvidence\LIVE001\<session time>`. Send back `report.md` or `report.json`. Keep `raw.jsonl` on your PC and out of Git.

To check a session again later:

```powershell
py -3.12 -B .\live.py verify "$env:USERPROFILE\SentinelEvidence\LIVE001\<session time>"
```

## Reading the result

| Message | Meaning |
|---|---|
| `system check PASS` | The recorder worked. **Not** a statement about trading |
| `system check FAIL` | See the lines marked NO. The recording is kept either way |
| `REFUSED` | Nothing started and nothing was sent to Binance.US |
| `http_403`, `http_451` | The venue declined your connection. Do not retry; tell me |
| `FEED LOST` | Disconnected. It tries again twice |
| `QUIET_BUT_ALIVE` | No market activity, but the server answered. Normal on a thin market |

The Run stage also asks `time.windows.com` for the time, to measure your clock. That is its only other network contact.
