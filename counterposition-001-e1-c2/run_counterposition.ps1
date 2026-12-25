# MARKET-COUNTERPOSITION-001-E1-C2 founder-local launcher. Windows PowerShell 5.1. ASCII only.
# Usage:  powershell -ExecutionPolicy Bypass -File run_counterposition.ps1 -Stage Setup|SelfTest|Acquire|Evaluate
# Setup downloads two pinned packages from PyPI. SelfTest is offline. Acquire (E3) and Evaluate (E4) stay locked
# until the founder writes the matching authorization record, and each can start once.
# Compare THIS file's SHA-256 with the published value before using it.
param([Parameter(Mandatory = $true)][ValidateSet('Setup', 'SelfTest', 'Acquire', 'Evaluate')][string]$Stage)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$base = Join-Path (Join-Path $env:USERPROFILE 'SentinelRuns') 'MARKET_COUNTERPOSITION_001'
$venv = Join-Path $base 'venv'
$python = Join-Path (Join-Path $venv 'Scripts') 'python.exe'
$manifest = Join-Path $here 'FROZEN_CODE.sha256'
$manifestHash = '454bd894d20f19978e0d2339f3974e2fc1978061c68f7986c73f29bf2f5faede'

function Get-Sha([string]$Path) { return (Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash.ToLower() }
function Stop-Refused([string]$Why) { Write-Host "REFUSED: $Why"; exit 2 }

# 1. Code identity. The manifest hash is pinned here; every listed file is checked; nothing unlisted is tolerated.
if (-not (Test-Path -LiteralPath $manifest)) { Stop-Refused 'code manifest missing' }
if ((Get-Sha $manifest) -ne $manifestHash) { Stop-Refused 'code manifest does not match this launcher' }
$listed = @{}
foreach ($line in [IO.File]::ReadAllLines($manifest)) {
    $want = $line.Substring(0, 64)
    $name = $line.Substring(66)
    $listed[$name] = $true
    $path = Join-Path $here ($name.Replace('/', [string][IO.Path]::DirectorySeparatorChar))
    if (-not (Test-Path -LiteralPath $path)) { Stop-Refused "missing file $name" }
    if ((Get-Sha $path) -ne $want) { Stop-Refused "checksum mismatch for $name" }
}
foreach ($dir in 'src', 'vendor', 'data', 'tests') {
    foreach ($item in @(Get-ChildItem -LiteralPath (Join-Path $here $dir) -Force)) {
        if (-not $listed.ContainsKey("$dir/$($item.Name)")) { Stop-Refused "unlisted file $dir/$($item.Name)" }
    }
}
New-Item -ItemType Directory -Force -Path $base | Out-Null

# 2. Setup: a private environment holding only the pinned, hash-checked packages.
if ($Stage -eq 'Setup') {
    if (Test-Path -LiteralPath $venv) { Stop-Refused 'environment already exists' }
    $launcher = Get-Command py -ErrorAction SilentlyContinue
    if ($launcher) { & py -3.12 -m venv $venv } else { & python -m venv $venv }
    if ($LASTEXITCODE -ne 0) { Stop-Refused 'could not create a Python 3.12 environment' }
    $req = Join-Path (Join-Path $here 'data') 'requirements.txt'
    & $python -I -m pip install --disable-pip-version-check --no-deps --only-binary=:all: --require-hashes -r $req
    if ($LASTEXITCODE -ne 0) { Stop-Refused 'package installation failed; delete the venv folder before trying Setup again' }
}
if (-not (Test-Path -LiteralPath $python)) { Stop-Refused 'run -Stage Setup first' }
$main = Join-Path (Join-Path $here 'src') 'cp_main.py'

# 3. Identity, environment and offline tests, before anything can be consumed.
& $python -I -B $main identity
if ($LASTEXITCODE -ne 0) { Stop-Refused 'environment check failed' }
if ($Stage -eq 'Setup') { Write-Host 'SETUP OK'; exit 0 }
if ($Stage -eq 'Acquire') {
    & $python -I -B $main preflight-E3
    if ($LASTEXITCODE -ne 0) { exit 2 }
} elseif ($Stage -eq 'Evaluate') {
    & $python -I -B $main preflight-E4
    if ($LASTEXITCODE -ne 0) { exit 2 }
}
foreach ($t in @(@('vendor', 'test_probe.py'), @('tests', 'test_c2.py'), @('tests', 'test_c1.py'), @('tests', 'test_quick.py'))) {
    & $python -I -B (Join-Path (Join-Path $here $t[0]) $t[1])
    if ($LASTEXITCODE -ne 0) { Stop-Refused "offline tests failed: $($t[1])" }
}
if ($Stage -eq 'SelfTest') { Write-Host 'SELFTEST OK'; exit 0 }

# 4. The one evaluation. Offline; no credential is asked for.
if ($Stage -eq 'Evaluate') {
    & $python -I -B $main evaluate
    $code = $LASTEXITCODE
    $file = 'REPORT'
} else {
    # 5. The one acquisition. Keys live only in this process and its child, and are cleared on the way out.
    $id = Read-Host 'Alpaca API key ID' -AsSecureString
    $sec = Read-Host 'Alpaca API secret' -AsSecureString
    $b1 = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($id)
    $b2 = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec)
    try {
        $env:APCA_API_KEY_ID = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($b1)
        $env:APCA_API_SECRET_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($b2)
        & $python -I -B $main acquire
        $code = $LASTEXITCODE
    } finally {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($b1)
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($b2)
        Remove-Item Env:APCA_API_KEY_ID -ErrorAction SilentlyContinue
        Remove-Item Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue
        $id = $null
        $sec = $null
    }
    $file = 'INTEGRITY_SUMMARY'
}
if ($code -ne 2) {
    Write-Host "Folder: $base"
    Write-Host "Share ONLY $file.json and $file.sha256. Never share raw or REQUEST_LOG.jsonl."
}
exit $code
