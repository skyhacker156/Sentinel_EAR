# OFC-053 — Step F integrity hold: reconciliation and renewed release

**Status: STEP F HOLD — restore the binding, then a renewed single-invocation release.** Activation NONE. No new D11R, adoption, smoke or engineering change.

## 1. Incident record (founder-reported)

The founder reports that the OFC-052 Step F block **halted at its pre-connectivity integrity check**. That check runs before `Get-Run06Report`, so no credential prompt appeared and no GET was sent. The original D11R report has since been located, and its SHA-256 equals `8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842`. Probable cause: the session variable `$Run06Report` no longer pointed at that file (it was unset, overwritten, or the window state was lost). The report itself was not altered. **Requested for the record:** the exact first `STOP:` line.

Under its own terms ("consumed by one Step F, or by any STOP"), the **OFC-052 Step F release is consumed**. It is consumed without broker contact. A renewed release is therefore required. That is the rule working as designed, not a waiver.

## 2. Restore and prove: offline, no credentials, no broker

Run this in the window you will use for Step F. If the OFC-044 §3a functions are missing (it is a new window), it stops: reload §3a first. That rerun of the offline suites is harmless.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    foreach ($F in @('Assert-Run06Pin','Invoke-Run06Paper','Get-Run06Report')) {
        if (-not (Get-Command $F -CommandType Function -ErrorAction SilentlyContinue)) { throw "STOP: $F missing; reload OFC-044 section 3a setup first." }
    }
    Assert-Run06Pin
    $Want = '8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842'
    $Prev = if (-not $global:Run06Report) { 'unset' } elseif (-not (Test-Path -LiteralPath $global:Run06Report)) { 'path not found' }
            else { 'sha ' + (Get-FileHash -LiteralPath $global:Run06Report -Algorithm SHA256).Hash.ToLowerInvariant() }
    "previous binding:   $Prev"
    $D11 = @(Get-ChildItem -LiteralPath $HOME -Directory -Filter 'EAR-RUN06-D11R-*')
    $StepF = @(Get-ChildItem -LiteralPath $HOME -Directory -Filter 'EAR-RUN06-STEPF-*')
    "D11R folders:       $($D11.Count) (expect 1)"
    "Step F folders:     $($StepF.Count) (expect 0: no Step F GET has occurred)"
    if ($D11.Count -ne 1) { throw 'STOP: D11R folder count is not exactly 1; preserve and review.' }
    if ($StepF.Count -ne 0) { throw 'STOP: a Step F output folder exists; a Step F preflight may have run. Preserve and review.' }
    $Hit = @(Get-ChildItem -LiteralPath $D11[0].FullName -Directory -Filter 'check_*' |
        ForEach-Object { Join-Path $_.FullName 'preflight_report.json' } |
        Where-Object { (Get-FileHash -LiteralPath $_ -Algorithm SHA256).Hash.ToLowerInvariant() -ceq $Want })
    if ($Hit.Count -ne 1) { throw 'STOP: D11R report with the adopted hash not uniquely found.' }
    $Sums = @(Get-Content -LiteralPath (Join-Path (Split-Path -Parent $Hit[0]) 'SHA256SUMS.txt'))
    if ($Sums -notcontains "$Want  preflight_report.json") { throw 'STOP: D11R manifest does not list the adopted hash.' }
    $J = Get-Content -Raw -LiteralPath $Hit[0] | ConvertFrom-Json
    if ($J.proposed_policy.digest -cne '6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b' -or
        $J.observed_utc -cne '2026-12-04T01:04:33Z') { throw 'STOP: report digest or observation time differs from the adopted evidence.' }
    $Smokes = @(Get-ChildItem -LiteralPath $Run06Root -Directory -Filter 'mode_a_*' | Where-Object { $_.Name -gt 'mode_a_smoke_2026-12-04T012800Z_ef3f32' -and $_.Name -like 'mode_a_smoke_*' })
    $Runs = @(Get-ChildItem -LiteralPath $Run06Root -Directory -Filter 'mode_a_run_2026-12-04*')
    if ($Smokes.Count -ne 0 -or $Runs.Count -ne 0) { throw 'STOP: a mode_a invocation exists after the D15R smoke; preserve and review.' }
    $global:Run06Report = $Hit[0]
    $global:Run06Digest = '6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b'
    if ([DateTime]::UtcNow.Date -ne [DateTime]'2026-12-04' -or [DateTime]::UtcNow.Hour -ge 23) { throw 'STOP: outside the D11R UTC day window.' }
    'RUN06 BINDING RESTORED: report 8824b5cb (manifest ok), digest 6e7a6204, no Step F GET, no mode_a after D15R'
}
```

Paste it at the PowerShell prompt; it sets the session (global) variables used by every later block. The binding re-assigns the founder-adopted digest only after the report's own proposed digest is proven equal to it. That is the same condition the OFC-048 binding enforces.

**Return:** the `previous binding:` line, both folder-count lines, and `RUN06 BINDING RESTORED`, or the first STOP.

## 3. Renewed Step F release — sign only after `RUN06 BINDING RESTORED`

> **FOUNDER RELEASE — OFC-053 / Run 06 Step F (renewal)**
> The OFC-052 Step F release was consumed by a pre-connectivity integrity STOP: no credentials were entered and no GET request was made. The D11R report binding has been restored and verified (SHA-256 `8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842`, adopted digest `6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b`). I authorize **one** authenticated read-only Alpaca Paper feasibility refresh for BTC/USD at implementation `feed27281feeb524b082d7e1fba2af626c9a34d3`, profile OFC-014-B, 20 bp headroom, checked against the adopted digest. Single invocation; consumed by its run or by any STOP. Preserve the original D11R report and account-bound journal. GET requests only. No orders, recovery, D13 or pre-START authority. Activation NONE.
> Signed: __________ UTC: __________

## 4. Then run Step F

Use the unchanged [OFC-052 §2 block](FOUNDER_OFC052_RUN06_STEP_F.md), in the same window, immediately. The expected output and stop conditions are unchanged. Deadline: 23:00 UTC 2026-12-04 (18:00 US Eastern).
