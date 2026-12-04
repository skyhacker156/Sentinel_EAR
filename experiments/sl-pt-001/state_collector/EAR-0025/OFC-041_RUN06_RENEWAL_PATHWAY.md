# OFC-041 Run 06 renewal pathway — Claude operational command

**Claude scope complete. Final candidate pending Codex D-1/D-2 publication.** Activation NONE. Run 06 HOLD. No policy adopted. Proposed parameter: `proposal_bid_headroom_bps = 20` (proposed, **not adopted**).

This document prepares the shortest compliant renewal for Run 06. It does not authorize any stage. Every live stage below needs its own written founder release. The PowerShell refuses to run until the final pin and tree are filled in from the GPT-accepted candidate.

## A. Review criteria for Codex D-1 and D-2 (applied on publication)

The final candidate must be exactly one display-and-record-only commit on top of `7ab41593bcc785a826603fb59e5d94ddfc3b741f`. Claude will check it against these criteria. GPT verifies the final pin once, with no intermediate acceptance cycles.

**D-1 — approval terminal (`terminal.py` `render` only)**
- For a BUY proposal under `HeadroomPolicy`, show the selected headroom in bp and the exact minimum acceptable send bid, `pol.minimum_send_bid(p.quote.bid)`. Use exact formatting (`S(...)`), not a rounded float, or state the rounding explicitly. Integrate it into or next to the existing `[EXPIRY]` void-if line.
- Do not show it for EXIT or for non-headroom policies. Leave old screens unchanged.
- Make no change to `_rule_failures`, `Proposal.body`, `proposal_id`, `approval_token`, `Policy.digest`, or sizing.
- Add a test asserting the displayed value equals the gate threshold, and that the screen for a non-headroom policy is byte-identical to before.

**D-2 — authorization-kill evidence (`_kill` callers in `execute`)**
- When a refreshed quote exists, add it to the `AUTHORIZATION_KILLED` body: bid, ask and `t_ns`, all as exact strings.
- For a BUY under `HeadroomPolicy`, also record the thresholds that applied: the minimum send bid, the modeled EXIT minimum at the refreshed bid, and the immutable net quantity `floor_to(q(1−f))`.
- Kills that happen before a quote exists (pre-checks, quote unavailable) must remain valid without quote fields. They must not fabricate a quote.
- The failure list, the order of checks, the `KILLED` transition, single use, and zero SEND_INTENT and zero POST on refusal must all be unchanged. The record must contain no account identifiers; public quote data only.
- Add tests: a refusal one tick below each headroom boundary records the refreshed quote and thresholds; a kill before the quote is fetched records none.
- GPT should confirm that no offline verifier asserts an exact key set on `AUTHORIZATION_KILLED` in a way that would misread new records. Historical journals are untouched, so chain continuity is unaffected.

**Blocking for Claude:** any change to who or what is eligible for authorization, to the request body, to the digest inputs, or to R21, R4, R5–R8, R12, R19 or R20; any new dependency; or any change outside `terminal.py`, `lifecycle.py` (the `_kill` evidence only) and tests.

## B. Constraints that shape the pathway

1. **The digest changes.** The headroom field enters the canonical digest, so the adopted digest `e7eb4458…5fab` **does not carry forward**. That forces a fresh D11R, independent Stage D, a new D2R, a new D15R, Step F, D13 and pre-START. None of these can be skipped without an explicit founder waiver, and none is proposed.
2. **One UTC day.** The evidence checker requires the D11R report to share the UTC date of each later feasibility check, and requires fresh feasibility checks before **23:00 UTC**. So D11R through the Run 06 START must all fall inside one UTC day: **19:00 to 18:00 US Eastern**. GPT's Stage D reconstruction and the independent D15R closure sit on that critical path. Schedule D11R only when GPT is available the same day.
3. **The headroom flag goes on every live preflight.** The D11R, Step F and pre-START checks must all pass `--proposal-bid-headroom-bps 20`. Without it the fresh digest differs and the checker STOPs. The Run 05 block hard-codes the old command, so **do not reuse it**.
4. **Same account-bound root.** `sentinel_paper_3000` is bound to the account, not the digest (`binding.py`), so it carries forward. The run-history guard for Run 06 expects exactly the four earlier folders plus Run 05's `mode_a_run_2026-12-03T040008Z_9d8c1d`. Smoke rehearsals write `mode_a_smoke_*` and do not affect the guard.

## C. Sequence

| # | Stage | Who | Release needed |
| --- | --- | --- | --- |
| 0 | Codex publishes the final candidate commit, tree, archive and SHA-256 manifest | Codex | — |
| 1 | Independent exact-pin acceptance of the final candidate | GPT | — |
| 2 | Founder selects 20 bp in writing (selection, not adoption) | Founder | written selection |
| 3 | Offline: clean worktree at the final pin, Windows suites | Founder | none (offline) |
| 4 | **D11R** live read-only preflight with headroom 20 | Founder | R1 |
| 5 | **Stage D** export of Tier 2 fields, then independent digest reconstruction | Founder → GPT | disclosure approval |
| 6 | **D2R** written adoption of the exact reconstructed digest | Founder | D2R signature |
| 7 | **D15R** deliberate-decline smoke, then independent closure on sanitized outcome | Founder → GPT | R2 |
| 8 | **Step F** read-only feasibility refresh | Founder | R3 |
| 9 | **D13** one attended round trip, plus a separate immediate **pre-START** read-only check | Founder | R4 + R5 |

Stages 4 to 9 must happen on the same UTC day, with stages 8 and 9 before 23:00 UTC.

## D. Release drafts — all unsigned

The values `<FINAL_PIN>` and `<DIGEST>` are filled in from the accepted candidate and the reconstructed digest.

- **Selection:** "I select a proposal-to-send bid headroom of 20 basis points for Run 06 as a modeled design input, not an empirical estimate. This is a selection only; adoption follows D2R."
- **R1 D11R:** "I authorize one authenticated read-only Alpaca Paper preflight for BTC/USD at implementation `<FINAL_PIN>` with profile OFC-014-B and proposal bid headroom 20 bp, to produce the Run 06 D11R report. No orders, recovery or later stage authorized. Activation NONE."
- **D2R:** "I adopt policy digest `<DIGEST>` for Run 06, independently reconstructed from the published Tier 2 export of the Run 06 D11R report at `<FINAL_PIN>`. Adoption grants no order authority."
- **R2 D15R:** "I authorize one Run 06 read-only deliberate-decline smoke rehearsal at `<FINAL_PIN>` and adopted digest `<DIGEST>`, using the Run 06 D11R report and the existing account-bound root. No order or recovery authority. D13 HOLD."
- **R3 Step F:** "I authorize one Run 06 Step F read-only feasibility refresh at `<FINAL_PIN>` and `<DIGEST>`. Preserve the D11R report. No orders, D13 or pre-START authorized."
- **R4 D13:** "I authorize one attended BTC/USD Alpaca Paper long-only limit IOC round-trip attempt at `<FINAL_PIN>` and `<DIGEST>`, after Step F PASS and a separately authorized immediate pre-START PASS. Individual manual BUY and EXIT approvals. No top-up, subsequent entry, automatic order or recovery. Stop after one round trip or an unresolved incident."
- **R5 pre-START:** "I authorize one immediate pre-START Alpaca Paper read-only feasibility refresh for Run 06 at `<FINAL_PIN>` and `<DIGEST>`. No order or recovery authority."

## E. Founder PowerShell (Windows PowerShell 5.1, Python 3.12)

### E0. Offline setup: run once per session, no broker contact

Fill in `$Run06Pin` and `$Run06Tree` **only** from the GPT-accepted final candidate. The setup refuses to run until they are filled.

```powershell
$Run06Pin  = '<FINAL_PIN>'
$Run06Tree = '<FINAL_TREE>'
if ($Run06Pin -cnotmatch '^[0-9a-f]{40}$' -or $Run06Tree -cnotmatch '^[0-9a-f]{40}$') {
    throw 'STOP: final pin/tree not filled from the accepted candidate.'
}
$Run06Repo = Join-Path $HOME 'Sentinel_EAR_run06'
if (-not (Test-Path -LiteralPath $Run06Repo)) {
    git -C (Join-Path $HOME 'Sentinel_EAR') fetch origin
    git -C (Join-Path $HOME 'Sentinel_EAR') worktree add --detach $Run06Repo $Run06Pin
    if ($LASTEXITCODE -ne 0) { throw 'STOP: worktree creation failed.' }
}
$Run06Root = Join-Path $HOME 'sentinel_paper_3000'
$Run06Tool = Join-Path $Run06Repo 'experiments\sl-pt-001\state_collector\EAR-0025\ofc018_run03_evidence.py'
$Run06Bps  = '20'
function Assert-Run06Pin {
    if ((git -C $Run06Repo rev-parse HEAD) -cne $Run06Pin -or
        (git -C $Run06Repo rev-parse 'HEAD^{tree}') -cne $Run06Tree -or
        (git -C $Run06Repo status --porcelain)) { throw 'STOP: require clean accepted pin and tree.' }
}
function Invoke-Run06Paper([string[]]$PyArgs) {
    Assert-Run06Pin
    Push-Location -LiteralPath (Join-Path $Run06Repo 'harness')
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
function Get-Run06Report([string]$Label) {
    $Out = Join-Path $HOME ("EAR-RUN06-$Label-" + [guid]::NewGuid().ToString('N'))
    $Lines = @(Invoke-Run06Paper @('-m','sl_pt_001i.preflight','check','--live-read-only',
        '--minimum-profile','OFC-014-B','--proposal-bid-headroom-bps',$Run06Bps,'--out',$Out))
    $Lines | Out-Host
    if (-not ($Lines -match '^PREFLIGHT_PASS\s+source=LIVE_READ_ONLY_PAPER') -or
        -not ($Lines -match '^\s*account binding receipt: RECORDED')) { throw "STOP: $Label preflight or receipt failed." }
    $Folder = @(Get-ChildItem -LiteralPath $Out -Directory -Filter 'check_*')
    if ($Folder.Count -ne 1) { throw 'STOP: expected exactly one report folder.' }
    $Path = Join-Path $Folder[0].FullName 'preflight_report.json'
    $J = Get-Content -Raw -LiteralPath $Path | ConvertFrom-Json
    if ([string]$J.proposed_policy.fields.proposal_bid_headroom_bps -cne $Run06Bps) {
        throw 'STOP: report does not carry the selected 20 bp headroom.'
    }
    $Path
}
Assert-Run06Pin
Push-Location -LiteralPath (Join-Path $Run06Repo 'harness')
try {
    & py -3.12 -B -m unittest discover -s tests_i;  if ($LASTEXITCODE -ne 0) { throw 'STOP: tests_i failed.' }
    & py -3.12 -B -m unittest discover -s tests;    if ($LASTEXITCODE -ne 0) { throw 'STOP: tests failed.' }
} finally { Pop-Location }
'RUN06 PIN VERIFIED; OFFLINE SUITES PASS'
```

Return `RUN06 PIN VERIFIED; OFFLINE SUITES PASS` together with the test counts.

### E1. D11R: only after R1, and only on a day the whole chain can complete

```powershell
$Run06Report = & { $ErrorActionPreference = 'Stop'; Get-Run06Report 'D11R' }
(Get-FileHash -LiteralPath $Run06Report -Algorithm SHA256).Hash.ToLowerInvariant()
(Get-Content -Raw -LiteralPath $Run06Report | ConvertFrom-Json).proposed_policy.digest
```

Require 14/14 PASS, the RECORDED private receipt, exact flat and zero open orders. Record the report SHA-256 and the proposed digest privately, and send only the digest. **Keep this PowerShell window open.** `$Run06Report` is reused in every later stage.

### E2. Stage D export: only after disclosure approval

```powershell
$Run06Export = Join-Path $HOME ('EAR-RUN06-STAGED-' + [guid]::NewGuid().ToString('N'))
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run06Pin
    & py -3.12 -I -B $Run06Tool $Run06Report --export $Run06Export
    if ($LASTEXITCODE -ne 0) { throw 'STOP: export failed.' }
}
$Run06Export
```

Require `RUN03 STAGE D EXPORT PASS` (pinned label) and the digest. Inspect `RUN03_D11_TIER2.json` and `SHA256SUMS_RUN03_D11.txt` in that folder, and publish only those two files on the founder evidence branch. GPT then reconstructs the digest independently.

### E3. D2R: after independent reconstruction and the founder's signature

```powershell
$Run06Digest = (Read-Host 'Exact founder-signed Run 06 D2R digest').Trim()
if ($Run06Digest -cnotmatch '^[0-9a-f]{64}$' -or
    (Get-Content -Raw -LiteralPath $Run06Report | ConvertFrom-Json).proposed_policy.digest -cne $Run06Digest) {
    throw 'STOP: digest differs from the Run 06 D11R report.'
}
'RUN06 D2R DIGEST BOUND'
```

### E4. D15R: only after R2

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Invoke-Run06Paper @('-m','sl_pt_001i.mode_a','smoke','--preflight-report',$Run06Report,
        '--adopt-policy-digest',$Run06Digest,'--journal-dir',$Run06Root,'--live')
}
```

Press Enter on a **blank line** at the deliberate-decline prompt. Require SMOKE_DECLINED, the matching digest and report hash, zero new SEND_INTENT (compare the journal delta), zero orders, a flat closure, and the lock released. Before Step F, check the proposal screen shows **headroom 20 bp and a minimum send bid** (D-1). Obtain independent closure on the sanitized outcome.

### E5. Step F: only after R3

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $Fresh = Get-Run06Report 'STEPF'
    & py -3.12 -I -B $Run06Tool $Fresh --adopted-digest $Run06Digest
    if ($LASTEXITCODE -ne 0) { throw 'STOP: Run 06 Step F feasibility failed.' }
}
```

Return `RUN03 FEASIBILITY PASS` (the checker keeps its pinned label) and the digest, or the first STOP.

### E6. Run 06: only after R4 and R5, Step F PASS, and before 23:00 UTC

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run06Pin
    $D11 = Get-Content -Raw -LiteralPath $Run06Report | ConvertFrom-Json
    if ($D11.proposed_policy.digest -cne $Run06Digest -or
        ([DateTimeOffset]::Parse($D11.observed_utc)).UtcDateTime.Date -ne [DateTime]::UtcNow.Date) {
        throw 'STOP: Run 06 D11R report or adopted digest ineligible (same UTC day required).'
    }
    if ([DateTime]::UtcNow.Hour -ge 23) { throw 'STOP: past 23:00 UTC feasibility cutoff.' }
    $Prior = @(Get-ChildItem -LiteralPath $Run06Root -Directory -Filter 'mode_a_run_*' | ForEach-Object { $_.Name } | Sort-Object)
    if (($Prior -join ',') -cne 'mode_a_run_2026-12-02T045215Z_7d753a,mode_a_run_2026-12-02T045837Z_bae419,mode_a_run_2026-12-03T033652Z_477526,mode_a_run_2026-12-03T034954Z_b5ef43,mode_a_run_2026-12-03T040008Z_9d8c1d') {
        throw 'STOP: unexpected order-capable run history. Preserve and review.'
    }
    if ((Read-Host 'Confirm recorded Run 06 D13 release and Step F PASS by typing RUN06 RELEASED') -cne 'RUN06 RELEASED') {
        throw 'ABORTED: Run 06 release and Step F not confirmed.'
    }
    if ((Read-Host 'Confirm separate pre-START written release by typing PRE-START RELEASED') -cne 'PRE-START RELEASED') {
        throw 'ABORTED: separate pre-START release not confirmed.'
    }
    $Fresh = Get-Run06Report 'PRESTART'
    & py -3.12 -I -B $Run06Tool $Fresh --adopted-digest $Run06Digest
    if ($LASTEXITCODE -ne 0) { throw 'STOP: pre-START feasibility failed.' }
    if ((Read-Host 'Feasibility passed. Type START to begin the one attended attempt') -cne 'START') {
        throw 'ABORTED: no START confirmation.'
    }
    & py -3.12 -I -B $Run06Tool $Fresh --adopted-digest $Run06Digest
    if ($LASTEXITCODE -ne 0) { throw 'STOP: feasibility not fresh at START.' }
    Invoke-Run06Paper @('-m','sl_pt_001i.mode_a','run','--preflight-report',$Run06Report,
        '--adopt-policy-digest',$Run06Digest,'--journal-dir',$Run06Root,'--live','--paper-orders-authorized')
}
```

This differs from Run 05 in four ways: a new pin helper, the headroom flag on the pre-START preflight, a five-folder history guard, and an explicit 23:00 UTC guard. Credentials are prompted twice, once for pre-START and once for the run, because each `Invoke-Run06Paper` clears them in its `finally`. The Run 05 block kept one prompt by inlining. This change is deliberate: secrets never outlive a single invocation. Enter credentials promptly so the run starts early in the minute.

## F. Operator choreography at the prompts (no policy change)

- **Timing:** keep the Run 05 pattern. Do any waiting before entering the final credential, aim for a proposal early in a fresh UTC minute, and never wait at START for a minute to roll over.
- **BUY prompt:** confirm `SIGNAL: NONE — OPERATIONAL TEST`, the decision bar is the newest completed minute, the quantity and limit, a reservation of about $10.2, the policy digest equal to `$Run06Digest`, and **headroom 20 bp with a minimum send bid**. If the headroom line is missing, the wrong code is running: decline.
- **Approve:** copy the token from the current CONTROLS line, paste it, and press Enter once. To decline, press Enter on a blank line.
- **If refused:** stop. With D-2 in place the kill record now holds the refreshed quote and thresholds. Preserve the evidence and do not rerun.
- **EXIT:** apply the same checks and use a fresh token copied from the EXIT proposal. A residual is an incident. No further entry.

## G. What this does not do

No broker connectivity, orders, policy adoption, recovery or Run 06 release. 20 bp is proposed, not adopted. The PowerShell was reviewed statically against the candidate source and the Run 05 block; it has not been executed. No fill, sellability after a partial fill, or venue rule is guaranteed.

## H. Offline Run 06 closure: after the run, whatever the outcome

This was prepared in parallel before Run 06 (Subutai directive). It is read-only and makes no network or broker contact. The verifier lives on the Claude branch, pinned by commit `5622777ae64c306da9ae6044c301d74f30a54ed1` and SHA-256 `4931e433c0798d84e0dd06c55efb75a003aceec62b976460b1daea72eed0ca48`. Its self-test, `ofc041_run06_closure_verifier_selftest.py` (SHA-256 `8072267f16b52ba282934f3c937452518c28bfaacc5e27ffb9948ed74b125aab`), drives the `feed272` engine through the synthetic venue and passes **11/11**. Its cases are: round trip; a headroom refusal with D-2 evidence; a decline; EXIT declined after a fill (incident); a tampered snapshot; wrong digest, report or console hashes; an extra run folder; and a missing D15R prefix. Separately, a fully re-chained and re-hashed forged request quantity was caught as `request differs from approved terms`.

What it proves:
- **Run history:** exactly the five historical runs plus one new one.
- **Manifest:** matches, and optionally matches the console hashes.
- **D15R order:** the newest earlier snapshot is a post-Run-05 D15R smoke under the same digest.
- **Journal continuity:** the prefix, the snapshot and the live journal all line up, and every chain verifies.
- **Report binding:** the D11R report SHA, the D2R digest and the 20 bp field all match.
- **Binding:** the account-binding check is exactly one PASS.
- **Scope:** every proposal is BTC/USD, limit, IOC, OPERATIONAL_TEST, under the adopted digest.
- **Authorizations and orders:**
  - each authorization matches its proposal, is used once, and came before its deadline;
  - each request body equals the approved quantity and limit, and its hash matches;
  - at most one BUY, and an EXIT only after a BUY fill;
  - reported fills equal the journal.

How it classifies the outcome:
- **Exit 0, `RUN06 VERIFIED`:** a clean NO_ENTRY, or a ROUND_TRIP_COMPLETED that is exact flat and reconciled.
- **Exit 2, `RUN06 INCIDENT CLASSIFIED`:** any other milestone, with evidence printed.
- **Exit 1, `STOP`:** the artifacts' integrity could not be established.

On a refusal it prints the D-2 evidence: the refreshed bid and ask, the bid move in bp from the proposal bid, the quote age at the check, and both thresholds. It never prints account identifiers, coids or venue order ids.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run06Pin
    $VerifierCommit = '5622777ae64c306da9ae6044c301d74f30a54ed1'
    $VerifierPath = 'experiments/sl-pt-001/state_collector/EAR-0025/ofc041_run06_closure_verifier.py'
    $VerifierSha = '4931e433c0798d84e0dd06c55efb75a003aceec62b976460b1daea72eed0ca48'
    $Tmp = Join-Path $HOME ('EAR-RUN06-VERIFY-' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $Tmp | Out-Null
    $Verifier = Join-Path $Tmp 'run06_verifier.py'
    git -C $Run06Repo fetch origin claude/ofc-040-reconstitution
    $Src = git -C $Run06Repo show "${VerifierCommit}:$VerifierPath" | Out-String
    if ($LASTEXITCODE -ne 0) { throw 'STOP: verifier commit not available.' }
    [IO.File]::WriteAllText($Verifier, $Src.TrimEnd("`r","`n").Replace("`r`n","`n") + "`n", (New-Object Text.UTF8Encoding $false))
    if ((Get-FileHash -LiteralPath $Verifier -Algorithm SHA256).Hash.ToLowerInvariant() -cne $VerifierSha) {
        throw 'STOP: verifier hash mismatch.'
    }
    & py -3.12 -I -B $Verifier --harness (Join-Path $Run06Repo 'harness') --root $Run06Root `
        --report $Run06Report --digest $Run06Digest
    $Code = $LASTEXITCODE
    Push-Location -LiteralPath (Join-Path $Run06Repo 'harness')
    try {
        $Status = @(& py -3.12 -B -m sl_pt_001i.binding status)
        if ($LASTEXITCODE -ne 0 -or -not ($Status -match 'authority held: no') -or
            -not ($Status -match ('registered root: ' + [regex]::Escape($Run06Root) + ';'))) {
            throw 'STOP: bound root or authority-lock release unverified.'
        }
    } finally { Pop-Location }
    'RUN06 OFFLINE: correct bound root; authority lock released'
    if ($Code -eq 2) { throw 'INCIDENT: preserve all evidence. No recovery, rerun or resend without a separate written release.' }
    if ($Code -ne 0) { throw 'STOP: Run 06 closure not established. Preserve all evidence.' }
}
```

Return the `RUN06 hashes`, `RUN06 evidence`, `RUN06 INTEGRITY VERIFIED` and `RUN06 VERIFIED` or `INCIDENT` lines, plus the lock line, or the first STOP. Review the evidence for private identifiers before relaying it. Independent closure (GPT) reconstructs from the sanitized return, separately.

Rerun the self-test offline against the accepted pin with: `py -3.12 -I -B ofc041_run06_closure_verifier_selftest.py <pin>\harness`.
