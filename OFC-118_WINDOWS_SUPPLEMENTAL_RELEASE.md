# OFC-118 — Founder supplemental Windows F05 diagnostic release
2026-12-05. Activation NONE. Track A HOLD. Offline only. Founder may execute supplemental evidence collection, not operational wiring or broker connectivity.
Claude author return 8cbf1d67c2e356d9e9956ed494d7faf431f474fc; test reference d293de67d2d5cebd0e5c87f49d8de3ab42ccdcf9 tree 0ca44dbd369b452e4c71d69a5348f6723abb7c7f. Original OFC-116 remains 22/23 stages, reference 36/37. Preserve original logs. Delayed Windows refusal is a hypothesis until diagnostic; no claim of exact bound on original failure. GPT has not independently executed or accepted v2.1.
Use the following corrected PS5.1 block, not Claude's original Invoke-Logged function (its Get-Content output mixes with the returned exit code). OpenSSL PATH is session-specific; locate Git for Windows OpenSSL if necessary. Stop on any prerequisite/pin/digest/diagnostic/test failure. Fresh credential-free session; no broker commands.
```powershell
& {
$ErrorActionPreference = 'Stop'
function Invoke-GitChecked { & git @args; if ($LASTEXITCODE -ne 0) { throw 'STOP: Git failed' } }
if (-not (Get-Command openssl -CommandType Application -ErrorAction SilentlyContinue)) {
    $gitRoot = Split-Path (Split-Path (Get-Command git -ErrorAction Stop).Source -Parent) -Parent
    $ssl = Join-Path $gitRoot 'usr\bin\openssl.exe'
    if (!(Test-Path -LiteralPath $ssl)) { throw 'STOP: OpenSSL not on PATH' }
    $env:Path = "$(Split-Path $ssl -Parent);$env:Path"
}
Get-Command git, py, openssl -CommandType Application -ErrorAction Stop | Out-Null
& py -3.12 -VV
if ($LASTEXITCODE -ne 0) { throw 'STOP: Python unavailable' }
& openssl version
if ($LASTEXITCODE -ne 0) { throw 'STOP: OpenSSL unavailable' }
$runRoot = Join-Path $env:TEMP ('ofc118-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $runRoot | Out-Null
Write-Host "Evidence: $runRoot"
$repo = Join-Path $runRoot 'repo'
$env:GIT_TERMINAL_PROMPT = '0'
Invoke-GitChecked -c credential.helper= clone --no-checkout https://github.com/skyhacker156/Sentinel_EAR.git $repo
Invoke-GitChecked -C $repo config core.autocrlf false
Invoke-GitChecked -C $repo checkout --detach d293de67d2d5cebd0e5c87f49d8de3ab42ccdcf9
if ((& git -C $repo rev-parse HEAD) -ne 'd293de67d2d5cebd0e5c87f49d8de3ab42ccdcf9' -or (& git -C $repo rev-parse 'HEAD^{tree}') -ne '0ca44dbd369b452e4c71d69a5348f6723abb7c7f') { throw 'STOP: pin mismatch' }
$dir = Join-Path $repo 'experiments/sl-pt-001/state_collector/EAR-0025/ofc117_f3'
$expected = @{
'deadline_get.py'='f8d09c4402edcb512bf44beab75903ba12705f8f3b5410b758b4ae91e9a4b693'
'f05_diagnostic.py'='5051dd8953c4f6824124d01402996d7bf03a50daadf96e0ac0d257d245f6d401'
'f05_selftest.py'='df85f238fc347492efb6d9e4cbe819c7fba3a3b64027fc47594b162a5e4305e3'
'fixtures.py'='f72cd037b6527198a67cd28cffa873b9f04b51ddbf1a6670e3c0ea6079ee66f7'
'provenance.py'='0c9a8bccadf8b7b6ac0972f61946ed068bf27d3f002606e88b9ed623c6894400'
'test_f3.py'='5a50b3f0cc76118fdd3ec8c9a795bcda178f00d2a4d064e18773bf63e501f304'
}
foreach ($k in $expected.Keys) {
 if ((Get-FileHash -Algorithm SHA256 (Join-Path $dir $k)).Hash -ne $expected[$k]) { throw "STOP: digest mismatch $k" }
}
# Remove broker credentials from this process; no real credentials required.
Get-ChildItem Env: | Where-Object { $_.Name -match '^(APCA_|ALPACA_)' } | ForEach-Object { Remove-Item -LiteralPath ("Env:" + $_.Name) }
Remove-Item Env:OPENSSL_CONF -ErrorAction SilentlyContinue
function Invoke-Logged([string]$name,[string]$script) {
 $out = Join-Path $runRoot "$name.out.log"
 $err = Join-Path $runRoot "$name.err.log"
 $p = Start-Process -FilePath 'py' -ArgumentList @('-3.12','-I','-B',$script) -WorkingDirectory $dir -NoNewWindow -PassThru -RedirectStandardOutput $out -RedirectStandardError $err
 $null = $p.Handle
 $p.WaitForExit()
 Get-Content -LiteralPath $out | Out-Host
 Get-Content -LiteralPath $err | Out-Host
 if ($p.ExitCode -ne 0) { throw "STOP: $name failed; retain logs" }
}
Invoke-Logged 'diagnostic' 'f05_diagnostic.py'
if (-not (Select-String -LiteralPath (Join-Path $runRoot 'diagnostic.out.log') -Pattern 'F05 DIAGNOSIS: DELAYED_REFUSAL' -Quiet)) { throw 'STOP: diagnosis not confirmed; return logs' }
Invoke-Logged 'selftest' 'f05_selftest.py'
if (-not (Select-String -LiteralPath (Join-Path $runRoot 'selftest.out.log') -Pattern 'F05 SELFTEST PASS 4/4' -Quiet)) { throw 'STOP: selftest marker absent' }
Invoke-Logged 'matrix' 'test_f3.py'
if (-not (Select-String -LiteralPath (Join-Path $runRoot 'matrix.err.log') -Pattern 'Ran 39 tests' -Quiet) -or -not (Select-String -LiteralPath (Join-Path $runRoot 'matrix.err.log') -Pattern '^OK$' -Quiet)) { throw 'STOP: matrix result mismatch' }
Write-Host "OFC-118 SUPPLEMENTAL COMPLETE evidence: $runRoot"
}
```
Return console and all supplemental logs privately, with original failure preserved. Do not rerun 22 already passed stages. Claude standby; Codex reserve; Gemini standby. GPT non-author verification of v2.1 and consolidated execution of 0d6923d, ed4cd3f, 4b40cb0 remain outstanding. Authority A/B pending; no new founder decision.