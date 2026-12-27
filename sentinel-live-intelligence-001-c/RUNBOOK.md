# Runbook | One attended Binance.US observation session (C3)

Windows PowerShell 5.1. Read-only public data. No market account, keys, money or orders.
**Steps 3 and 4 cannot work until Codex publishes a PASS for this exact commit. The program checks GitHub itself.**

## 1. Get the files

Use the commit and manifest checksum from Claude's return.

```powershell
cd C:\Users\gosur\Sentinel_Live
git fetch origin claude/sentinel-live-intelligence-001-c-c3
git checkout --detach <CANDIDATE COMMIT>
cd sentinel-live-intelligence-001-c
(Get-FileHash SHA256SUMS -Algorithm SHA256).Hash.ToLower()
```

The last line must equal the published manifest checksum. If not, stop.

## 2. Offline check (about 2 to 3 minutes, safe now)

```powershell
powershell -ExecutionPolicy Bypass -File .\run_live.ps1 -Stage Check
py -3.12 -B .\test_launcher.py
```

Expected: `Ran 26 tests` and `Ran 48 tests`, both `OK`, then `CHECK OK. Nothing was sent to the network.` The second command should end with `Ran 6 tests` and `OK`.
It has not been run on Windows before, so a failure there is useful news and not an emergency.

## 3. Authorize one session (after the PASS)

```powershell
powershell -ExecutionPolicy Bypass -File .\run_live.ps1 -Stage Authorize
```

Paste the commit of Codex's PASS, then type `AUTHORIZE`. The grant lasts 8 hours and works once, for this exact code, on this PC and Windows account only.

## 4. Run (3,600 seconds)

Plug in the PC and turn off sleep.

```powershell
powershell -ExecutionPolicy Bypass -File .\run_live.ps1 -Stage Run
```

- A page opens in your browser and refreshes every 5 seconds. Keep the PowerShell window open.
- **Press Q in the PowerShell window to stop early.** Do not click inside that window: selecting text can pause the program.
- It stops at 3,600 seconds, replays the recording and prints a report.
- It also stops, without retrying, if the venue refuses, the feed drops a third time, 250,000,000 bytes would be exceeded, the clock looks wrong or the wrong streams are confirmed.

**Once a run starts, its grant is spent, even if the session fails.** For another session, repeat step 3.

## 5. Afterwards

Files are in `C:\Users\gosur\SentinelEvidence\LIVE001\<session time>`. Send back `report.md` or `report.json`. Keep `raw.jsonl` on your PC and out of Git.

```powershell
py -3.12 -B .\live.py verify "$env:USERPROFILE\SentinelEvidence\LIVE001\<session time>"
```

## Reading the result

| Message | Meaning |
|---|---|
| `system check PASS` | The recorder worked. **Not** a statement about trading |
| `system check FAIL` | See the lines marked NO. The recording is kept either way |
| `REFUSED` | Nothing started and nothing was sent to Binance.US |
| `duration_expired` | Normal end at the time limit |
| `storage_limit` | Stopped before exceeding 250,000,000 bytes |
| `http_403`, `http_451` | The venue declined your connection. Do not retry; tell me |
| `FEED LOST` | Disconnected. It tries again twice |
| `QUIET_BUT_ALIVE` | No market activity, but the server answered |

Other network contacts: Authorize and Run ask GitHub for the PASS. Run also asks `time.windows.com` for the time.
