<#
MARKET-007-I founder-local runner (Windows PowerShell 5.1, Python 3.12). Retrospective exploratory only.
Uses the EXISTING sealed archive and the MARKET-005-E ledgers (ledger_A/B/C.jsonl). No network, credentials,
broker access or orders.

  powershell -ExecutionPolicy Bypass -File market002\run_market007.ps1 -Archive D:\sentinel\arch_20261217 `
      -Ledgers D:\sentinel\m005e_out -Out D:\sentinel\m007i_out

If -ExpectLedgerB / -ExpectLedgerC are omitted, ledgers B and C are re-derived from the archive and must match
byte for byte (two extra replays). Exit codes: 0 PASS; 3 gate STOP (no derived results); other = error.
#>
param(
    [Parameter(Mandatory = $true)][string]$Archive,
    [Parameter(Mandatory = $true)][string]$Ledgers,
    [Parameter(Mandatory = $true)][string]$Out,
    [string]$ExpectLedgerB = "",
    [string]$ExpectLedgerC = "",
    [switch]$NoPaths,
    [string]$Python = "py",
    [string]$PythonVersionArg = "-3.12"
)
$ErrorActionPreference = "Stop"
$ExpectSeal = "5960405711b100df8290310d11e7f31a77cc7886fe20fa816a9e7ccf30e45390"
$ExpectLedgerA = "0c3a9fc8a462e5b14085c0611c5a1dc8961a73ba882eb622103104ce585b93e8"

$repo = Split-Path -Parent $PSScriptRoot
$pyArgs = @()
if ($PythonVersionArg) { $pyArgs += $PythonVersionArg }
$pyArgs += @("-m", "market002.recon_run", "run", "--archive", $Archive, "--ledgers", $Ledgers, "--out", $Out,
             "--expect-seal", $ExpectSeal, "--expect-ledger-a", $ExpectLedgerA)
if ($ExpectLedgerB) { $pyArgs += @("--expect-ledger-b", $ExpectLedgerB) }
if ($ExpectLedgerC) { $pyArgs += @("--expect-ledger-c", $ExpectLedgerC) }
if ($NoPaths) { $pyArgs += "--no-paths" }

Push-Location $repo
try {
    & $Python @pyArgs
    $code = $LASTEXITCODE
}
finally {
    Pop-Location
}
if ($code -eq 0) { Write-Host "MARKET-007-I complete: see $Out\SUMMARY.md (events/paths files contain IEX prices: keep local)" }
elseif ($code -eq 3) { Write-Host "MARKET-007-I gate STOP: see $Out\GATE.json (no derived results released)" }
else { Write-Host "MARKET-007-I failed with exit code $code" }
exit $code
