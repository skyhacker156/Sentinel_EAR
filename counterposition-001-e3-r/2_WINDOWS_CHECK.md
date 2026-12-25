# MARKET-COUNTERPOSITION-001-E3-R | Windows PowerShell 5.1 check

**Not authorized yet.** Block 2 installs packages, so it needs your separate go-ahead. No block here contacts Alpaca, asks for a
key or can start E3. Useful on either route. If you choose Version D, run Blocks 1 to 3 again on its final code, skipping `Setup`.

Use an ordinary **Windows PowerShell** window, not the ISE, and keep the same window. Stop at the first line that says `STOP`.

## Pins

| Item | Value |
|---|---|
| Code commit | `682bc4b17c46a7968530b82c29240b43174fe6ba` |
| Code identity | `454bd894d20f19978e0d2339f3974e2fc1978061c68f7986c73f29bf2f5faede` |
| Launcher | `3dd1e10cd1073cee9b6262b16fc9dc382dfd934ea8fb0532ba9dcc9fa46bf22a` |
| `SHA256SUMS` | `ff39f13be480b59a4ad4f37434f86066725405a9790233f88924f2f5b6a30bfd` |
| Python | 3.12, 64-bit |
| `numpy` 2.2.6, Windows wheel | `c1f9540be57940698ed329904db803cf7a402f3fc200bfe599334c9bd84a40b2` |
| `tzdata` 2026.6 | `0a10eec6e13ef16b627fabed9a5f2ba61a62b1c67f327305f4e7e412a70b4aec` |

## Block 0. Look only

```powershell
"PowerShell $($PSVersionTable.PSVersion)"
git --version
py -3.12 -c "import sys,struct; print(sys.version); print(struct.calcsize('P')*8, 'bit')"
"Free GB: $([math]::Round((Get-PSDrive C).Free / 1e9, 1))"
```

Expect PowerShell 5.1, Python 3.12, 64 bit and well over 2 GB free. If Python 3.12 is missing, stop and tell me.

## Block 1. Download and check. Contacts GitHub only

```powershell
$root = "$env:USERPROFILE\SentinelRuns"
$src  = "$root\cp001_c2"
$code = "$src\counterposition-001-e1-c2"
$commit = '682bc4b17c46a7968530b82c29240b43174fe6ba'
$ok = $true
New-Item -ItemType Directory -Force $root | Out-Null
if (Test-Path $src) { $ok = $false; 'STOP: folder cp001_c2 already exists' }
if ($ok) {
    git clone --quiet --no-checkout --depth 1 --branch claude/market-counterposition-001-e1-c2 https://github.com/skyhacker156/Sentinel_EAR.git "$src\git"
    if ("$(git -C "$src\git" rev-parse HEAD)" -ne $commit) { $ok = $false; 'STOP: wrong commit' }
}
if ($ok) {
    git -C "$src\git" archive --format=zip -o "$src\code.zip" $commit counterposition-001-e1-c2
    Expand-Archive "$src\code.zip" $src
    $sums = "$code\SHA256SUMS"
    if ((Get-FileHash -Algorithm SHA256 $sums).Hash -ne 'ff39f13be480b59a4ad4f37434f86066725405a9790233f88924f2f5b6a30bfd') { $ok = $false; 'STOP: SHA256SUMS differs' }
    if ((Get-FileHash -Algorithm SHA256 "$code\run_counterposition.ps1").Hash -ne '3dd1e10cd1073cee9b6262b16fc9dc382dfd934ea8fb0532ba9dcc9fa46bf22a') { $ok = $false; 'STOP: launcher differs' }
    foreach ($line in [IO.File]::ReadAllLines($sums)) {
        if ((Get-FileHash -Algorithm SHA256 "$code\$($line.Substring(66))").Hash -ne $line.Substring(0, 64)) { $ok = $false; "STOP: $($line.Substring(66)) differs" }
    }
}
if ($ok) { 'FILES OK' } else { 'DO NOT CONTINUE' }
```

Continue only on `FILES OK`.

## Block 2. Setup and SelfTest. Setup contacts PyPI once; SelfTest is offline

```powershell
$run = "$code\run_counterposition.ps1"
if ($ok) { powershell -ExecutionPolicy Bypass -File $run -Stage Setup; if ($LASTEXITCODE -ne 0) { $ok = $false; 'STOP: Setup failed' } }
if ($ok) { powershell -ExecutionPolicy Bypass -File $run -Stage SelfTest; if ($LASTEXITCODE -ne 0) { $ok = $false; 'STOP: SelfTest failed' } }
if (-not $ok) { 'DO NOT CONTINUE' }
```

Expect `SETUP OK`, then `SELFTEST OK` after a minute or two. Some `REFUSED:` lines inside the tests are normal.

## Block 3. Prove the live stage is locked. Offline

```powershell
$base = "$root\MARKET_COUNTERPOSITION_001"
$py   = "$base\venv\Scripts\python.exe"
& $py -I -B "$code\src\cp_main.py" preflight-E3
if ($LASTEXITCODE -eq 2 -and -not (Test-Path "$base\E3.lock")) { 'LOCKED, AS IT SHOULD BE' } else { 'STOP: unexpected result' }
```

Expect `REFUSED: E3 authorization record is missing or not plain ASCII KEY=VALUE`, then `LOCKED, AS IT SHOULD BE`.

## What I could and could not test

I rehearsed Blocks 1 to 4 and 6 to 8 in PowerShell 7 on Linux, with a local copy of the repository and a fake data source. Setup was left out
because it installs packages. Block 0, the paste rehearsal, Setup and Windows PowerShell 5.1 itself are untested. The syntax uses nothing
newer than 5.1.

## Return

Paste the full window text. It holds no keys or prices. **If anything fails, do not edit files or retry.** Send me the text and we
correct it through a new version.
