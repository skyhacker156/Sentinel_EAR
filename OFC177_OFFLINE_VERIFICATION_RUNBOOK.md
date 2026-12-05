# OFC-177 — independently designed offline verification package
Activation NONE. Track A HOLD. FD-V-2 adopted under OFC-176. Candidate cb8cdb4c876ada87643376e438e5bac2197a88a3, tree e2e15aa5962d31aa8e9a038878f5a806e8c4945c. NOT ACCEPTED. Controls commit 00d4e7290dc0f7c644f5b108162bd204398959f4; runner commit 06e9ea0296568a5ca95db12a11a51445af76158b. Package published, not end-to-end executed by GPT. Python 3.12/Windows PowerShell 5.1. Codex reserve, no new assignment.
## Static finding during package construction
The exact successor eligibility_failures converts raw values to strings: JSON boolean false and JSON string "False" are accepted identically. Also currency is in ACCOUNT_PUBLIC but absent from ELIGIBLE. Previously adopted preflight requires raw blocking flags is False, shorting_enabled is False, and currency USD. Independent test_01 includes both negatives. This is a source-level finding; full runtime behavior not executed here. Do not accept a failed result. Runner runs six independent controls FIRST and stops at any failure, before the 744 mandatory regression executions. No production edits. No broker connectivity, credentials, orders, operational state or real release records.
## Phase 1 — staging only (GitHub connectivity permitted)
Open a fresh PowerShell 5.1 window. No Alpaca credentials. Paste:
```powershell
$ErrorActionPreference = 'Stop'
$Root = Join-Path ([IO.Path]::GetTempPath()) ('ofc177-' + [guid]::NewGuid().ToString('N'))
$Repo = Join-Path $Root 'repo'
$Evidence = Join-Path $Root 'evidence'
$Candidate = 'cb8cdb4c876ada87643376e438e5bac2197a88a3'
$RunnerPin = '06e9ea0296568a5ca95db12a11a51445af76158b'
$Pins = @($Candidate,$RunnerPin,'00d4e7290dc0f7c644f5b108162bd204398959f4','03ef8328480668771580ff89d897c8b487e50091','c1cab91e678f6426691bb63e89eedb41c00279ae','3434702771a7e49acb156bb1aead9248949a7a7d')
New-Item -ItemType Directory -Path $Root | Out-Null
function Invoke-GitChecked {
    & git @args
    if ($LASTEXITCODE -ne 0) { throw "Git failed ($LASTEXITCODE)" }
}
Invoke-GitChecked -c core.autocrlf=false clone --no-checkout https://github.com/skyhacker156/Sentinel_EAR.git $Repo
Invoke-GitChecked -C $Repo config core.autocrlf false
foreach ($Pin in $Pins) {
    & git -C $Repo rev-parse --verify --quiet "$Pin^{commit}" | Out-Null
    if ($LASTEXITCODE -ne 0) { Invoke-GitChecked -C $Repo fetch --no-tags origin $Pin }
}
Invoke-GitChecked -C $Repo checkout --detach $Candidate
$Zip = Join-Path $Root 'runner.zip'
Invoke-GitChecked -C $Repo archive --format=zip -o $Zip $RunnerPin reviews/ofc177/run_verification.py
$Package = Join-Path $Root 'package'
Expand-Archive -LiteralPath $Zip -DestinationPath $Package
$Runner = Join-Path $Package 'reviews\ofc177\run_verification.py'
Write-Host "STAGED: $Root"
Get-FileHash -Algorithm SHA256 -LiteralPath $Runner
```
## Phase 2 — offline founder verification
Disconnect external network (loopback fixtures must remain usable); no broker calls or keys. In the same PowerShell window:
```powershell
py -3.12 -B $Runner $Repo $Evidence
$Result = $LASTEXITCODE
Write-Host "OFC177 EXIT: $Result"
Write-Host "Evidence: $Evidence"
if (Test-Path (Join-Path $Evidence 'summary.json')) { Get-Content (Join-Path $Evidence 'summary.json') }
if ($Result -ne 0 -and (Test-Path (Join-Path $Evidence 'logs\independent.log'))) { Get-Content (Join-Path $Evidence 'logs\independent.log') -Tail 70 }
```
If py launcher absent use installed Python 3.12 executable with identical arguments. No repeat after failure. Reconnect and return terminal output; do not post private registered domain or credentials. Runner creates new isolated per-stage homes, allowlisted child environment, Python loopback-only audit guard; external disconnection is the stronger network control. Existing regressions require loopback TLS. It verifies exact candidate and tree, tools tree, pinned archive objects, reference digest, probe blob; records commands/counts/log hashes; fails at first stage with nonzero result, unexpected counts or skipped/expected-failure indicators. Independent controls are separately authored by GPT using candidate synthetic fixtures; author-supplied suites are founder reruns, not separately designed tests. Parent independent verification only applies to parent. Full PASS requires all six controls and 744 mandatory overlapping test executions. No actual account access or operational release. Candidate acceptance separate. Do not execute D15R, Step F or D13.
