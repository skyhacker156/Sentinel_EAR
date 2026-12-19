# MARKET-014-A founder-local SIP feasibility probe launcher (Windows PowerShell 5.1)
# Read-only GET requests to data.alpaca.markets only. No orders, no account endpoints.
# Credentials are typed at the prompt, held only in this process's environment, and cleared on exit.
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
# C1: expected hashes are pinned here, not read from a colocated manifest.
# Verify THIS launcher's own SHA-256 against MARKET-014-A-C1_PREFLIGHT.md before running.
$expected = @{
    'probe.py'      = '99037e1c9ef853bfca354137fb99da07027f3ed2dc76cdf568b625bf7d0204b4'
    'test_probe.py' = '6e58c0a7cf2567f664862391e748766ce9baf68488aa43655780814e4feddb72'
}
foreach ($f in 'probe.py', 'test_probe.py') {
    $h = (Get-FileHash -Algorithm SHA256 (Join-Path $here $f)).Hash.ToLower()
    if ($h -ne $expected[$f]) { Write-Host "REFUSED: checksum mismatch for $f"; exit 2 }
}
$ver = & python -c "import sys;print('%d.%d'%sys.version_info[:2])"
if ([version]$ver -lt [version]'3.10') { Write-Host "REFUSED: Python 3.10+ required (found $ver)"; exit 2 }
& python -I (Join-Path $here 'test_probe.py')
if ($LASTEXITCODE -ne 0) { Write-Host 'REFUSED: offline tests failed'; exit 2 }

$stamp = (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ')
$out = Join-Path $env:USERPROFILE "SentinelRuns\MARKET014A_$stamp"
$id  = Read-Host 'Alpaca API key ID' -AsSecureString
$sec = Read-Host 'Alpaca API secret' -AsSecureString
$bid = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($id)
$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec)
try {
    $env:APCA_API_KEY_ID = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bid)
    $env:APCA_API_SECRET_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr)
    & python -I (Join-Path $here 'probe.py') $out
    $code = $LASTEXITCODE
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bid)
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
    Remove-Item Env:APCA_API_KEY_ID -ErrorAction SilentlyContinue
    Remove-Item Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue
    $id = $null; $sec = $null
}
if ($code -eq 0) {
    $s = Join-Path $out 'SANITIZED_SUMMARY.json'
    $h = (Get-FileHash -Algorithm SHA256 $s).Hash.ToLower()
    "$h  SANITIZED_SUMMARY.json" | Out-File -Encoding ascii (Join-Path $out 'SANITIZED_SUMMARY.sha256')
    Write-Host "Output folder: $out"
    Write-Host "Share ONLY SANITIZED_SUMMARY.json and SANITIZED_SUMMARY.sha256. Never share raw\."
    Write-Host "SHA256: $h"
}
exit $code
