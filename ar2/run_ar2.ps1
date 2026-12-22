# AR-MINI-002 launcher (Windows PowerShell 5.1). Synthetic only; no network after venv setup.
#   .\run_ar2.ps1 -Mode cal
#   .\run_ar2.ps1 -Mode e1 -Seal <path\AR2_CAL_SEAL.json> -SealSha256 <digest committed to Git>
param([Parameter(Mandatory=$true)][ValidateSet('cal','e1')][string]$Mode, [string]$Seal, [string]$SealSha256)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$expected = @{ 'ar2.py' = '26ca491a0282814bd901db37c5469437216261d15bf700541c5b5f7b7e0bd56c'; 'test_ar2.py' = '47067fc40045376356b439d20a7c41eef949f3dc85b4055568ffd38d06073878'; 'requirements.txt' = '22816e91e5e743dbf5adf9737bf649c463fb03fcada3f5a905ebeb248585505b' }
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
