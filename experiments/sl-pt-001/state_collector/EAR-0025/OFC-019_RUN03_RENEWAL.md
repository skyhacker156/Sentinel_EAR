# OFC-019 Run 03 renewal

**PREPARED ONLY. Activation NONE. D13 HOLD.** Candidate `f0dd74c6d1404c7d9e1f70a7e3cc1c810c1b2263`, tree `3f42399f5a4c89e6b871d669f3a98141f54fead8`. Founder Windows return at that pin reports 12 targeted, 366 intraday including targeted, and 214 legacy tests passed. Existing fixture ResourceWarnings were nonfatal. This is founder-executed evidence. GPT independent candidate acceptance and Gemini artifact-based review remain pending.

## Unsigned founder decisions

Complete after reviewer returns and before requesting the affected gate. Preserve the original account-bound root and previous attempt artifacts.

| Decision | Founder input |
| --- | --- |
| Path selection | [ ] A, attach account-specific confirmed rules and matching reviewed pin. [ ] B, conditionally accept the candidate's assumptions below. |
| Path B assumptions | $10.03 minimum per side measured at limit × quantity; 1% adverse bid stress for entry admission; 0.25% modeled BTC fee deduction. These are policy inputs, not confirmed Paper rules. |
| Residual scope | [ ] Accept the incident and recovery protocol below. [ ] Hold pending further venue clarification. |
| Signature and UTC time | __________________ |
| D2R signature and UTC time | __________________ (separate, after independent digest reconstruction) |
| D2R policy digest, private report manifest reference, independent review | __________________ |
| D11R, D15R, Step F, D13 and pre-START read-only releases | Separate written founder records. Each names pin, scope, report/digest where applicable and UTC window. No authorization inherits from this document. |

A recovery decision acknowledges how to handle an incident. It does not grant recovery authority. On an unresolved acknowledgment keep the original COID and held reservation. On partial execution reconcile actual fills and remaining inventory. If the planned EXIT is ineligible or leaves residue, classify the outcome incomplete and retain the journal, result, terminal and manifest. No new BUY, top-up, resend or exact-flat claim. Any further read-only diagnosis needs its own authorization. Any eligible recovery EXIT needs another written founder release, the EXIT-only recovery entry point and its own fresh token. If none is eligible, preserve the incident as open.

## PowerShell 5.1 setup (offline)

In the existing verified worktree or set its literal path when prompted. Run the setup only. It defines functions and performs Git checks. Commands below are separate stages.

```powershell
$Run03Repo = (Resolve-Path -LiteralPath (Read-Host 'Path of verified OFC-018 worktree')).Path
$Run03Pin = 'f0dd74c6d1404c7d9e1f70a7e3cc1c810c1b2263'
$Run03Tree = '3f42399f5a4c89e6b871d669f3a98141f54fead8'
$Run03Root = Join-Path $HOME 'sentinel_paper_3000'
$Run03Tool = Join-Path $Run03Repo 'experiments\sl-pt-001\state_collector\EAR-0025\ofc018_run03_evidence.py'
function Assert-Run03Pin {
    if ((git -C $Run03Repo rev-parse HEAD) -cne $Run03Pin -or
        (git -C $Run03Repo rev-parse 'HEAD^{tree}') -cne $Run03Tree -or
        (git -C $Run03Repo status --porcelain)) { throw 'STOP: require clean reviewed pin and tree' }
}
function Invoke-Run03Paper([string[]]$PyArgs) {
    Assert-Run03Pin
    Push-Location -LiteralPath (Join-Path $Run03Repo 'harness')
    try {
        foreach ($Name in @('APCA_API_KEY_ID','APCA_API_SECRET_KEY')) {
            $Secret = Read-Host "$Name for the intended Alpaca PAPER account" -AsSecureString
            $Ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($Secret)
            try {
                [Environment]::SetEnvironmentVariable($Name,
                    [Runtime.InteropServices.Marshal]::PtrToStringBSTR($Ptr),'Process')
            } finally {
                [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($Ptr)
                $Secret.Dispose()
            }
        }
        & py -3.12 -B @PyArgs
        if ($LASTEXITCODE -ne 0) { throw "STOP: Python exited $LASTEXITCODE" }
    } finally {
        Remove-Item Env:APCA_API_KEY_ID,Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue
        Pop-Location
    }
}
function Get-Run03Report {
    $Out = Join-Path $HOME ('EAR-RUN03-D11-' + [guid]::NewGuid().ToString('N'))
    $Lines = @(Invoke-Run03Paper @('-m','sl_pt_001i.preflight','check','--live-read-only','--minimum-profile','OFC-014-B','--out',$Out))
    $Lines | Out-Host
    if (-not ($Lines -match '^PREFLIGHT_PASS\s+source=LIVE_READ_ONLY_PAPER') -or
        -not ($Lines -match '^\s*account binding receipt: RECORDED')) { throw 'STOP: D11R or receipt failed' }
    $Folder = @(Get-ChildItem -LiteralPath $Out -Directory -Filter 'check_*')
    if ($Folder.Count -ne 1) { throw 'STOP: expected exactly one report folder' }
    (Join-Path $Folder[0].FullName 'preflight_report.json')
}
Assert-Run03Pin
'RUN03 PIN VERIFIED'
```

## Renewal stages

**1. D11R.** Only after independent acceptance, signed pathway/residual decision and separate read-only founder release, run:

```powershell
$Run03Report = Get-Run03Report
```

Require all 14 checks PASS, exact account and flat/no orders. Keep the report and manifest private. Any receipt failure, wrong account or failure to verify the scope is a stop.

**2. Stage D.** After explicit approval to disclose policy fields including equity and the public quote:

```powershell
Assert-Run03Pin
$Run03Export = Join-Path $HOME ('EAR-RUN03-STAGED-' + [guid]::NewGuid().ToString('N'))
& py -3.12 -I -B $Run03Tool $Run03Report --export $Run03Export
if ($LASTEXITCODE -ne 0) { throw 'STOP: export failed' }
```

Require `RUN03 STAGE D EXPORT PASS`. Inspect and publish only `RUN03_D11_TIER2.json` and `SHA256SUMS_RUN03_D11.txt` from that folder on the founder evidence branch via a separate checkout. Keep the private report and binding artifacts local. Give GPT the publication pin for independent reconstruction.

**3. D2R.** Compare the independently reconstructed digest with the private original and export. Sign and publish the D2R decision above with its references. Set `$Run03Digest` to the exact signed digest after signing, and keep the original D11R report path for D15R and D13:

```powershell
$Run03Digest = (Read-Host 'Exact founder-signed D2R digest').Trim()
if ($Run03Digest -cnotmatch '^[0-9a-f]{64}$' -or
    (Get-Content -Raw -LiteralPath $Run03Report | ConvertFrom-Json).proposed_policy.digest -cne $Run03Digest) {
    throw 'STOP: digest differs from original D11R'
}
```

**4. D15R.** Only after a separate read-only founder release:

```powershell
Invoke-Run03Paper @('-m','sl_pt_001i.mode_a','smoke','--preflight-report',$Run03Report,
    '--adopt-policy-digest',$Run03Digest,'--journal-dir',$Run03Root,'--live')
```

Press Enter at the deliberate decline prompt. Require `SMOKE_DECLINED`, matching D2R digest and report SHA-256, zero new SEND_INTENT, zero orders sent, binding/continuity success, flat closure and release of the lock. Verify private artifact manifests and match the new proposal/decline event IDs in the journal delta. The bound root has prior historical intents, so verify a zero delta rather than zero whole-journal intents. Obtain independent closure on sanitized outcomes before Step F and D13.

**5. Step F.** Under its own read-only release, repeat a GET-only report and immediately check without replacing the original report:

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $Fresh = Get-Run03Report
    & py -3.12 -I -B $Run03Tool $Fresh --adopted-digest $Run03Digest
    if ($LASTEXITCODE -ne 0) { throw 'STOP: feasibility or digest changed' }
}
```

Require `RUN03 FEASIBILITY PASS`. The checker stops on stale evidence or the same-day/cutoff rules. If confirmed inputs change the digest, renew D2R and associated gates. A modeled pass does not confirm venue rules.

**6. D13.** The founder must first record a separate written release for one attended attempt at the exact pin, root and signed digest, after D15R closure and Step F. The immediate pre-START read-only check also needs its own release. Repeat Step F immediately before startup and require PASS. If the evidence becomes stale at the handoff, stop and refresh. Then, and only under the written release, the command for the founder is:

```powershell
Invoke-Run03Paper @('-m','sl_pt_001i.mode_a','run','--preflight-report',$Run03Report,
    '--adopt-policy-digest',$Run03Digest,'--journal-dir',$Run03Root,'--live','--paper-orders-authorized')
```

Use the actual displayed terms and only the current token for each independently approved leg. Do not use the old $1.003 feasibility floor or any old token. Decline if the order or scope differs. On uncertain, partial, refused, unverified or residual outcomes, stop the normal procedure and preserve evidence as specified above. Keep fees pending until verified and do not claim exact flatness on residual exposure. No repeat order-capable run. A complete run still needs sanitized final evidence and independent reconstruction.

The commands were reviewed statically against the candidate. The founder's Windows PASS covers the offline test suites, not execution of these connected stages.
