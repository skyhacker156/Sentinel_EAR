& {
$ErrorActionPreference = 'Stop'
$pin = '4c31ef258852038fa964e46b740381f8bae40f13'
$tree = '18736e8b21e8dd7fd4a9b863c70bbf60c9abb8bd'
$expected = '03abcef625b1136519a557bf3d0c5ed92af9625f2e6e4c610f7d792276d21445'
$record = '{"candidate_commit":"4c31ef258852038fa964e46b740381f8bae40f13","gate":"FD-B-2","issued_utc":"2026-12-05T19:33:37Z","scope":"D11R_READ_ONLY_ONE_RUN"}'
if (-not $env:LOCALAPPDATA) { throw 'STOP: original private domain unavailable' }
$domain = Join-Path $env:LOCALAPPDATA 'SentinelEAR'
if (!(Test-Path -LiteralPath (Join-Path $domain 'key\binding.key') -PathType Leaf)) { throw 'STOP: binding key missing' }
$registry = Join-Path $domain 'registry\registry.json'
if (!(Test-Path -LiteralPath $registry -PathType Leaf)) { throw 'STOP: registry missing' }
$r = Get-Content -LiteralPath $registry -Raw | ConvertFrom-Json
if ($null -eq $r.paper) { throw 'STOP: registered paper root missing' }
if (Test-Path -LiteralPath (Join-Path $domain 'authority.lock')) { throw 'STOP: authority lock exists; do not delete' }
if (Test-Path -LiteralPath (Join-Path $domain "releases\$expected.consumed")) { throw 'STOP: release already consumed; no retry' }
$before = @($r.d11_receipts.PSObject.Properties).Count
Remove-Variable r
$run = Join-Path $env:TEMP ('ofc148-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $run | Out-Null
Write-Host "Evidence: $run"
$checkout = Join-Path $run 'repo'
$release = Join-Path $run 'release.json'
$out = Join-Path $run 'evidence'
function GitChecked { & git @args; if ($LASTEXITCODE -ne 0) { throw 'STOP: Git failed' } }
GitChecked -c credential.helper= clone --no-checkout https://github.com/skyhacker156/Sentinel_EAR.git $checkout
GitChecked -C $checkout config core.autocrlf false
GitChecked -C $checkout checkout --detach $pin
if ((& git -C $checkout rev-parse HEAD) -ne $pin) { throw 'STOP: commit mismatch' }
if ((& git -C $checkout rev-parse 'HEAD^{tree}') -ne $tree) { throw 'STOP: tree mismatch' }
if (@(& git -C $checkout status --porcelain).Count -ne 0) { throw 'STOP: checkout not clean' }
[IO.File]::WriteAllText($release, $record, (New-Object System.Text.UTF8Encoding($false)))
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $release).Hash.ToLowerInvariant() -ne $expected) { throw 'STOP: release hash mismatch' }
& py -3.12 -VV
if ($LASTEXITCODE -ne 0) { throw 'STOP: Python 3.12 unavailable' }
Write-Host "Release SHA256: $expected"
Write-Host "Existing receipt count: $before"
if (-not $env:APCA_API_KEY_ID -or -not $env:APCA_API_SECRET_KEY) { throw 'STOP: Paper credentials absent; use existing local credential-loading method in this shell; no release consumed' }
$typed = Read-Host 'Type the adopted SHA256 from the independent release record to authorize one GET-only observation'
if ($typed -cne $expected) { throw 'STOP: operator hash mismatch; no run' }
$confirm = Read-Host 'Confirm no other Sentinel invocation is running and keys are Paper-only by typing PAPER READ ONLY'
if ($confirm -cne 'PAPER READ ONLY') { throw 'STOP: confirmation absent; no run' }
$oldPath = $env:PYTHONPATH
Push-Location (Join-Path $checkout 'harness')
try {
    $env:PYTHONPATH = '.'
    & py -3.12 -B -m sl_pt_001i.preflight check --live-read-only --p21 --release-record $release --release-sha256 $typed --out $out
    $code = $LASTEXITCODE
} finally {
    Pop-Location
    $env:PYTHONPATH = $oldPath
    Remove-Item Env:APCA_API_KEY_ID,Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue
}
Write-Host "D11R_EXIT_CODE: $code"
Write-Host "RELEASE_CONSUMED: $(Test-Path -LiteralPath (Join-Path $domain "releases\$expected.consumed"))"
$reports = @(Get-ChildItem -LiteralPath $out -Recurse -Filter preflight_report.json -File -ErrorAction SilentlyContinue)
if ($reports.Count -ne 1) { throw 'STOP: expected one report; preserve evidence, no retry' }
$report = $reports[0]
$p = Get-Content -LiteralPath $report.FullName -Raw | ConvertFrom-Json
Write-Host "REPORT_SHA256: $((Get-FileHash -Algorithm SHA256 -LiteralPath $report.FullName).Hash.ToLowerInvariant())"
$manifests = @(Get-ChildItem -LiteralPath $report.DirectoryName -File | Where-Object { $_.Name -ne 'preflight_report.json' })
foreach ($m in $manifests) { Write-Host "ARTIFACT_SHA256: $($m.Name) $((Get-FileHash -Algorithm SHA256 -LiteralPath $m.FullName).Hash.ToLowerInvariant())" }
if ($p.data.f3_d11r.s11_public_projection) {
    $digest = $p.data.f3_d11r.s11_public_projection.provenance_sha256
    if ($digest -notmatch '^[a-f0-9]{64}$') { throw 'STOP: malformed provenance digest' }
    $private = Join-Path $domain "f3_provenance\$digest.json"
    if (!(Test-Path -LiteralPath $private -PathType Leaf)) { throw 'STOP: private provenance missing' }
    $observed = (Get-FileHash -Algorithm SHA256 -LiteralPath $private).Hash.ToLowerInvariant()
    if ($observed -ne $digest) { throw 'STOP: provenance digest mismatch' }
    Write-Host "PRIVATE_PROVENANCE_SHA256: $observed"
}
$r2 = Get-Content -LiteralPath $registry -Raw | ConvertFrom-Json
$after = @($r2.d11_receipts.PSObject.Properties).Count
Write-Host "D11_RECEIPT_COUNT_BEFORE: $before"
Write-Host "D11_RECEIPT_COUNT_AFTER: $after"
$rh = (Get-FileHash -Algorithm SHA256 -LiteralPath $report.FullName).Hash.ToLowerInvariant()
$receiptPresent = @($r2.d11_receipts.PSObject.Properties.Name) -contains $rh
Write-Host "NEW_REPORT_RECEIPT_PRESENT: $receiptPresent"
Remove-Variable r2
Write-Host "PUBLIC_REPORT_PATH: $($report.FullName)"
if ($code -ne 0 -or $p.verdict -ne 'PREFLIGHT_PASS' -or $p.source -ne 'LIVE_READ_ONLY_PAPER' -or $after -ne ($before + 1) -or !$receiptPresent -or $p.proposed_policy.kind -ne 'P21_ENVELOPE_POLICY' -or !$p.data.f3_d11r.s11_public_projection) { throw 'STOP: D11R did not satisfy completion conditions; retain evidence; no retry' }
foreach ($name in @('F-3 sealed asset GET: provenance, binding and agreement with preflight asset','P2.1 EnvelopePolicy D11R feasibility (adopted policy identity)')) {
    $checks = @($p.checks | Where-Object { $_.check -eq $name -and $_.result -eq 'PASS' })
    if ($checks.Count -ne 1) { throw 'STOP: missing required PASS; retain evidence' }
}
if (@($p.checks | Where-Object { $_.required -eq 'yes' -and $_.result -ne 'PASS' }).Count -ne 0) { throw 'STOP: required check not PASS' }
Write-Host "P21_POLICY_SHA256: $($p.proposed_policy.digest)"
Write-Host 'OFC-148 D11R READ-ONLY COMPLETE'
}
