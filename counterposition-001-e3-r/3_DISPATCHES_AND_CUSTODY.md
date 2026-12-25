# MARKET-COUNTERPOSITION-001-E3-R | Dispatches, E3 steps and digest custody

**Drafts only.** None is in force until you send it. Codex should check anything marked "after PASS".

## 1. Founder ruling on ENG-001-A

Commit the ruling to Git first. E3 will not start without its commit hash.

**Route B (recommended)**

> ENG-001-A: the sealed holdout, 2 January 2025 to 30 November 2026, stays sealed for all ten ETFs. SPY's 2016 to 2024 sessions,
> including the 2024 validation partition, may be used once by MARKET-COUNTERPOSITION-001 Version D. No result has been seen.

**Route A**

> ENG-001-A: SPY's 475 sessions from 2 January 2025 to 30 November 2026, and its 2024 validation partition, are released once, to
> MARKET-COUNTERPOSITION-001 Version C only. The other nine ETFs stay sealed. The raw files may not be opened by any other study. No
> result has been seen. SPY's holdout is recorded as spent for breakout and reversal rules.

## 2. Version D dispatch (Route B only)

> SUBUTAI: MARKET-COUNTERPOSITION-001-D. Prepare Version D from Version C (`ed4205912b1648d210592dfec0148f30b6018beb`), changing only
> what follows from a sample end of 31 December 2024. Then make the matching change to `682bc4b17c46a7968530b82c29240b43174fe6ba`.
> Record ENG-001-A ruling [commit]. Synthetic tests only. No market requests. STOP for Codex delta verification.

| Item | Version C | Version D |
|---|---|---|
| Last session | 2026-11-30 | 2024-12-31 |
| Required sessions | 2,721 | 2,246 |
| First half ends | 2021-06-15 | 2020-07-01 |
| Monthly intervals | 131 | 108 |
| Request ceiling (three a month) | 393 | 324 |
| Early closes excluded | 22 | 18 |
| Everything else, including the 3,000-failure floor, t ≥ 2.24, costs, seed and precedence | As frozen | Unchanged |

Version C's packet and code stay as they are. Version D replaces C for execution, and C is never run.

## 3. E3 dispatch

> SUBUTAI: MARKET-COUNTERPOSITION-001-E3. I authorize **one** founder-local acquisition of SPY one-minute SIP bars under the
> version and code pinned below. Request ceiling [393 or 324]. Any 403 or other failure ends it. No retry, no second acquisition,
> no paid plan, no IEX. No evaluation: E4 needs a separate dispatch. ENG-001-A ruling: [commit]. Windows check: PASS on [date].
> HFX-001 STOP preserved. No trading or expenditure. All other activation NONE.

| Pin | Route A | Route B |
|---|---|---|
| Protocol | `ed4205912b1648d210592dfec0148f30b6018beb` | Version D, after PASS |
| Code | `682bc4b17c46a7968530b82c29240b43174fe6ba` | New commit, after PASS |
| Code identity | `454bd894d20f19978e0d2339f3974e2fc1978061c68f7986c73f29bf2f5faede` | New, after PASS |
| E2 PASS | `7a19b3ff6b608603c3618420252ceb88d7bf7935` | New delta PASS |

**Send it only when all of these are true:** the ruling is in Git, Codex has passed the exact code, and the Windows check passed on
that same code.

## 4. E3 steps on your machine

Before starting: laptop on power, sleep turned off, stable connection, no VPN change. Confirm in Alpaca's dashboard that the key is
active. The values below are Route A's. For Route B, I will reissue them with Version D's pins. Use the window from the Windows check.

**Block 4. Write the record and run preflight. Offline**

```powershell
$ruling = 'PASTE_40_CHARACTER_RULING_COMMIT'
$e2     = '7a19b3ff6b608603c3618420252ceb88d7bf7935'
$id     = '454bd894d20f19978e0d2339f3974e2fc1978061c68f7986c73f29bf2f5faede'
@("STAGE=E3", "CODE_SHA256=$id", "E2_PASS_COMMIT=$e2", "FOUNDER_DISPATCH=MARKET-COUNTERPOSITION-001-E3", "ENG_HOLDOUT_ADJUDICATION_COMMIT=$ruling") | Set-Content -Encoding ASCII "$base\E3_AUTHORIZATION.txt"
& $py -I -B "$code\src\cp_main.py" preflight-E3
if ($LASTEXITCODE -eq 0) { 'READY FOR BLOCK 6' } else { 'STOP: do not run Block 6' }
```

**Block 5. Paste rehearsal. Nothing is sent or stored**

```powershell
$t = Read-Host 'Paste key ID, then Enter' -AsSecureString; "$($t.Length) characters"; $t = $null
$t = Read-Host 'Paste secret, then Enter' -AsSecureString; "$($t.Length) characters"; $t = $null
```

Each count must match the real length. If it shows 1, use right-click to paste. **A wrong but well-formed key gets refused by Alpaca,
and that spends the only acquisition.**

**Block 6. The one acquisition**

```powershell
powershell -ExecutionPolicy Bypass -File "$code\run_counterposition.ps1" -Stage Acquire
"exit code: $LASTEXITCODE"
```

It repeats the offline tests, then asks for the key ID and the secret. Expect some minutes of download. Do not close the window.

| Exit code | Meaning | Next |
|---|---|---|
| 0 | Integrity PASS | Block 7 |
| 10 | A3, NO CONCLUSION. Final | Block 7, then the study is recorded as closed |
| 11 | A4, VOID. Final | Block 7, then report it |
| 2 | Refused. Nothing was sent | Send me the text. Do not change files |
| Anything else, or the window closed | Unknown | **Do not run it again.** If `E3.lock` exists, the acquisition is spent |

## 5. Digest custody, straight after E3

**Block 7. Record the digests and copy the summary out of the run folder**

```powershell
$rec = "$env:USERPROFILE\SentinelRecords\CP001_E3"
if (Test-Path $rec) { 'STOP: a custody record already exists' } else {
    New-Item -ItemType Directory -Force $rec | Out-Null
    Copy-Item "$base\INTEGRITY_SUMMARY.json", "$base\INTEGRITY_SUMMARY.sha256" $rec
    $s = (Get-FileHash -Algorithm SHA256 "$rec\INTEGRITY_SUMMARY.json").Hash.ToLower()
    $l = (Get-FileHash -Algorithm SHA256 "$base\REQUEST_LOG.jsonl").Hash.ToLower()
    $j = Get-Content -Raw "$rec\INTEGRITY_SUMMARY.json" | ConvertFrom-Json
    "SUMMARY_SHA256=$s"
    "LOG_SHA256=$l"
    "ENDED=$($j.ended)  INTEGRITY=$($j.integrity.overall)  REQUESTS=$($j.integrity.counts.requests)"
    if ($l -eq $j.custody.request_log_sha256) { 'LOG MATCHES SUMMARY' } else { 'STOP: log does not match summary' }
}
```

Then, in this order:

1. **You** send me the printed text and **attach** `INTEGRITY_SUMMARY.json` and `INTEGRITY_SUMMARY.sha256`. Attach them rather than pasting, because
   pasting can change line endings and so the hash. Never send `raw` or `REQUEST_LOG.jsonl`.
2. **Claude** commits both files unchanged with your printed digests, on a new branch. That commit is the custody record.
3. **Codex** hashes the committed summary, compares it with your printed value and the `.sha256` file, checks that the log digest
   inside it equals your printed one, and commits its own finding.
4. **Nobody opens** the run folder until E4. It holds no result, only prices.

The three sources are your screen, Claude's commit and Codex's check. The raw log stays with you, so nobody else can recompute its
digest. They can only confirm that both copies of it agree.

## 6. Before E4 (needs its own dispatch)

**Block 8. Compare the disk with Git. Type the values from the Git record, never from the run folder**

```powershell
$s = 'PASTE_SUMMARY_SHA256_FROM_THE_GIT_RECORD'
$l = 'PASTE_LOG_SHA256_FROM_THE_GIT_RECORD'
$a = (Get-FileHash -Algorithm SHA256 "$base\INTEGRITY_SUMMARY.json").Hash.ToLower() -eq $s
$b = (Get-FileHash -Algorithm SHA256 "$base\REQUEST_LOG.jsonl").Hash.ToLower() -eq $l
if ($a -and $b) { 'CUSTODY INTACT' } else { 'STOP: changed since the record was made. Report it. Do not start E4' }
```

Only on `CUSTODY INTACT` does the E4 record get written. It has the same five lines as Block 4, with `STAGE=E4` and the E4 dispatch
name, plus `INTEGRITY_SHA256=` set to the summary digest from Git.
