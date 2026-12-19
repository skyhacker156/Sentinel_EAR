# AR-MINI-002 launcher (Windows PowerShell 5.1). Synthetic only; no network after venv setup.
#   .\run_ar2.ps1 -Mode cal
#   .\run_ar2.ps1 -Mode e1 -Seal <path\AR2_CAL_SEAL.json> -SealSha256 <digest committed to Git>
param([Parameter(Mandatory=$true)][ValidateSet('cal','e1')][string]$Mode, [string]$Seal, [string]$SealSha256)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$expected = @{ 'ar2.py' = '549d239c4d9f26b99aa265b4fb096c33916d9d89e296b2fa98c91ccfd6680375'; 'test_ar2.py' = '70ef1e611e44c462a1c1642f1f2a6aae1571c4756b55400a0b4aeafdb5f2faf2'; 'requirements.txt' = '22816e91e5e743dbf5adf9737bf649c463fb03fcada3f5a905ebeb248585505b' }
foreach ($f in $expected.Keys) {
    $h = (Get-FileHash -Algorithm SHA256 (Join-Path $here $f)).Hash.ToLower()
    if ($h -ne $expected[$f]) { Write-Host "REFUSED: checksum mismatch for $f"; exit 2 } }
$py = Join-Path $here '.venv\Scripts\python.exe'
if (-not (Test-Path $py)) {
    & py -3.13 -m venv (Join-Path $here '.venv')
    if ($LASTEXITCODE -ne 0) { Write-Host 'REFUSED: Python 3.13 (py -3.13) not available'; exit 2 }
    & $py -m pip install --quiet -r (Join-Path $here 'requirements.txt') }
$pv = & $py -c "import sys;print('%d.%d' % sys.version_info[:2])"
if ($pv -ne '3.13') { Write-Host "REFUSED: Python $pv"; exit 2 }
$nv = & $py -c "import numpy;print(numpy.__version__)"
if ($nv -ne '2.5.3') { Write-Host "REFUSED: numpy $nv"; exit 2 }
& $py -I (Join-Path $here 'test_ar2.py')
if ($LASTEXITCODE -ne 0) { Write-Host 'REFUSED: fixture tests failed'; exit 2 }
$stamp = (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ')
if ($Mode -eq 'cal') {
    $out = Join-Path $env:USERPROFILE "SentinelRuns\AR2_CAL_$stamp"
    & $py -I (Join-Path $here 'ar2.py') cal $out
} else {
    if (-not $Seal -or -not $SealSha256) { Write-Host 'REFUSED: e1 needs -Seal and -SealSha256'; exit 2 }
    $out = Join-Path $env:USERPROFILE "SentinelRuns\AR2_E1_$stamp"
    & $py -I (Join-Path $here 'ar2.py') e1 $Seal $SealSha256.ToLower() $out
}
exit $LASTEXITCODE
