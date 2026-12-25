# MARKET-COUNTERPOSITION-PILOT-001-B | Founder runbook

25 December 2026. **RUN ONCE, COMPLETE. See `RESULT_RECORD.md`. Do not run again.** Exploratory. Not Version D. Not evidence about P. HFX-001 STOP preserved.

**One attempt, at most ten requests.** SPY regular hours, 1 to 4, 7 to 11 and 14 December 2026. Returns are never calculated.

| Pin | SHA-256 |
|---|---|
| `pilot-001/SHA256SUMS` | `980d372f1bd10578154bd68a34a1c30d3e7e54d669b05b978f5182120cefdf80` |
| `run_pilot.ps1` | `3cf0130c6dfcee749d9656b5ee8b84f254af0a34877e848893a03047aabaf41c` |
| Code identity (`FROZEN_CODE.sha256`) | `12d5bbec0ef5b47f9e24aa5abbf732bd372a324ca5400277279d286d51dbf607` |

Frozen at commit `210bb46b228bc200f3357b0c5fa18cceca0dbc00`. Nothing is installed. It needs Python 3.12, 64-bit.

Use an ordinary **Windows PowerShell** window, not the ISE. Keep the same window for all three blocks.

## Block 1. Download, check and test. Contacts GitHub only

```powershell
$src  = "$env:USERPROFILE\SentinelRuns\pilot001_code"
$code = "$src\pilot-001"
$ok = $true
if (Test-Path $src) { $ok = $false; "STOP: $src already exists" }
if ($ok) {
    New-Item -ItemType Directory -Force $src | Out-Null
    git clone --quiet --no-checkout --depth 1 --branch claude/market-counterposition-pilot-001-b https://github.com/skyhacker156/Sentinel_EAR.git "$src\git"
    git -C "$src\git" archive --format=zip -o "$src\code.zip" HEAD pilot-001
    Expand-Archive "$src\code.zip" $src
    if ((Get-FileHash -Algorithm SHA256 "$code\SHA256SUMS").Hash -ne '980d372f1bd10578154bd68a34a1c30d3e7e54d669b05b978f5182120cefdf80') { $ok = $false; 'STOP: SHA256SUMS differs' }
    if ((Get-FileHash -Algorithm SHA256 "$code\run_pilot.ps1").Hash -ne '3cf0130c6dfcee749d9656b5ee8b84f254af0a34877e848893a03047aabaf41c') { $ok = $false; 'STOP: launcher differs' }
}
if ($ok) { powershell -ExecutionPolicy Bypass -File "$code\run_pilot.ps1" -Stage Check; if ($LASTEXITCODE -ne 0) { $ok = $false } }
if ($ok) { 'READY FOR BLOCK 2' } else { 'STOP: do not continue' }
```

Continue only on `READY FOR BLOCK 2`.

## Block 2. Paste rehearsal. Nothing is sent or stored

```powershell
$t = Read-Host 'Paste key ID, then Enter' -AsSecureString; "$($t.Length) characters"; $t = $null
$t = Read-Host 'Paste secret, then Enter' -AsSecureString; "$($t.Length) characters"; $t = $null
```

Each count must equal that key's real length. If it shows 1, paste with right-click instead of Ctrl+V. Also confirm in Alpaca's dashboard that
the key is active. **A wrong key gets refused, and that spends the only attempt.**

## Block 3. The one run

```powershell
if ($ok) { $ok = $false; powershell -ExecutionPolicy Bypass -File "$code\run_pilot.ps1" -Stage Run; "exit code: $LASTEXITCODE" } else { 'STOP: Block 1 did not pass in this window, or Block 3 was already used' }
```

It repeats the tests, then asks for the key ID and the secret, both hidden. If a paste looks wrong **before** you press Enter on the secret,
press Ctrl+C: nothing has been sent and nothing is spent.

| Exit code | Meaning | Next |
|---|---|---|
| 0 | Finished | Send me the window text |
| 10 | Stopped. The attempt is spent | Send me the text. No rerun |
| 2 | Refused. Nothing was sent | Send me the text |
| Anything else | Unknown | Do not rerun. Send me the text |

## Afterwards

- **Send only the window text.** It holds counts, sizes, times and hashes. The same content is in `PILOT_SUMMARY.json`.
- **Do not open `SentinelRuns\PILOT_001_EXPLORATORY\raw`** or chart SPY for these dates. Those prices are the concealed outcome.
- Keep that folder as it is. A later, separately authorized step may use it.

## How to read it

Planning values were about 13 breakouts and 5.2 failures a session, so about 130 and 52 in all. They come from a random walk, so real
counts may differ. **No count triggers a change to Version D.** A stop here does not mark E0, E3 or E4 as failed, but E3 should wait until
the cause is known.
