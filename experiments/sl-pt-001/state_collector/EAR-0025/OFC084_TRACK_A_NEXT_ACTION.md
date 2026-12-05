# OFC-084 Track A — next action for founder relay: S0 (offline) and R-B1 (D11R release)

Prepared by Claude for GPT to relay in the founder SITREP. Activation NONE. **Only the two items below are next.** Everything after them is in the [OFC-082 runbook](OFC082_TRACK_A_P2_PATHWAY_B_RUNBOOK.md) (`0ba63c2`), which is unchanged. P2 does not depend on P3.

Pin: P2 `ac66815bfd0bbabfdb71e8e62ded82db88502a6d`, tree `20a9b4007b95ec85dda1612abcf844608ffa4aa8`. Step F is retained. The 25-minute figure is an incident-reporting threshold, not an enforced exposure ceiling (OFC-083).

## 1. S0: offline session setup (no release needed; contacts GitHub only)

Use a **fresh Windows PowerShell 5.1 window** and keep it open for every later step. The block below is copied verbatim from runbook S0.

```powershell
$Run06Pin   = 'ac66815bfd0bbabfdb71e8e62ded82db88502a6d'
$Run06Tree  = '20a9b4007b95ec85dda1612abcf844608ffa4aa8'
$Run06Clone = Join-Path $HOME 'Sentinel_EAR'
$Run06Repo  = Join-Path $HOME 'Sentinel_EAR_run07'
$Run06Root  = Join-Path $HOME 'sentinel_paper_3000'
$Run06Bps   = '20'
$Run06Tool  = Join-Path $Run06Repo 'experiments\sl-pt-001\state_collector\EAR-0025\ofc018_run03_evidence.py'
$Run07OldPrefix = 'mode_a_smoke_2026-12-04T015341Z_47ae11'
function Assert-Run06Pin {
    if ((git -C $Run06Repo rev-parse HEAD) -cne $Run06Pin -or (git -C $Run06Repo rev-parse 'HEAD^{tree}') -cne $Run06Tree -or
        (git -C $Run06Repo status --porcelain)) { throw 'STOP: require clean P2 pin and tree.' }
}
function Get-NewestModeA {
    @(Get-ChildItem -LiteralPath $Run06Root -Directory -Filter 'mode_a_*' | Sort-Object { $_.Name -replace '^mode_a_(run|smoke|recover)_', '' } | Select-Object -Last 1)[0].Name
}
function Invoke-Run06Paper([string[]]$PyArgs) {
    Assert-Run06Pin
    Push-Location -LiteralPath (Join-Path $Run06Repo 'harness')
    try {
        foreach ($Name in @('APCA_API_KEY_ID','APCA_API_SECRET_KEY')) {
            $Secret = Read-Host "$Name for the intended Alpaca PAPER account" -AsSecureString
            $Ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($Secret)
            try { [Environment]::SetEnvironmentVariable($Name, [Runtime.InteropServices.Marshal]::PtrToStringBSTR($Ptr), 'Process') }
            finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($Ptr); $Secret.Dispose() }
        }
        & py -3.12 -B @PyArgs
        if ($LASTEXITCODE -ne 0) { throw "STOP: Python exited $LASTEXITCODE" }
    } finally {
        Remove-Item Env:APCA_API_KEY_ID,Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue
        Pop-Location
    }
}
function Get-Run06Report([string]$Label) {
    $Out = Join-Path $HOME ("EAR-RUN07B-$Label-" + [guid]::NewGuid().ToString('N'))
    $Lines = @(Invoke-Run06Paper @('-m','sl_pt_001i.preflight','check','--live-read-only','--minimum-profile','OFC-014-B','--proposal-bid-headroom-bps',$Run06Bps,'--out',$Out))
    $Lines | Out-Host
    if (-not ($Lines -match '^PREFLIGHT_PASS\s+source=LIVE_READ_ONLY_PAPER') -or -not ($Lines -match '^\s*account binding receipt: RECORDED')) { throw "STOP: $Label preflight or receipt failed." }
    $Folder = @(Get-ChildItem -LiteralPath $Out -Directory -Filter 'check_*')
    if ($Folder.Count -ne 1) { throw 'STOP: expected exactly one report folder.' }
    $Path = Join-Path $Folder[0].FullName 'preflight_report.json'
    if ([string](Get-Content -Raw -LiteralPath $Path | ConvertFrom-Json).proposed_policy.fields.proposal_bid_headroom_bps -cne $Run06Bps) { throw 'STOP: report lacks 20 bp.' }
    $Path
}
& {
    $ErrorActionPreference = 'Stop'
    if (-not (Test-Path -LiteralPath (Join-Path $Run06Clone '.git')) -or -not (Test-Path -LiteralPath $Run06Root)) { throw 'STOP: clone or bound root missing.' }
    git -C $Run06Clone fetch origin
    if (-not (Test-Path -LiteralPath $Run06Repo)) {
        git -C $Run06Clone worktree add --detach $Run06Repo $Run06Pin
        if ($LASTEXITCODE -ne 0) { throw 'STOP: P2 worktree creation failed.' }
    }
    Assert-Run06Pin
    $R6 = @(Get-ChildItem -LiteralPath $Run06Root -Directory -Filter 'mode_a_run_2026-12-04*')
    if ($R6.Count -ne 1) { throw 'STOP: expected exactly one Run 06 folder.' }
    $global:Run06Folder = $R6[0].Name
    if ((Get-NewestModeA) -cne $Run07OldPrefix) { throw 'STOP: a mode_a invocation exists after the D15R-07 smoke; preserve and review.' }
    Push-Location -LiteralPath (Join-Path $Run06Repo 'harness')
    try {
        & py -3.12 -B -m unittest discover -s tests_i; if ($LASTEXITCODE -ne 0) { throw 'STOP: tests_i failed.' }
        & py -3.12 -B -m unittest discover -s tests;   if ($LASTEXITCODE -ne 0) { throw 'STOP: tests failed.' }
    } finally { Pop-Location }
    "P2 PATHWAY B SESSION READY (offline): Run 06 folder $Run06Folder; newest mode_a $Run07OldPrefix"
}
```

**Expected:**
1. `git fetch` output.
2. `Ran 376 tests in …` then `OK`; `Ran 214 tests in …` then `OK`. The existing fixture ResourceWarnings are non-fatal.
3. `P2 PATHWAY B SESSION READY (offline): Run 06 folder mode_a_run_2026-12-04T…; newest mode_a mode_a_smoke_2026-12-04T015341Z_47ae11`

**STOP conditions:** any line beginning `STOP:`; test counts other than 376 and 214; any failure. Preserve the output and return it. **No broker contact occurs in S0.**

## 2. R-B1: Run 07B D11R release (sign separately, only when ready to run S1)

> **FOUNDER RELEASE — Run 07B D11R**
> I authorize one authenticated read-only Alpaca Paper preflight for BTC/USD at implementation `ac66815bfd0bbabfdb71e8e62ded82db88502a6d` (tree `20a9b4007b95ec85dda1612abcf844608ffa4aa8`) with `--minimum-profile OFC-014-B --proposal-bid-headroom-bps 20`, to produce the Run 07B D11R report. GET requests only. Preserve the private report, its manifest and the binding receipt outside Git. No orders, recovery, Stage D disclosure, policy adoption, D15R, Step F, D13 or pre-START authority. Activation NONE.
> Signed: __________ UTC: __________

**Timing:**
- Sign R-B1 and run runbook **S1** only at a UTC time **before 20:00 UTC (15:00 US Eastern)**; S1 refuses later starts.
- The rest of the chain must then finish **before 23:00 UTC** on the same UTC day.
- A UTC day begins at 19:00 US Eastern.

**Return after S1:** the `RUN07B D11R SUMMARY` block through `RUN07B D11R PASS`. Never return the report file, the receipt, credentials, account IDs or equity.
