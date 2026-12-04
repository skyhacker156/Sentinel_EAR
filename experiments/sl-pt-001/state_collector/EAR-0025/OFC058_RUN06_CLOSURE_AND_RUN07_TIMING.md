# OFC-058 — Run 06 closure and Run 07 minute-alignment pathway

**RUN 06 CLOSED — VERIFIED NO_ENTRY. RUN 07 TIMING REMEDY READY (operator-level; no implementation change).** Activation NONE. No Run 07 release.

## 1. Run 06 closure: founder-observed verifier return, relayed in OFC-058

The OFC-041 §H verifier returned **RUN06 VERIFIED: NO_ENTRY**:
- artifact integrity and journal continuity verified;
- zero SEND_INTENT and zero fills;
- exact flat;
- authority lock released.

The sole authorization kill was **`decision bar superseded or unavailable (R21)`**. No R4, headroom or modeled-EXIT-floor refusal was recorded. The OFC-055 D13 and pre-START releases are **consumed**.

| D-2 evidence | Value |
| --- | --- |
| Proposal created | 2026-12-04T01:41:50.960Z, **9.040 s before the minute rollover** |
| Approval | 01:42:16.994Z (26.034 s after proposal; 16.994 s into the next minute) |
| Proposal bid / refreshed bid | 52802.075 / 52761.49 |
| Bid move | −7.686 bp; 12.314 bp of 20 bp headroom remaining; minimum send bid 52696.47085 |
| Refreshed quote age at check | 389 ms |

Claude re-derived the move, the remaining headroom, the minimum send bid and the 9.040 s from the relayed values. All agree.

**Mechanism (pinned source, `live_market.bar_t`):** at send time the engine re-queries bars up to the current minute and takes the newest bar whose start + 60 s ≤ now. Once the clock passed 01:42:00 and the 01:41 bar was published, the newest completed bar was 01:41. That is not the approved 01:40, so R21 refused. **That is the gate doing its job.** No approval latency would have succeeded with 9 s left in the minute.

**Pattern across attempts** (from the recorded closures):

| Run | Proposal second | Approval latency | Crossed minute before send? | R21 |
| --- | --- | --- | --- | --- |
| 04 | :55.8 | 51.0 s | yes | refused |
| 05 | :10.2 | 14.3 s | no | passed (refused later at the EXIT floor, since remedied by 20 bp) |
| 06 | :50.96 | 26.0 s | yes | refused |

**Claim boundary.** Run 06 is an **operational timing failure**, not a market-feasibility failure. The single observation shows the 20 bp headroom absorbing a 7.7 bp proposal-to-send move with 12.3 bp to spare. Under the pre-OFC-038 sizing (about 0.04 bp of headroom on the Stage D fixture), that move would have hit the modeled EXIT floor. That is one observation; no general claim follows. The OFC-055 guide said to decline a proposal within about 15 s of the next minute boundary. This proposal arrived with 9 s left. The rule was right, but a decline would also have ended at NO_ENTRY. **The real defect is proposal placement, not approval.**

## 2. Remedy: operator-level minute alignment (no code change, every gate unchanged)

**Requirement:** proposal second *p* plus approval latency *a* plus send overhead must finish before the next minute boundary. Also, *p* must not be so early that the newest bar is not yet published (that is an R21 risk the other way). Target *p* ∈ **[:05, :25]**, centred on **:15**. That leaves about 35–55 s for approval, so 26 s works with margin. **No faster approval is required.**

**Lever:** in first-contact mode, `mode_a run` proposes immediately on startup, exactly once. The proposal second is therefore set by when the chain starts: preflight → checker → human START → checker → mode_a startup. The operator controls the chain's start, and the startup leg can be **measured**.

Three additions, all in PowerShell. None touches `feed272`, the digest, R21, R4, freshness, headroom or approval.
1. **Calibration (measured, not assumed).**
   - The D15R-07 smoke measures `StartupSec`: smoke-folder UTC second to `PROPOSAL.created_ns`. This is the same `build_engine` → binding → resync → quote → bar → propose path.
   - The Step F-07 block measures `PreDur`: preflight start (check-folder UTC second) to checker PASS.
   - Folder names have one-second resolution, so each value overstates by under 1 s, which is conservative.
2. **Alignment wait** before the pre-START preflight, after the credentials are entered. The block sleeps until UTC second *W* = (15 − PreDur − H − StartupSec) mod 60, with H = 4 s nominal START latency, then launches the preflight. Waiting **before** the evidence is produced does not age any evidence.
3. **Launch guard** immediately before `mode_a run`, after both checker passes. It predicts *p* = now + StartupSec. If *p* mod 60 ∉ [5, 25], it **ABORTs before mode_a starts**. That gives no proposal, no journal entry and no broker order call; the D15R-07 prefix stays valid. There is **no waiting** after the feasibility checks (OFC-034 rule).

What the guard ABORT costs: under the Run 07 D13 wording, any ABORT or STOP consumes D13 and pre-START. Because nothing in `mode_a` ran, D2R-07, D15R-07 and Step F-07 evidence stay as they were, and only D13 and pre-START need renewal (founder decision). It turns an R21 that is predictable before launch into a clean, cheap no-launch.

**Residual (stated, not hidden):** the human START latency is not controlled. If it exceeds about H + 10 s, the guard aborts. Bar publication timing at the start of a minute is not under our control; the :05 lower bound covers that. The OFC-042 analysis by Codex may refine the numbers. This procedure needs none.

## 3. Shortest compliant Run 07 pathway (same UTC day as D11R: before 23:00 UTC / 18:00 US Eastern, 2026-12-04)

The pin, digest, D11R report (`8824b5cb…`, still same-UTC-day eligible) and Stage D records **carry forward unchanged**. There is no new D11R, Stage D or reconstruction.

| # | Gate | Why |
| --- | --- | --- |
| 1 | **D2R-07**: written extension of digest `6e7a6204…` to Run 07 | OFC-050 limited adoption to Run 06 |
| 2 | **D15R-07**: one read-only calibration smoke (release) | Measures StartupSec. It also becomes the post-Run-06 prefix that the closure verifier requires (newest snapshot is now Run 06's), so no verifier change is needed |
| 3 | **Step F-07** (release) | Fresh feasibility per attempt (precedent); measures PreDur |
| 4 | **D13-07 + pre-START-07** (releases) | Aligned execution block below |
| 5 | Offline closure | §H verifier with `--historical` including the Run 06 folder |

Alternative not chosen: skip D15R-07 per the OFC-035 carry-forward precedent and patch the verifier to accept a run-folder prefix. That costs a tooling change and loses the startup calibration. The smoke costs about 2 minutes and one release.

### Release drafts (unsigned)

- **D2R-07:** "I extend adoption of policy digest `6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b` (OFC-050; Stage D `e07c242`, reconstructions `f0055da`) to **Run 07**, using the same D11R report `8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842`, valid for UTC day 2026-12-04 only, with fresh feasibility before 23:00 UTC. No order, broker, recovery or release authority."
- **D15R-07:** "I authorize one read-only deliberate-decline calibration smoke for Run 07 at `feed27281feeb524b082d7e1fba2af626c9a34d3` and digest `6e7a6204…da6b`, with the D11R report and bound root. No order, recovery, Step F, D13 or pre-START authority."
- **Step F-07:** "I authorize one Run 07 Step F read-only feasibility refresh at `feed272`, OFC-014-B, 20 bp, against digest `6e7a6204…da6b`. Single invocation; consumed by execution or any STOP. GET only. No orders, D13 or pre-START."
- **D13-07:** the OFC-055 text with "Run 07", plus: "**The aligned launch block's timing guard may abort before `mode_a` starts; any ABORT or STOP consumes this release. No rerun.**"
- **Pre-START-07:** the OFC-055 text with "Run 07".

## 4. PowerShell 5.1: same restored window (the `$Run06Report` / `$Run06Digest` bindings stay valid)

### 4a. D15R-07 calibration smoke: after D2R-07 and the D15R-07 release

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run06Pin
    if ($Run06Digest -cne '6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b') { throw 'STOP: digest not bound.' }
    if ((Get-FileHash -LiteralPath $Run06Report -Algorithm SHA256).Hash.ToLowerInvariant() -cne '8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842') { throw 'STOP: D11R binding differs.' }
    if ([DateTime]::UtcNow.Date -ne [DateTime]'2026-12-04' -or [DateTime]::UtcNow.Hour -ge 23) { throw 'STOP: outside the D11R UTC day window.' }
    $R6 = @(Get-ChildItem -LiteralPath $Run06Root -Directory -Filter 'mode_a_run_2026-12-04*')
    if ($R6.Count -ne 1) { throw 'STOP: expected exactly one Run 06 folder.' }
    $Newest = @(Get-ChildItem -LiteralPath $Run06Root -Directory -Filter 'mode_a_*' | Sort-Object { $_.Name.Substring($_.Name.IndexOf('_2026') + 1) } | Select-Object -Last 1)
    if ($Newest[0].Name -cne $R6[0].Name) { throw 'STOP: newest mode_a folder is not Run 06.' }
    $global:Run06Folder = $R6[0].Name
    $Live = Join-Path $Run06Root 'sl_pt_001i_state_paper\journal.jsonl'
    $Pre = [IO.File]::ReadAllBytes($Live)
    Invoke-Run06Paper @('-m','sl_pt_001i.mode_a','smoke','--preflight-report',$Run06Report,'--adopt-policy-digest',$Run06Digest,'--journal-dir',$Run06Root,'--live')
    $New = @(Get-ChildItem -LiteralPath $Run06Root -Directory -Filter 'mode_a_smoke_2026-12-04*' | Where-Object { $_.Name.Substring($_.Name.IndexOf('_2026') + 1) -gt $Newest[0].Name.Substring($Newest[0].Name.IndexOf('_2026') + 1) })
    if ($New.Count -ne 1) { throw 'STOP: expected exactly one new smoke folder.' }
    $D = $New[0].FullName
    foreach ($Line in @(Get-Content -LiteralPath (Join-Path $D 'SHA256SUMS.txt'))) {
        $H, $N = $Line -split '  ', 2
        if ((Get-FileHash -LiteralPath (Join-Path $D $N) -Algorithm SHA256).Hash.ToLowerInvariant() -cne $H) { throw "STOP: manifest mismatch $N" }
    }
    $R = Get-Content -Raw -LiteralPath (Join-Path $D 'smoke_result.json') | ConvertFrom-Json
    if ($R.policy_digest -cne $Run06Digest -or $R.declined -ne $true -or $R.orders_sent -ne 0 -or $R.journal_verified -ne $true -or
        $R.closure.exposure_state -cne 'FLAT' -or $R.closure.operationally_closed -cne 'yes') { throw 'STOP: smoke not a clean decline.' }
    $Snap = [IO.File]::ReadAllBytes((Join-Path $D 'journal_snapshot.jsonl'))
    if ([Convert]::ToBase64String($Snap, 0, $Pre.Length) -cne [Convert]::ToBase64String($Pre) -or
        [Convert]::ToBase64String($Snap) -cne [Convert]::ToBase64String([IO.File]::ReadAllBytes($Live))) { throw 'STOP: journal continuity mismatch.' }
    $Delta = [Text.Encoding]::UTF8.GetString($Snap, $Pre.Length, $Snap.Length - $Pre.Length) -split "`n" | Where-Object { $_.Trim() } | ForEach-Object { $_ | ConvertFrom-Json }
    $Types = @($Delta | ForEach-Object type)
    if (@($Types | Where-Object { $_ -in @('SEND_INTENT','ORDER_ACK','TERMINAL','AMBIGUOUS','AUTHORIZATION','REJECTED','NOT_SENT') }).Count -ne 0) { throw 'STOP: order-path records in smoke delta.' }
    $Prop = @($Delta | Where-Object { $_.type -ceq 'PROPOSAL' })
    if ($Prop.Count -ne 1) { throw 'STOP: expected exactly one PROPOSAL.' }
    $Stamp = $New[0].Name.Substring($New[0].Name.IndexOf('_2026') + 1, 18)
    $FolderUtc = [DateTime]::ParseExact($Stamp, "yyyy-MM-dd'T'HHmmss'Z'", [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::AdjustToUniversal -bor [Globalization.DateTimeStyles]::AssumeUniversal)
    $Created = [DateTime]::new(1970,1,1,0,0,0,[DateTimeKind]::Utc).AddTicks([long]([decimal]$Prop[0].body.created_ns / 100))
    $global:Run07StartupSec = [math]::Ceiling(($Created - $FolderUtc).TotalSeconds)
    Push-Location -LiteralPath (Join-Path $Run06Repo 'harness')
    try {
        $Status = @(& py -3.12 -B -m sl_pt_001i.binding status)
        if ($LASTEXITCODE -ne 0 -or -not ($Status -match 'authority held: no')) { throw 'STOP: lock release unverified.' }
    } finally { Pop-Location }
    "RUN07 D15R PASS: smoke $($New[0].Name); delta $($Types -join ','); StartupSec $global:Run07StartupSec (folder $Stamp -> proposal $($Created.ToString('HH:mm:ss.fff')))"
}
```

At the proposal screen, confirm the `[HEADROOM] 20 bp` line, then press **Enter on a blank line**.

### 4b. Step F-07: after its release; also measures PreDur

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run06Pin
    if ($Run06Digest -cne '6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b') { throw 'STOP: digest not bound.' }
    if ((Get-FileHash -LiteralPath $Run06Report -Algorithm SHA256).Hash.ToLowerInvariant() -cne '8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842') { throw 'STOP: D11R binding differs.' }
    if ([DateTime]::UtcNow.Date -ne [DateTime]'2026-12-04' -or [DateTime]::UtcNow.Hour -ge 23) { throw 'STOP: outside the D11R UTC day window.' }
    if (-not $Run07StartupSec) { throw 'STOP: run the D15R-07 calibration first.' }
    $Fresh = Get-Run06Report 'STEPF07'
    & py -3.12 -I -B $Run06Tool $Fresh --adopted-digest $Run06Digest
    if ($LASTEXITCODE -ne 0) { throw 'STOP: Run 07 Step F feasibility failed.' }
    $Done = [DateTime]::UtcNow
    $Stamp = (Split-Path -Leaf (Split-Path -Parent $Fresh)).Substring(6, 18)
    $Start = [DateTime]::ParseExact($Stamp, "yyyy-MM-dd'T'HHmmss'Z'", [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::AdjustToUniversal -bor [Globalization.DateTimeStyles]::AssumeUniversal)
    $global:Run07PreDur = [math]::Ceiling(($Done - $Start).TotalSeconds)
    "RUN07 STEP F PASS - PreDur $global:Run07PreDur s; StartupSec $Run07StartupSec s"
}
```

### 4c. Run 07 aligned execution: after D13-07 and pre-START-07

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run06Pin
    $Digest = '6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b'
    if ($Run06Digest -cne $Digest) { throw 'STOP: adopted digest not bound.' }
    if ((Get-FileHash -LiteralPath $Run06Report -Algorithm SHA256).Hash.ToLowerInvariant() -cne '8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842') { throw 'STOP: D11R binding differs.' }
    $D11 = Get-Content -Raw -LiteralPath $Run06Report | ConvertFrom-Json
    if ($D11.proposed_policy.digest -cne $Digest -or ([DateTimeOffset]::Parse($D11.observed_utc)).UtcDateTime.Date -ne [DateTime]::UtcNow.Date) { throw 'STOP: D11R ineligible (same UTC day).' }
    if ([DateTime]::UtcNow.Hour -ge 23) { throw 'STOP: past 23:00 UTC.' }
    if (-not $Run07StartupSec -or -not $Run07PreDur -or -not $Run06Folder) { throw 'STOP: run 4a and 4b in this window first.' }
    $Hist = 'mode_a_run_2026-12-02T045215Z_7d753a,mode_a_run_2026-12-02T045837Z_bae419,mode_a_run_2026-12-03T033652Z_477526,mode_a_run_2026-12-03T034954Z_b5ef43,mode_a_run_2026-12-03T040008Z_9d8c1d,' + $Run06Folder
    $Prior = @(Get-ChildItem -LiteralPath $Run06Root -Directory -Filter 'mode_a_run_*' | ForEach-Object { $_.Name } | Sort-Object)
    if (($Prior -join ',') -cne $Hist) { throw 'STOP: unexpected order-capable run history.' }
    $Newest = @(Get-ChildItem -LiteralPath $Run06Root -Directory -Filter 'mode_a_*' | Sort-Object { $_.Name.Substring($_.Name.IndexOf('_2026') + 1) } | Select-Object -Last 1)
    if ($Newest[0].Name -notlike 'mode_a_smoke_2026-12-04*') { throw 'STOP: newest mode_a folder is not the D15R-07 smoke.' }
    if ((Read-Host 'Confirm recorded Run 07 D13 release and Step F-07 PASS by typing RUN07 RELEASED') -cne 'RUN07 RELEASED') { throw 'ABORTED: not confirmed.' }
    if ((Read-Host 'Confirm separate pre-START written release by typing PRE-START RELEASED') -cne 'PRE-START RELEASED') { throw 'ABORTED: not confirmed.' }
    $FreshOut = Join-Path $HOME ('EAR-RUN07-PRESTART-' + [guid]::NewGuid().ToString('N'))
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
        "ALIGN: launching pre-START at :$W (waiting $([math]::Round($Wait,1)) s). Have START ready; type it the moment PASS prints."
        Start-Sleep -Milliseconds ([int]($Wait * 1000))
        if ([DateTime]::UtcNow.Hour -ge 23) { throw 'STOP: past 23:00 UTC.' }
        "T pre-START launch  $([DateTime]::UtcNow.ToString('HH:mm:ss.fff'))Z"
        $Lines = @(& py -3.12 -B -m sl_pt_001i.preflight check --live-read-only --minimum-profile OFC-014-B --proposal-bid-headroom-bps 20 --out $FreshOut)
        $Lines | Out-Host
        if ($LASTEXITCODE -ne 0 -or -not ($Lines -match '^PREFLIGHT_PASS\s+source=LIVE_READ_ONLY_PAPER') -or -not ($Lines -match '^\s*account binding receipt: RECORDED')) { throw 'STOP: pre-START preflight or receipt failed.' }
        $Folder = @(Get-ChildItem -LiteralPath $FreshOut -Directory -Filter 'check_*')
        if ($Folder.Count -ne 1) { throw 'STOP: expected exactly one fresh report.' }
        $Fresh = Join-Path $Folder[0].FullName 'preflight_report.json'
        & py -3.12 -I -B $Run06Tool $Fresh --adopted-digest $Digest
        if ($LASTEXITCODE -ne 0) { throw 'STOP: pre-START feasibility failed.' }
        if ((Read-Host 'Feasibility passed. Type START to begin the one attended attempt') -cne 'START') { throw 'ABORTED: no START confirmation.' }
        "T START typed       $([DateTime]::UtcNow.ToString('HH:mm:ss.fff'))Z"
        & py -3.12 -I -B $Run06Tool $Fresh --adopted-digest $Digest
        if ($LASTEXITCODE -ne 0) { throw 'STOP: feasibility not fresh at START.' }
        $Now = [DateTime]::UtcNow; $P = (($Now.Second + $Now.Millisecond / 1000.0) + $Run07StartupSec) % 60
        "T launch guard      $($Now.ToString('HH:mm:ss.fff'))Z  predicted proposal second :$([math]::Round($P,1))"
        if ($P -lt 5 -or $P -gt 25) { throw "ABORTED: launch guard - predicted proposal at :$([math]::Round($P,1)) outside [:05, :25]; mode_a not started; no order path touched." }
        & py -3.12 -B -m sl_pt_001i.mode_a run --preflight-report $Run06Report --adopt-policy-digest $Digest --journal-dir $Run06Root --live --paper-orders-authorized
        if ($LASTEXITCODE -ne 0) { throw 'STOP: preserve all evidence and do not rerun.' }
    } finally {
        Remove-Item Env:APCA_API_KEY_ID,Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue
        Pop-Location
    }
}
```

**Operator:** the screens, approvals and stop rules are as in [OFC-055 §4](FOUNDER_OFC055_RUN06_D13_PRESTART.md), with one change. You no longer time the credentials yourself: enter them at any time, and the block waits and launches. The proposal should appear at about :05–:25. Approve when everything checks out, without rushing; you have roughly 35 s or more. If the proposal still shows **under 20 s** to the next minute, decline.

### 4d. Run 07 offline closure

Run the OFC-041 §H block with the verifier call extended to `--historical "<the six names in $Hist>"`, i.e. the five historical runs plus `$Run06Folder`. The verifier then requires the D15R-07 smoke as the prefix. Its output labels still read "RUN06"; that is cosmetic, because the verifier is pinned and unchanged.

## 5. Return for this dispatch

**RUN 06 CLOSED — RUN 07 TIMING REMEDY READY.** Separately, Codex's OFC-042 analysis of the preserved artifacts can confirm or adjust the [:05, :25] window and the startup estimate. The procedure above measures both live and does not depend on that analysis.
