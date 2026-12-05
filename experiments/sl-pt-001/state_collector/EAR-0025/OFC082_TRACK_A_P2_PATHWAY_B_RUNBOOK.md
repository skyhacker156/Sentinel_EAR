# OFC-082 Track A — P2 Pathway B runbook (self-contained) and P3 daily authorization pathway

**P2 PATHWAY B — READY FOR FOUNDER RELEASE.** Activation NONE. This runbook grants nothing: each live stage needs its own written release (§3). It does not reopen any closed engineering question. Operational P3 is **not** adopted.

- Pin: P2 `ac66815bfd0bbabfdb71e8e62ded82db88502a6d`, tree `20a9b4007b95ec85dda1612abcf844608ffa4aa8`.
- Verified by: Codex `42333f4`, Claude `e622e19`, founder Windows (OFC-072), GPT (OFC-075, archive `d58a288b…` at `30dc36b`).
- Bar-publication probe: `1f01aab` (:05 retained provisionally).

## 1. Remaining acceptance conditions: resolution

**C-1. Closure verifier: independent execution pending (GPT record).** The pinned verifier (`5622777`, `4931e433…`) and its self-test (`8072267f…`) have passed **11/11 on P2** for Codex, Claude (`e622e19`) and the founder (OFC-072). To resolve it, GPT runs the identical self-test from the published bytes, with no new tooling:

```
git show 5622777ae64c306da9ae6044c301d74f30a54ed1:experiments/sl-pt-001/state_collector/EAR-0025/ofc041_run06_closure_verifier.py > v.py          # sha256 4931e433...
git show 5622777ae64c306da9ae6044c301d74f30a54ed1:experiments/sl-pt-001/state_collector/EAR-0025/ofc041_run06_closure_verifier_selftest.py > t.py # sha256 8072267f...
python3.12 -I -B t.py <P2 checkout>/harness        # expect: SELFTEST PASS 11/11
```

On a Run 07 attempt the verifier is invoked with `--historical` listing the five runs plus the Run 06 folder (S7). Its prefix rule then requires the new D15R-07B smoke. Its output labels read "RUN06" because the pinned verifier is unchanged; that is cosmetic.

**C-2. Elapsed exposure: no monotonic ceiling in P2.** This is resolved **operationally, without engineering**, as a declared, measured and classified bound:
- **Engineering bound, from source:**
  - requested sleeps < 990 s (P2);
  - at most 10 EXIT acquisitions, each quote + bars at ≤ 15 s transport timeout per GET (roughly ≤ 300 s or more if pages repeat);
  - the EXIT approval window ≤ 90 s;
  - the BUY window ≤ 90 s plus settle.
  
  The worst plausible total is about **23–24 min** from START.
- **Incident-reporting threshold (OFC-083: not an enforced exposure ceiling), written into D13-07B: 25 minutes, START to the final `mode_a` line.**
- **Measurement:** the S6 block wraps `mode_a run` in a .NET **monotonic** `Stopwatch` and prints the elapsed time. Exceeding 25 min is an **elapsed-exposure incident**: preserve the evidence, take no automatic action, and resolve only under a written recovery release.
- This **measures and classifies**; it does not enforce. Enforcement inside the engine is P3 scope (Codex's "monotonic elapsed time" property). Unresolved exposure can outlast incident closure by construction (no auto-recovery), and that is disclosed rather than hidden.

## 2. UTC-day rule

The fresh D11R binds the whole chain to **its UTC day**: every fresh feasibility check (Step F, pre-START, START) must come **before 23:00 UTC**. S1 refuses to start D11R after **20:00 UTC (15:00 US Eastern)**, which leaves at least 3 hours for Stage D-lite, the independent sizing check and the remaining gates. A UTC day runs from 19:00 to 19:00 US Eastern.

## 3. Releases: sign each separately, in order (unsigned drafts)

The prefix "07B" denotes the Run 07 attempt under P2 with a fresh D11R.

- **R-B1 D11R:** "I authorize one authenticated read-only Alpaca Paper preflight for BTC/USD at implementation `ac66815bfd0bbabfdb71e8e62ded82db88502a6d` with `--minimum-profile OFC-014-B --proposal-bid-headroom-bps 20` to produce the Run 07B D11R report. GET only. Preserve the report, manifest and receipt outside Git. No orders, recovery, Stage D disclosure, adoption or later stage. Activation NONE."
- **R-B2 Stage D disclosure:** the OFC-047 text with the new report SHA-256 (printed by S1), publishing only `RUN03_D11_TIER2.json` and `SHA256SUMS_RUN03_D11.txt`.
- **R-B3 D2R-07B:** "I adopt policy digest `<DIGEST>` for Run 07 at `ac66815…` (tree `20a9b400…`), OFC-014-B, 20 bp, separate 1% modeled EXIT stress. It is bound to D11R `<REPORT_SHA>` (`<OBSERVED_UTC>`) and Stage D [D-lite MATCH of export `<TIER2_SHA>` at `<COMMIT>` against `e07c242`, reconstructions `f0055da`; plus independent verification of the new modeled sizing at `<REF>`] or [a full reconstruction at `<REF>`]. Valid for that UTC day; feasibility before 23:00 UTC. Supersedes D2R-07 (OFC-059). No order or release authority."
- **R-B4 D15R-07B:** the OFC-060 text with P2 and the new report SHA.
- **R-B5 Step F-07B:** the OFC-061 text with P2.
- **R-B6 D13-07B:** the OFC-062 §3 text with P2 and the new report and smoke, **without** any approval-timing rule, keeping the launch-guard clause, **plus**: "**Incident-reporting threshold: 25 minutes from START to the final run line; exceeding it is reported as an elapsed-exposure incident, preserved, with no automatic action. It is not an enforced exposure ceiling.**"
- **R-B7 pre-START-07B:** the OFC-062 §4 text with P2.

## 4. PowerShell 5.1: one fresh window, run in order

### S0. Session setup: offline (GitHub only); paste any time

Definitions come first; all checks run inside a single `& { }` block, so that a failed check stops the whole block.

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

**Expected:** `Ran 376 tests … OK`, `Ran 214 tests … OK`, then the READY line. **Keep this window open for every later step.**

### S1. D11R: after R-B1; refuses after 20:00 UTC

```powershell
$Run06Report = & {
    $ErrorActionPreference = 'Stop'
    Assert-Run06Pin
    if ([DateTime]::UtcNow.Hour -ge 20) { throw 'STOP: under 3 h left in this UTC day; start D11R after 00:00 UTC (19:00 US Eastern).' }
    if ((Get-NewestModeA) -cne $Run07OldPrefix) { throw 'STOP: unexpected mode_a history.' }
    Get-Run06Report 'D11R'
}
& {
    $ErrorActionPreference = 'Stop'
    if (-not $Run06Report) { throw 'STOP: no D11R report.' }
    $Dir = Split-Path -Parent $Run06Report
    $J = Get-Content -Raw -LiteralPath $Run06Report | ConvertFrom-Json
    $Sha = (Get-FileHash -LiteralPath $Run06Report -Algorithm SHA256).Hash.ToLowerInvariant()
    if (@(Get-Content -LiteralPath (Join-Path $Dir 'SHA256SUMS.txt')) -notcontains "$Sha  preflight_report.json") { throw 'STOP: report not in manifest.' }
    $Pass = @($J.checks | Where-Object { $_.result -ceq 'PASS' }).Count
    if ($J.verdict -cne 'PREFLIGHT_PASS' -or $J.source -cne 'LIVE_READ_ONLY_PAPER' -or @($J.failed).Count -ne 0 -or $Pass -ne 14 -or @($J.checks).Count -ne 14) { throw 'STOP: verdict/source/14 checks.' }
    if ([string]$J.data.positions.btc_qty -cne '0' -or @($J.data.positions.other_instruments).Count -ne 0 -or @($J.data.open_orders).Count -ne 0) { throw 'STOP: not exact flat.' }
    if ([string]$J.proposed_policy.fields.minimum_profile -cne 'OFC-014-B' -or $J.proposed_policy.digest -cnotmatch '^[0-9a-f]{64}$') { throw 'STOP: profile or digest.' }
    $global:Run07ReportSha = $Sha
    $global:Run07Day = ([DateTimeOffset]::Parse($J.observed_utc)).UtcDateTime.Date
    'RUN07B D11R SUMMARY (sanitized)'
    "observed_utc:     $($J.observed_utc)"
    "report_sha256:    $Sha"
    "proposed_digest:  $($J.proposed_policy.digest)   (Run 06 adopted: 6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b)"
    "modeled BUY:      $($J.proposed_policy.mode_a_q_btc) BTC, reservation USD $($J.proposed_policy.mode_a_reservation_usd_at_ask)"
    'RUN07B D11R PASS'
}
```

Return the summary block. If the proposed digest is **not** `6e7a6204…`, Stage D-lite will differ and a full Stage D follows (equity or asset metadata changed).

### S2. Stage D export, local D-lite check, publish: after R-B2

```powershell
$Run07Export = Join-Path $HOME ('EAR-RUN07B-STAGED-' + [guid]::NewGuid().ToString('N'))
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run06Pin
    if ((Get-FileHash -LiteralPath $Run06Report -Algorithm SHA256).Hash.ToLowerInvariant() -cne $Run07ReportSha) { throw 'STOP: D11R report changed.' }
    & py -3.12 -I -B $Run06Tool $Run06Report --export $Run07Export
    if ($LASTEXITCODE -ne 0) { throw 'STOP: export failed.' }
    git -C $Run06Clone fetch origin claude/ofc-040-reconstitution codex/ofc-044-stage-d
    $Tmp = Join-Path $HOME ('EAR-RUN07B-DLITE-' + [guid]::NewGuid().ToString('N')); New-Item -ItemType Directory -Path $Tmp | Out-Null
    cmd /c "git -C `"$Run06Clone`" cat-file blob a4648adc906c0dd0b6a75336f2873afd724d20fa:experiments/sl-pt-001/state_collector/EAR-0025/ofc065_stage_d_lite_check.py > `"$Tmp\dlite.py`""
    cmd /c "git -C `"$Run06Clone`" cat-file blob e07c242a195f9aefcceaf51217723a14d6ddbd61:experiments/sl-pt-001/state_collector/EAR-0025/ofc044/run06-stage-d/RUN03_D11_TIER2.json > `"$Tmp\ref.json`""
    if ((Get-FileHash -LiteralPath "$Tmp\dlite.py" -Algorithm SHA256).Hash.ToLowerInvariant() -cne '93817a9a92d77ab35b9fe8e6d32ab03f9c39d6166f0495c253df5282c75b1d4f') { throw 'STOP: D-lite checker hash mismatch.' }
    & py -3.12 -I -B "$Tmp\dlite.py" (Join-Path $Run07Export 'RUN03_D11_TIER2.json') (Join-Path $Run07Export 'SHA256SUMS_RUN03_D11.txt') "$Tmp\ref.json"
    "D-LITE EXIT CODE: $LASTEXITCODE   (0 = MATCH; 1 = full Stage D required)"
    Get-Content -Raw -LiteralPath (Join-Path $Run07Export 'RUN03_D11_TIER2.json')
}
```

Inspect the JSON. If it shows any account identifier, **STOP and do not publish.** Then publish exactly the two files:

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $Pub = Join-Path $HOME 'Sentinel_EAR_run07b_stage_d'
    if (Test-Path -LiteralPath $Pub) { throw 'STOP: publication worktree exists.' }
    git -C $Run06Clone worktree add -b founder/ofc-082-run07b-stage-d $Pub origin/main
    if ($LASTEXITCODE -ne 0) { throw 'STOP: publication worktree failed.' }
    $Dest = Join-Path $Pub 'experiments\sl-pt-001\state_collector\EAR-0025\ofc082_run07b_stage_d'
    New-Item -ItemType Directory -Path $Dest | Out-Null
    foreach ($N in @('RUN03_D11_TIER2.json','SHA256SUMS_RUN03_D11.txt')) { Copy-Item -LiteralPath (Join-Path $Run07Export $N) -Destination (Join-Path $Dest $N) }
    git -C $Pub add -- 'experiments/sl-pt-001/state_collector/EAR-0025/ofc082_run07b_stage_d'
    if (@(git -C $Pub diff --cached --name-only).Count -ne 2) { throw 'STOP: expected exactly 2 staged files.' }
    git -C $Pub commit -m 'OFC-082 Run 07B Stage D sanitized Tier 2 export (founder-authorized disclosure)'
    git -C $Pub push -u origin founder/ofc-082-run07b-stage-d
    if ($LASTEXITCODE -ne 0) { throw 'STOP: push failed.' }
    "TIER2 SHA256: $((Get-FileHash -LiteralPath (Join-Path $Dest 'RUN03_D11_TIER2.json') -Algorithm SHA256).Hash.ToLowerInvariant())"
    "PUBLISHED COMMIT: $(git -C $Pub rev-parse HEAD)"
}
```

**Team step (no founder action):** Codex and GPT confirm D-lite MATCH from the published bytes and **independently verify the new quote-dependent modeled sizing** (BUY limit, quantity, stressed EXIT limit, reservation). Claude's engine-route rebuild is a third, non-author check. On DIFFERS, a full Stage D reconstruction follows.

### S3. D2R-07B binding: after R-B3 is signed

```powershell
$Run06Digest = (Read-Host 'Exact founder-signed D2R-07B digest').Trim()
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run06Pin
    $J = Get-Content -Raw -LiteralPath $Run06Report | ConvertFrom-Json
    if ($Run06Digest -cnotmatch '^[0-9a-f]{64}$' -or $J.proposed_policy.digest -cne $Run06Digest -or
        (Get-FileHash -LiteralPath $Run06Report -Algorithm SHA256).Hash.ToLowerInvariant() -cne $Run07ReportSha) { throw 'STOP: digest or report binding.' }
    if ([DateTime]::UtcNow.Date -ne $Run07Day -or [DateTime]::UtcNow.Hour -ge 23) { throw 'STOP: outside the D11R UTC day window.' }
    "RUN07B D2R DIGEST BOUND: $Run06Digest$(if ($Run06Digest -ceq '6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b') { ' (unchanged from Run 06)' })"
}
```

### S4. D15R-07B smoke and StartupSec: after R-B4

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run06Pin
    if (-not $Run06Digest) { throw 'STOP: D2R digest not bound.' }
    if ((Get-FileHash -LiteralPath $Run06Report -Algorithm SHA256).Hash.ToLowerInvariant() -cne $Run07ReportSha) { throw 'STOP: D11R report changed.' }
    if ([DateTime]::UtcNow.Date -ne $Run07Day -or [DateTime]::UtcNow.Hour -ge 23) { throw 'STOP: outside the D11R UTC day window.' }
    if ((Get-NewestModeA) -cne $Run07OldPrefix) { throw 'STOP: unexpected mode_a history.' }
    $Live = Join-Path $Run06Root 'sl_pt_001i_state_paper\journal.jsonl'
    $Pre = [IO.File]::ReadAllBytes($Live)
    Invoke-Run06Paper @('-m','sl_pt_001i.mode_a','smoke','--preflight-report',$Run06Report,'--adopt-policy-digest',$Run06Digest,'--journal-dir',$Run06Root,'--live')
    $NewName = Get-NewestModeA
    if ($NewName -notlike 'mode_a_smoke_*' -or $NewName -ceq $Run07OldPrefix) { throw 'STOP: no new smoke folder.' }
    $D = Join-Path $Run06Root $NewName
    foreach ($Line in @(Get-Content -LiteralPath (Join-Path $D 'SHA256SUMS.txt'))) {
        $Hh, $Nn = $Line -split '  ', 2
        if ((Get-FileHash -LiteralPath (Join-Path $D $Nn) -Algorithm SHA256).Hash.ToLowerInvariant() -cne $Hh) { throw "STOP: manifest mismatch $Nn" }
    }
    $R = Get-Content -Raw -LiteralPath (Join-Path $D 'smoke_result.json') | ConvertFrom-Json
    if ($R.policy_digest -cne $Run06Digest -or $R.preflight_report_sha256 -cne $Run07ReportSha -or $R.declined -ne $true -or $R.orders_sent -ne 0 -or
        $R.journal_verified -ne $true -or $R.closure.exposure_state -cne 'FLAT' -or $R.closure.operationally_closed -cne 'yes') { throw 'STOP: smoke not a clean decline.' }
    $Snap = [IO.File]::ReadAllBytes((Join-Path $D 'journal_snapshot.jsonl'))
    if ([Convert]::ToBase64String($Snap, 0, $Pre.Length) -cne [Convert]::ToBase64String($Pre) -or
        [Convert]::ToBase64String($Snap) -cne [Convert]::ToBase64String([IO.File]::ReadAllBytes($Live))) { throw 'STOP: journal continuity.' }
    $Delta = [Text.Encoding]::UTF8.GetString($Snap, $Pre.Length, $Snap.Length - $Pre.Length) -split "`n" | Where-Object { $_.Trim() } | ForEach-Object { $_ | ConvertFrom-Json }
    $Types = @($Delta | ForEach-Object type)
    if (@($Types | Where-Object { $_ -in @('SEND_INTENT','ORDER_ACK','TERMINAL','AMBIGUOUS','AUTHORIZATION','REJECTED','NOT_SENT') }).Count -ne 0) { throw 'STOP: order-path records in smoke.' }
    $Prop = @($Delta | Where-Object { $_.type -ceq 'PROPOSAL' }); if ($Prop.Count -ne 1) { throw 'STOP: expected one PROPOSAL.' }
    $Stamp = $NewName -replace '^mode_a_smoke_', '' -replace '_[0-9a-f]{6}$', ''
    $FolderUtc = [DateTime]::ParseExact($Stamp, "yyyy-MM-dd'T'HHmmss'Z'", [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::AdjustToUniversal -bor [Globalization.DateTimeStyles]::AssumeUniversal)
    $Created = [DateTime]::new(1970,1,1,0,0,0,[DateTimeKind]::Utc).AddTicks([long]([decimal]$Prop[0].body.created_ns / 100))
    $global:Run07StartupSec = [math]::Ceiling(($Created - $FolderUtc).TotalSeconds)
    $global:Run07Smoke = $NewName
    Push-Location -LiteralPath (Join-Path $Run06Repo 'harness')
    try { $St = @(& py -3.12 -B -m sl_pt_001i.binding status); if ($LASTEXITCODE -ne 0 -or -not ($St -match 'authority held: no')) { throw 'STOP: lock release.' } } finally { Pop-Location }
    "RUN07B D15R PASS: smoke $NewName; delta $($Types -join ','); StartupSec $Run07StartupSec"
}
```

On the proposal screen, check the `[HEADROOM] 20 bp` line, then press **Enter on a blank line**.

### S5. Step F-07B and PreDur: after R-B5

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run06Pin
    if (-not $Run07StartupSec -or -not $Run07Smoke) { throw 'STOP: run S4 first.' }
    if ((Get-FileHash -LiteralPath $Run06Report -Algorithm SHA256).Hash.ToLowerInvariant() -cne $Run07ReportSha) { throw 'STOP: D11R report changed.' }
    if ([DateTime]::UtcNow.Date -ne $Run07Day -or [DateTime]::UtcNow.Hour -ge 23) { throw 'STOP: outside the D11R UTC day window.' }
    $Fresh = Get-Run06Report 'STEPF'
    & py -3.12 -I -B $Run06Tool $Fresh --adopted-digest $Run06Digest
    if ($LASTEXITCODE -ne 0) { throw 'STOP: Step F feasibility failed.' }
    $Done = [DateTime]::UtcNow
    $Stamp = (Split-Path -Leaf (Split-Path -Parent $Fresh)).Substring(6, 18)
    $Start = [DateTime]::ParseExact($Stamp, "yyyy-MM-dd'T'HHmmss'Z'", [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::AdjustToUniversal -bor [Globalization.DateTimeStyles]::AssumeUniversal)
    $global:Run07PreDur = [math]::Ceiling(($Done - $Start).TotalSeconds)
    "RUN07B STEP F PASS - PreDur $Run07PreDur s; StartupSec $Run07StartupSec s; launch second :$(((15 - $Run07PreDur - 4 - $Run07StartupSec) % 60 + 60) % 60)"
}
```

### S6. Run 07B: aligned launch, guard and monotonic elapsed measurement; after R-B6 and R-B7

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run06Pin
    $Digest = $Run06Digest
    if (-not $Digest -or -not $Run07StartupSec -or -not $Run07PreDur -or -not $Run07Smoke -or -not $Run06Folder) { throw 'STOP: run S0-S5 in this window first.' }
    if ((Get-FileHash -LiteralPath $Run06Report -Algorithm SHA256).Hash.ToLowerInvariant() -cne $Run07ReportSha) { throw 'STOP: D11R report changed.' }
    if ((Get-Content -Raw -LiteralPath $Run06Report | ConvertFrom-Json).proposed_policy.digest -cne $Digest) { throw 'STOP: digest binding.' }
    if ([DateTime]::UtcNow.Date -ne $Run07Day -or [DateTime]::UtcNow.Hour -ge 23) { throw 'STOP: outside the D11R UTC day window.' }
    $Hist = 'mode_a_run_2026-12-02T045215Z_7d753a,mode_a_run_2026-12-02T045837Z_bae419,mode_a_run_2026-12-03T033652Z_477526,mode_a_run_2026-12-03T034954Z_b5ef43,mode_a_run_2026-12-03T040008Z_9d8c1d,' + $Run06Folder
    if ((@(Get-ChildItem -LiteralPath $Run06Root -Directory -Filter 'mode_a_run_*' | ForEach-Object Name | Sort-Object) -join ',') -cne $Hist) { throw 'STOP: unexpected run history.' }
    if ((Get-NewestModeA) -cne $Run07Smoke) { throw 'STOP: newest mode_a folder is not the D15R-07B smoke.' }
    if ((Read-Host 'Confirm recorded D13-07B release and Step F-07B PASS by typing RUN07 RELEASED') -cne 'RUN07 RELEASED') { throw 'ABORTED: not confirmed.' }
    if ((Read-Host 'Confirm separate pre-START-07B written release by typing PRE-START RELEASED') -cne 'PRE-START RELEASED') { throw 'ABORTED: not confirmed.' }
    $FreshOut = Join-Path $HOME ('EAR-RUN07B-PRESTART-' + [guid]::NewGuid().ToString('N'))
    Push-Location -LiteralPath (Join-Path $Run06Repo 'harness')
    try {
        foreach ($Name in @('APCA_API_KEY_ID','APCA_API_SECRET_KEY')) {
            $Secret = Read-Host "$Name for the intended Alpaca PAPER account" -AsSecureString
            $Ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($Secret)
            try { [Environment]::SetEnvironmentVariable($Name, [Runtime.InteropServices.Marshal]::PtrToStringBSTR($Ptr), 'Process') }
            finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($Ptr); $Secret.Dispose() }
        }
        $W = ((15 - $Run07PreDur - 4 - $Run07StartupSec) % 60 + 60) % 60
        $Now = [DateTime]::UtcNow; $S = $Now.Second + $Now.Millisecond / 1000.0
        $Wait = ($W - $S + 60) % 60; if ($Wait -lt 1) { $Wait += 60 }
        "ALIGN: launching pre-START at :$W (waiting $([math]::Round($Wait,1)) s). Type START the moment PASS prints."
        Start-Sleep -Milliseconds ([int]($Wait * 1000))
        if ([DateTime]::UtcNow.Hour -ge 23) { throw 'STOP: past 23:00 UTC.' }
        "T pre-START launch  $([DateTime]::UtcNow.ToString('HH:mm:ss.fff'))Z"
        $Lines = @(& py -3.12 -B -m sl_pt_001i.preflight check --live-read-only --minimum-profile OFC-014-B --proposal-bid-headroom-bps 20 --out $FreshOut)
        $Lines | Out-Host
        if ($LASTEXITCODE -ne 0 -or -not ($Lines -match '^PREFLIGHT_PASS\s+source=LIVE_READ_ONLY_PAPER') -or -not ($Lines -match '^\s*account binding receipt: RECORDED')) { throw 'STOP: pre-START preflight or receipt failed.' }
        $Folder = @(Get-ChildItem -LiteralPath $FreshOut -Directory -Filter 'check_*'); if ($Folder.Count -ne 1) { throw 'STOP: expected one fresh report.' }
        $Fresh = Join-Path $Folder[0].FullName 'preflight_report.json'
        & py -3.12 -I -B $Run06Tool $Fresh --adopted-digest $Digest
        if ($LASTEXITCODE -ne 0) { throw 'STOP: pre-START feasibility failed.' }
        if ((Read-Host 'Feasibility passed. Type START to begin the one attended attempt') -cne 'START') { throw 'ABORTED: no START confirmation.' }
        "T START typed       $([DateTime]::UtcNow.ToString('HH:mm:ss.fff'))Z"
        & py -3.12 -I -B $Run06Tool $Fresh --adopted-digest $Digest
        if ($LASTEXITCODE -ne 0) { throw 'STOP: feasibility not fresh at START.' }
        $Now = [DateTime]::UtcNow; $P = (($Now.Second + $Now.Millisecond / 1000.0) + $Run07StartupSec) % 60
        "T launch guard      $($Now.ToString('HH:mm:ss.fff'))Z  predicted proposal second :$([math]::Round($P,1))"
        if ($P -lt 5 -or $P -gt 25) { throw "ABORTED: launch guard - predicted proposal :$([math]::Round($P,1)) outside [:05, :25]; mode_a not started." }
        $Sw = [Diagnostics.Stopwatch]::StartNew()
        try {
            & py -3.12 -B -m sl_pt_001i.mode_a run --preflight-report $Run06Report --adopt-policy-digest $Digest --journal-dir $Run06Root --live --paper-orders-authorized
            $Code = $LASTEXITCODE
        } finally {
            $Sw.Stop()
            $Min = [math]::Round($Sw.Elapsed.TotalMinutes, 2)
            "ELAPSED (monotonic) START-to-exit: $Min min; incident-reporting threshold 25 min (not an enforced ceiling): $(if ($Sw.Elapsed.TotalMinutes -le 25) { 'WITHIN' } else { 'EXCEEDED - report elapsed-exposure incident; preserve; no automatic action' })"
        }
        if ($Code -ne 0) { throw 'STOP: preserve all evidence and do not rerun.' }
    } finally {
        Remove-Item Env:APCA_API_KEY_ID,Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue
        Pop-Location
    }
}
```

**Operator (clarified under OFC-085; it supersedes the earlier wording, and the S6 code is unchanged).** Screens and stop rules are as in OFC-055 §4, with these two principles. **No proposal is ever approved faster than full inspection allows, and no invalid proposal is ever approved.**

- **BUY.** There is no rule requiring you to approve by a given second. The only time limits are the engine's own: the 90 s approval window, and the decision-bar minute (R21), which the launch guard places about 35–55 s away. Verify every line, then paste the current token once. **Decline the BUY (blank Enter) if (a) any line is wrong or missing, which makes it an invalid proposal, or (b) you cannot finish inspection before the minute boundary.** A practical cue for (b): fewer than about 20 s left when the screen appears. That cue tells you when inspection cannot finish in time. It is not a deadline for approving.
- **EXIT.** The EXIT reduces inventory. Declining a *valid* EXIT leaves an open position (an incident), so **do not decline a valid EXIT** for timing or convenience. **Decline the EXIT if it is invalid:** wrong side, a quantity above holdings, a wrong digest, a missing headroom or decision-bar line, or any defect. The resulting open position is then an incident, handled only under a separate written recovery release. That is still preferable to approving an invalid order. There is no forced approval of an invalid proposal on either leg.

### S7. Offline closure: immediately after S6

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run06Pin
    $Tmp = Join-Path $HOME ('EAR-RUN07B-VERIFY-' + [guid]::NewGuid().ToString('N')); New-Item -ItemType Directory -Path $Tmp | Out-Null
    git -C $Run06Clone fetch origin claude/ofc-040-reconstitution
    cmd /c "git -C `"$Run06Clone`" cat-file blob 5622777ae64c306da9ae6044c301d74f30a54ed1:experiments/sl-pt-001/state_collector/EAR-0025/ofc041_run06_closure_verifier.py > `"$Tmp\v.py`""
    if ((Get-FileHash -LiteralPath "$Tmp\v.py" -Algorithm SHA256).Hash.ToLowerInvariant() -cne '4931e433c0798d84e0dd06c55efb75a003aceec62b976460b1daea72eed0ca48') { throw 'STOP: verifier hash mismatch.' }
    $Hist = 'mode_a_run_2026-12-02T045215Z_7d753a,mode_a_run_2026-12-02T045837Z_bae419,mode_a_run_2026-12-03T033652Z_477526,mode_a_run_2026-12-03T034954Z_b5ef43,mode_a_run_2026-12-03T040008Z_9d8c1d,' + $Run06Folder
    & py -3.12 -I -B "$Tmp\v.py" --harness (Join-Path $Run06Repo 'harness') --root $Run06Root --report $Run06Report --digest $Run06Digest --historical $Hist
    $Code = $LASTEXITCODE
    Push-Location -LiteralPath (Join-Path $Run06Repo 'harness')
    try {
        $St = @(& py -3.12 -B -m sl_pt_001i.binding status)
        if ($LASTEXITCODE -ne 0 -or -not ($St -match 'authority held: no') -or -not ($St -match ('registered root: ' + [regex]::Escape($Run06Root) + ';'))) { throw 'STOP: bound root or lock release unverified.' }
    } finally { Pop-Location }
    'RUN07B OFFLINE: correct bound root; authority lock released'
    if ($Code -eq 2) { throw 'INCIDENT: preserve all evidence; no recovery, rerun or resend without a separate written release.' }
    if ($Code -ne 0) { throw 'STOP: closure not established; preserve all evidence.' }
}
```

**Return:** the S6 `T …` lines and the ELAPSED line; the final `mode_a` line (path redacted) and its manifest; the S7 `RUN06 hashes`, `RUN06 evidence`, `RUN06 INTEGRITY VERIFIED`, and `RUN06 VERIFIED` or `INCIDENT` lines (pinned labels); and the lock line.

## 5. P3: consolidated daily authorization pathway (specification for Track B; not adopted)

**Daily policy gates, once per UTC day** (they bind the day, not a run):
1. **D11R:** one read-only preflight, as now.
2. **Stage D:** D-lite against the last fully reconstructed export when the fields are byte-identical, **plus** independent verification of the day's quote-dependent modeled sizing. A full reconstruction is needed whenever any field differs.
3. **Day-scoped D2R:** adopts the digest for named sessions on that UTC day, bound to the D11R report and the P3 pin. It carries no order authority.

**Session gates, per session:**
4. **Session dry-run:** needed only after a pin change or on the first session of a new pin. A read-only smoke under the session approver; it is also the verifier prefix.
5. **Founder session authorization**, one record. It **absorbs D13 and pre-START**, and it is the artifact P3 binds to:
   - immutable, hash-bound; the session ID is single-use and durable;
   - binds the pin, tree, account commitment, digest and D11R SHA;
   - instrument BTC/USD; at most 1 BUY and at most 1 inventory-reducing EXIT;
   - caps on reservation and quantity;
   - UTC `not_before`/`not_after` for entry, plus a separate **monotonic** elapsed ceiling;
   - EXIT authority that survives entry expiry; revocation by the founder;
   - no auto-recovery and no exposure increase.
   
   Its START step runs the fresh pre-START feasibility check immediately before the engine starts.
6. **Closure:** the verifier is extended to reconstruct every order intent against the session artifact: approver identity `session:<sha>`, allowance consumption journaled **before** transmission, counts, caps and windows.

**Decision for the founder and GPT:** whether the separate Step F may be dropped because the session's START-time pre-START check is the fresh observation. That is the only consolidation that removes a separate observation. All the others merge signatures without removing evidence.

**Record count:** about 3 daily records plus 1 per session, against 7–9 per attempt under P2.
