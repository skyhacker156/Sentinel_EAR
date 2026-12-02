# EAR-0025 founder PowerShell relay

**HOLD. Activation NONE.** The released sequence reproduces the predecessor findings only. The corrected implementation and Claude evidence pins are pending. The Git archive, checksum and runner workflow is verified with Cloud Linux equivalents. Windows reproduction of this exact sequence remains pending.

## Offline predecessor evidence

Use the existing `$HOME\Sentinel_EAR` checkout. Git contacts GitHub to retrieve the pins. All Python processes block socket connections and use synthetic venue fixtures. The commands place source and evidence in temporary directories.

```powershell
$ErrorActionPreference = 'Stop'
$Repo = Join-Path $HOME 'Sentinel_EAR'
$Prior = '5b36b845f95f4130dc9e0bcea7f4fa007982326d'
$ExpectedTree = 'adaf53992bbe8339be6e1b3056a007c983f3bd59'
$Review = Read-Host 'Exact Codex EAR-0025 review commit from publication receipt'
if ($Review -notmatch '^[a-fA-F0-9]{40}$') { throw 'Full Codex review commit required.' }

git -C $Repo fetch --no-tags origin refs/heads/claude/ear-0024-closure refs/heads/codex/ear-0025-independent-closure
if ($LASTEXITCODE -ne 0) { throw 'GitHub fetch failed.' }
$ActualTree = git -C $Repo rev-parse "${Prior}^{tree}"
if ($LASTEXITCODE -ne 0 -or $ActualTree -ne $ExpectedTree) { throw 'Predecessor tree mismatch.' }

$Temp = Join-Path ([IO.Path]::GetTempPath()) ('EAR-0025-review-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $Temp | Out-Null
$Source = Join-Path $Temp 'predecessor'
$Evidence = Join-Path $Temp 'evidence'
$Collector = 'experiments/sl-pt-001/state_collector'
$SourceZip = Join-Path $Temp 'predecessor.zip'
$EvidenceZip = Join-Path $Temp 'evidence.zip'
git -C $Repo archive --format=zip "--output=$SourceZip" $Prior
if ($LASTEXITCODE -ne 0) { throw 'Predecessor archive failed.' }
git -C $Repo archive --format=zip "--output=$EvidenceZip" $Review -- "$Collector/EAR-0025" "$Collector/EAR-0024" "$Collector/EAR-0023/codex_reproduce_baseline.py"
if ($LASTEXITCODE -ne 0) { throw 'Codex review archive failed.' }
Expand-Archive -LiteralPath $SourceZip -DestinationPath $Source
Expand-Archive -LiteralPath $EvidenceZip -DestinationPath $Evidence

$Pack = Join-Path $Evidence "$Collector/EAR-0025"
foreach ($Line in (Get-Content -LiteralPath (Join-Path $Pack 'CODEX_SHA256SUMS.txt'))) {
    if ($Line -notmatch '^([0-9a-f]{64})  (.+)$') { throw 'Invalid SHA256 manifest line.' }
    $Hash = $Matches[1]
    $File = Join-Path $Pack $Matches[2]
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $File).Hash -ne $Hash) { throw "Checksum mismatch for $File" }
}

py -3.12 --version
if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 required.' }
py -3.12 -B (Join-Path $Pack '../EAR-0023/codex_reproduce_baseline.py') $Source --suites
if ($LASTEXITCODE -ne 0) { throw 'Legacy or intraday suite failed.' }
py -3.12 -B (Join-Path $Pack '../EAR-0024/codex_closure_checks.py') $Source
if ($LASTEXITCODE -ne 0) { throw 'Original closure/control assertions differed.' }
py -3.12 -B (Join-Path $Pack '../EAR-0024/ear0024_fr_regressions.py') $Source --expect-reviewed
if ($LASTEXITCODE -ne 0) { throw 'Predecessor counterexample result differed.' }
py -3.12 -B (Join-Path $Pack '../EAR-0024/ear0024_cx_targeted.py') $Source --option A --expect-reviewed
if ($LASTEXITCODE -ne 0) { throw 'Registry, first-round history or predecessor R20 result differed.' }
py -3.12 -B (Join-Path $Pack 'ear0025_order_falsifiers.py') $Source --expect-predecessor
if ($LASTEXITCODE -ne 0) { throw 'New predecessor assertions differed.' }
'HOLD — predecessor reproduced. End of offline verification.'
```

Expected are 214 legacy, 328 intraday, 15 original closure/control cases, seven displayed earlier counterexamples and 22 matching new predecessor observations. A difference stops this sequence. Return only pins, Python version, counts and named results.

## Corrected candidate and operations

The corrected candidate requires an exact source pin, an independently reviewed Windows authority mechanism and a strict run of the candidate-specific tests before release of the corrected-candidate PowerShell sequence. The gate matrix records the stages A through H, their required authorization, outputs, stops and broker effects. D11, D2, D15 and D13 remain separately governed. [First-trade gate matrix](FIRST_TRADE_GATE_MATRIX.md)
