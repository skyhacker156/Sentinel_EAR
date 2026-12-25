# PILOT-001 founder-local launcher. EXPLORATORY. NOT VERSION D. Windows PowerShell 5.1. ASCII only. Installs nothing.
# Usage: powershell -ExecutionPolicy Bypass -File run_pilot.ps1 -Stage Check|Run
# Check is offline. Run makes at most ten requests, once. Compare this file's SHA-256 with the published value first.
param([Parameter(Mandatory = $true)][ValidateSet('Check', 'Run')][string]$Stage)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$manifest = Join-Path $here 'FROZEN_CODE.sha256'
$manifestHash = '12d5bbec0ef5b47f9e24aa5abbf732bd372a324ca5400277279d286d51dbf607'
function Stop-Refused([string]$Why) { Write-Host "REFUSED: $Why"; exit 2 }
function Get-Sha([string]$Path) { return (Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash.ToLower() }

if (-not (Test-Path -LiteralPath $manifest)) { Stop-Refused 'code manifest missing' }
if ((Get-Sha $manifest) -ne $manifestHash) { Stop-Refused 'code manifest does not match this launcher' }
foreach ($line in [IO.File]::ReadAllLines($manifest)) {
    $name = $line.Substring(66)
    $path = Join-Path $here ($name.Replace('/', [string][IO.Path]::DirectorySeparatorChar))
    if (-not (Test-Path -LiteralPath $path)) { Stop-Refused "missing file $name" }
    if ((Get-Sha $path) -ne $line.Substring(0, 64)) { Stop-Refused "checksum mismatch for $name" }
}

# Python 3.12, through the py launcher if it is there. pilot.py itself refuses any other version.
$exe = 'python'
$pre = @()
if (Get-Command py -ErrorAction SilentlyContinue) { $exe = 'py'; $pre = @('-3.12') }
$pilot = Join-Path $here 'pilot.py'
& $exe @pre -I -B $pilot preflight
if ($LASTEXITCODE -ne 0) { Stop-Refused 'preflight failed' }
& $exe @pre -I -B (Join-Path $here 'test_pilot.py')
if ($LASTEXITCODE -ne 0) { Stop-Refused 'offline tests failed' }
if ($Stage -eq 'Check') { Write-Host 'CHECK OK'; exit 0 }

$id = Read-Host 'Alpaca API key ID' -AsSecureString
$sec = Read-Host 'Alpaca API secret' -AsSecureString
$b1 = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($id)
$b2 = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec)
$code = 3
try {
    $env:APCA_API_KEY_ID = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($b1)
    $env:APCA_API_SECRET_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($b2)
    & $exe @pre -I -B $pilot run
    $code = $LASTEXITCODE
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($b1)
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($b2)
    Remove-Item Env:APCA_API_KEY_ID -ErrorAction SilentlyContinue
    Remove-Item Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue
}
exit $code
