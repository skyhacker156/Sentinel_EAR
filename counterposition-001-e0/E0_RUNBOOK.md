# MARKET-COUNTERPOSITION-001-E0 | Runbook and fixed classification

Sentinel Labs / Subutai · Claude · 24 December 2026. **Status: AUTHORIZED, NOT YET RUN.** No result exists.

Activation is limited to E0. Claude cannot run it: the credentials are founder-local.

## Authority and pins

| Item | Pin |
|---|---|
| Founder authorization | MARKET-COUNTERPOSITION-001-E0 dispatch, 24 December 2026, chat-relayed |
| Version C | `ed4205912b1648d210592dfec0148f30b6018beb` |
| Independent design PASS | `9d2ec441aa336d049d0cd1549dc4dabd6eb0c958` |
| Probe code (MARKET-014-A-C2), unmodified | `61b10d1d01a858899d53551e76b10ea83c9e7da2` |
| Probe PASS | `0d3f115176271af79682ab013760111dd8ea9067` |
| `probe.py` | `cf6e9e23737f6ad982dd4adb1abdad67b9444c8e1f15b68b25f53829d7bcb53c` |
| `test_probe.py` | `669cce2b850f46c0d4ab1a32e6085f89fbde1cd9b75dd0f3b03164bd507dfa87` |
| `run_market014.ps1` | `fde09e775bc2fc0d84743db3ec37c346ef3289efe8da9ade41a88725ff834d7b` |

## Checked today, offline

- All three hashes match the pinned commit. The probe's 23 offline tests pass.
- **Strict 403 holds in the code.** With fake responses, a 403 at request 1, 2, 3 or 7 stopped the probe at exactly that
  request. A 403 on bars prevents any quote request.
- The ceiling is 4 + 40 = 44 requests. The host is fixed to `data.alpaca.markets`, read-only, SIP only, with redirects
  refused. No order or account address exists in the code.
- Blocks A and B were tested in PowerShell 7 on Linux with the live step stubbed. They refuse an altered file, a failed
  download, a second use of Block B, and any repeat after a run. **Windows PowerShell 5.1 itself is untested.**

## Founder steps

Use an ordinary Windows PowerShell window, **not the ISE**, and the same window throughout. Do not redirect output.

**Step 1. Paste rehearsal. No network, nothing stored.** Alpaca answers a wrong key with a 403, and a 403 ends E0.

```powershell
$t = Read-Host 'Paste key ID, then Enter' -AsSecureString; "$($t.Length) characters"; $t = $null
$t = Read-Host 'Paste secret, then Enter' -AsSecureString; "$($t.Length) characters"; $t = $null
```

Each count must equal the real length of that key. If it shows 1, the paste failed: use right-click instead of Ctrl+V.
Confirm first in Alpaca's dashboard that the key is active. A paper-account reset kills old keys.

**Step 2. Block A: download and check.** Contacts GitHub only.

```powershell
$root = "$env:USERPROFILE\SentinelRuns"
$src  = "$root\market014c2_e0"
$ok   = $true
New-Item -ItemType Directory -Force $root | Out-Null
if (@(Get-ChildItem $root -Directory -Filter 'MARKET014A_*').Count -gt 0) { $ok = $false; 'STOP: an earlier probe run already exists' }
if (-not (Test-Path $src)) { git clone https://github.com/skyhacker156/Sentinel_EAR.git $src }
git -C $src checkout --detach 61b10d1d01a858899d53551e76b10ea83c9e7da2
$want = @{ 'probe.py' = 'cf6e9e23737f6ad982dd4adb1abdad67b9444c8e1f15b68b25f53829d7bcb53c'; 'test_probe.py' = '669cce2b850f46c0d4ab1a32e6085f89fbde1cd9b75dd0f3b03164bd507dfa87'; 'run_market014.ps1' = 'fde09e775bc2fc0d84743db3ec37c346ef3289efe8da9ade41a88725ff834d7b' }
foreach ($f in $want.Keys) { $h = "$((Get-FileHash -Algorithm SHA256 "$src\market014\$f").Hash)"; if ($h -ne $want[$f]) { $ok = $false; "MISMATCH: $f" } }
python --version
python -I "$src\market014\test_probe.py"
if ($LASTEXITCODE -ne 0) { $ok = $false; 'STOP: offline tests failed' }
if ($ok) { 'READY FOR BLOCK B' } else { 'DO NOT RUN BLOCK B' }
```

Continue only on `READY FOR BLOCK B`. Two `REFUSED:` lines from the tests are normal.

**Step 3. Block B: the one live run.** It asks for the key ID, then the secret, both hidden.

```powershell
if ($ok) { $ok = $false; powershell -ExecutionPolicy Bypass -File "$src\market014\run_market014.ps1"; "exit code: $LASTEXITCODE" } else { 'STOP: Block A did not pass in this window, or Block B was already used' }
```

If a paste looks wrong **before** you press Enter on the secret, press Ctrl+C. Nothing has been sent.

**Step 4. Return** only `SANITIZED_SUMMARY.json` and `SANITIZED_SUMMARY.sha256`, plus the exit code. Never share the
`raw` folder or any key.

## Classification, fixed before the result

| Result | Condition | Disposition |
|---|---|---|
| **PASS** | Exit code 0; the summary matches its SHA-256; version `MARKET-014-A probe v1-C2`; feed `sip`; SPY and QQQ; 2026-12-15; at most 4 bar and 40 quote requests; every category `OK`; and **all seven verdicts `PASS`** | Data access shown for these samples. **Authorizes nothing further** |
| **FAILED** | At least one request may have been sent and anything above is not met. This includes `FAIL`, `PARTIAL`, `NOT_RUN`, any 403 or 401, a network error, a rate limit, a redirect, a crash, or a missing or altered summary | Stopping rule A2: **NO CONCLUSION, data inaccessible.** No retry |
| **NOT STARTED** | Block A did not pass, Ctrl+C before the secret was entered, or exit code 2. No request was sent | Stop and report. **Author reading:** the attempt is unused. The founder rules before any new start |

The seven verdicts: `ENTITLEMENT_BARS`, `ENTITLEMENT_QUOTES`, `FEED_IDENTITY_SIP`, `QUOTES_COMPLETE_WITHIN_CAP`,
`PAGINATION`, `TIMESTAMP_INTEGRITY`, `COVERAGE_BARS`.

## What a PASS would not show

- That the full 2016 to 2026 history is available. The probe covers one day.
- That integrity check I6 will pass. That needs bars on every required session.
- Anything about proposition P, a trading edge or feasibility.

Terminal disposition: **pending the founder's run.** All other activation NONE.
