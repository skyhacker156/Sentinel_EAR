# AR-MINI-001 single-use launcher (Windows PowerShell 5.1). Synthetic only; no network.
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$expected = @{ 'armini.py' = 'ef6871fd37212a7654aebe3a879eb4a4a907736220be3d0b70f73cad43ed9212'; 'test_armini.py' = 'edfd82feaaee23244f71c412007086a6a169312d3a9d9075ff8d7eecb3b63722' }
foreach ($f in $expected.Keys) {
    $h = (Get-FileHash -Algorithm SHA256 (Join-Path $here $f)).Hash.ToLower()
    if ($h -ne $expected[$f]) { Write-Host "REFUSED: checksum mismatch for $f"; exit 2 } }
$py = Join-Path $here '.venv\Scripts\python.exe'
if (-not (Test-Path $py)) {
    & python -m venv (Join-Path $here '.venv')
    & $py -m pip install --quiet -r (Join-Path $here 'requirements.txt') }
$nv = & $py -c "import numpy;print(numpy.__version__)"
if ($nv -ne '2.5.3') { Write-Host "REFUSED: numpy $nv"; exit 2 }
& $py -I (Join-Path $here 'test_armini.py')
if ($LASTEXITCODE -ne 0) { Write-Host 'REFUSED: fixture tests failed'; exit 2 }
$stamp = (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ')
$out = Join-Path $env:USERPROFILE "SentinelRuns\ARMINI001_$stamp"
& $py -I (Join-Path $here 'armini.py') $out
exit $LASTEXITCODE
