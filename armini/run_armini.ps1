# AR-MINI-001 single-use launcher (Windows PowerShell 5.1). Synthetic only; no network.
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$expected = @{ 'armini.py' = 'cdc840a0181080ae58b7a0c7ced40d4651cceec5b16c4afeec520fcf6c65c30a'; 'test_armini.py' = '6b46c4ad9981edc170402e784676bb662ae5b52a0dad8dccb783d3a68299fbb5' }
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
