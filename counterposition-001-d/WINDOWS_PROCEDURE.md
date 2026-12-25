# MARKET-COUNTERPOSITION-001-D | Windows PowerShell 5.1 procedure

**Not authorized yet.** `Setup` downloads two pinned packages from PyPI, so it needs your go-ahead. Nothing here contacts Alpaca or asks for a
key. This replaces `2_WINDOWS_CHECK.md` in the E3-R packet.

| Pass | Code | When | Purpose |
|---|---|---|---|
| **1. Rehearsal** | Present code, `682bc4b1` | As soon as you authorize it | Finds Windows problems while Version D is being checked |
| **2. Final** | Version D code | After its Codex PASS | The one that counts for E3 |

**Why pass 1 ends by deleting the code:** that copy would request data up to November 2026 if it were ever unlocked. It is locked, but it
should not stay on the machine.

Use an ordinary **Windows PowerShell** window, not the ISE, and one window throughout. Stop at any line that says `STOP`.

## Block 0. Look only

```powershell
"PowerShell $($PSVersionTable.PSVersion)"
git --version
py -3.12 -c "import sys,struct; print(sys.version); print(struct.calcsize('P')*8, 'bit')"
"Free GB: $([math]::Round((Get-PSDrive C).Free / 1e9, 1))"
```

Expect PowerShell 5.1, Python 3.12, 64 bit and well over 2 GB free. If Python 3.12 is missing, stop and tell me.

## Block 1. Pins for this pass

```powershell
$branch  = 'claude/market-counterposition-001-e1-c2'
$commit  = '682bc4b17c46a7968530b82c29240b43174fe6ba'
$folder  = 'counterposition-001-e1-c2'
$sumsHash   = 'ff39f13be480b59a4ad4f37434f86066725405a9790233f88924f2f5b6a30bfd'
$launchHash = '3dd1e10cd1073cee9b6262b16fc9dc382dfd934ea8fb0532ba9dcc9fa46bf22a'
$src     = "$env:USERPROFILE\SentinelRuns\cp001_rehearsal"
```

These are pass 1's values. For pass 2, I will issue this block again with Version D's pins and the folder `cp001_d`.

## Block 2. Download and check. Contacts GitHub only

```powershell
$code = "$src\$folder"
$base = "$env:USERPROFILE\SentinelRuns\MARKET_COUNTERPOSITION_001"
$ok = $true
if (Test-Path $src) { $ok = $false; "STOP: $src already exists" }
if ($ok) {
    New-Item -ItemType Directory -Force $src | Out-Null
    git clone --quiet --no-checkout --depth 1 --branch $branch https://github.com/skyhacker156/Sentinel_EAR.git "$src\git"
    if ("$(git -C "$src\git" rev-parse HEAD)" -ne $commit) { $ok = $false; 'STOP: wrong commit' }
}
if ($ok) {
    git -C "$src\git" archive --format=zip -o "$src\code.zip" $commit $folder
    Expand-Archive "$src\code.zip" $src
    if ((Get-FileHash -Algorithm SHA256 "$code\SHA256SUMS").Hash -ne $sumsHash) { $ok = $false; 'STOP: SHA256SUMS differs' }
    if ((Get-FileHash -Algorithm SHA256 "$code\run_counterposition.ps1").Hash -ne $launchHash) { $ok = $false; 'STOP: launcher differs' }
    foreach ($line in [IO.File]::ReadAllLines("$code\SHA256SUMS")) {
        if ((Get-FileHash -Algorithm SHA256 "$code\$($line.Substring(66))").Hash -ne $line.Substring(0, 64)) { $ok = $false; "STOP: $($line.Substring(66)) differs" }
    }
}
if ($ok) { 'FILES OK' } else { 'DO NOT CONTINUE' }
```

Continue only on `FILES OK`.

## Block 3. Setup once, then the offline SelfTest

```powershell
$run = "$code\run_counterposition.ps1"
if ($ok -and -not (Test-Path "$base\venv")) { powershell -ExecutionPolicy Bypass -File $run -Stage Setup; if ($LASTEXITCODE -ne 0) { $ok = $false; 'STOP: Setup failed' } }
if ($ok) { powershell -ExecutionPolicy Bypass -File $run -Stage SelfTest; if ($LASTEXITCODE -ne 0) { $ok = $false; 'STOP: SelfTest failed' } }
if (-not $ok) { 'DO NOT CONTINUE' }
```

Pass 1 prints `SETUP OK` and then `SELFTEST OK`. Pass 2 finds the packages already there and only runs the SelfTest. It takes a minute
or two. Some `REFUSED:` lines during the tests are normal.

| Package | Windows wheel SHA-256 |
|---|---|
| `numpy` 2.2.6 | `c1f9540be57940698ed329904db803cf7a402f3fc200bfe599334c9bd84a40b2` |
| `tzdata` 2026.6 | `0a10eec6e13ef16b627fabed9a5f2ba61a62b1c67f327305f4e7e412a70b4aec` |

## Block 4. Prove the live stage is locked. Offline

```powershell
if ($ok) {
    & "$base\venv\Scripts\python.exe" -I -B "$code\src\cp_main.py" preflight-E3
    if ($LASTEXITCODE -eq 2 -and -not (Test-Path "$base\E3.lock") -and -not (Test-Path "$base\E3_AUTHORIZATION.txt")) { 'LOCKED, AS IT SHOULD BE' } else { 'STOP: unexpected result' }
} else { 'STOP: an earlier block failed' }
```

Expect one `REFUSED:` line about the missing authorization record, then `LOCKED, AS IT SHOULD BE`.

## Block 5. Pass 1 only: remove the old code

```powershell
Remove-Item -Recurse -Force "$env:USERPROFILE\SentinelRuns\cp001_rehearsal"
if (Test-Path "$env:USERPROFILE\SentinelRuns\cp001_rehearsal") { 'STOP: delete the cp001_rehearsal folder by hand' } else { 'VERSION C CODE REMOVED' }
```

Expect `VERSION C CODE REMOVED`. The package environment stays for pass 2.

## Return

Paste the whole window text. It holds no keys or prices. If anything fails, do not edit files or retry. Send me the text.

## Tested so far

Blocks 1 to 5 were rehearsed in PowerShell 7 on Linux against a local copy of the repository, including a repeated run, a wrong hash and an
earlier failure. `Setup` was skipped because it installs packages. Block 0 and Windows PowerShell 5.1 itself are untested.
