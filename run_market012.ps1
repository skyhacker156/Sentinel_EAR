<#
MARKET-012 founder-local runner (Windows PowerShell 5.1, Python 3.12). Offline, retrospective exploratory.
Run from the extracted claude/market-012 folder. No network, credentials, broker access or orders.

  powershell -ExecutionPolicy Bypass -File .\run_market012.ps1
  powershell -ExecutionPolicy Bypass -File .\run_market012.ps1 -Archive D:\path\archive -Detections D:\path\detections.json

Defaults: archive %USERPROFILE%\SentinelRuns\MARKET004_20261217_tyqog0jj\archive; detections found by SHA-256 under
%USERPROFILE%\SentinelRuns\MARKET008_E_*\detections.json.
#>
param(
    [string]$Archive = "",
    [string]$Detections = "",
    [int]$Boot = 1000
)
$ErrorActionPreference = "Stop"
$pyArgs = @("-3.12", "-I", "-S", (Join-Path $PSScriptRoot "market012_local.py"), "--boot", "$Boot")
if ($Archive) { $pyArgs += @("--archive", $Archive) }
if ($Detections) { $pyArgs += @("--detections", $Detections) }
& py @pyArgs
$code = $LASTEXITCODE
if ($code -eq 0) { Write-Host "MARKET-012 complete. Relay MARKET012_review.json and MARKET012_REVIEW.md; keep pairs_local.jsonl.gz local." }
else { Write-Host "MARKET-012 stopped with exit code $code (see message above)." }
exit $code
