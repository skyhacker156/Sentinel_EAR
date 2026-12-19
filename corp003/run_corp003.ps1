<#
CORP-003-A founder-local runner (Windows PowerShell 5.1). Read-only: clones and reads your repositories,
never pushes or edits them. Raw findings stay in <work>\raw; share only SANITIZED_SUMMARY.md and
sanitized_findings.csv.

  powershell -ExecutionPolicy Bypass -File .\corp003\run_corp003.ps1
#>
param(
    [string]$Owner = "skyhacker156",
    [string]$Work = (Join-Path $env:USERPROFILE ("SentinelRuns\CORP003_" + (Get-Date -Format yyyyMMdd)))
)
$ErrorActionPreference = "Stop"
foreach ($tool in @("git", "gh", "py")) {
    if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) { throw "Missing $tool. Install it first (see instructions)." }
}
& gh auth status 2>$null
if ($LASTEXITCODE -ne 0) { throw "GitHub CLI not signed in. Run: gh auth login   then: gh auth setup-git" }
& py -3.12 (Join-Path $PSScriptRoot "corp003_audit.py") --owner $Owner --work $Work
$code = $LASTEXITCODE
if ($code -eq 0) {
    Write-Host "Share only: $Work\SANITIZED_SUMMARY.md and $Work\sanitized_findings.csv"
    Write-Host "Keep local: $Work\raw and $Work\mirrors"
}
exit $code
