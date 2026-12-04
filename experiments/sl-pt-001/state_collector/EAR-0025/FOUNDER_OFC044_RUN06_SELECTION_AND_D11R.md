# OFC-044 — Founder execution package: 20 bp selection and Run 06 D11R

**READY FOR FOUNDER PARAMETER SELECTION AND D11R RELEASE.** Activation NONE. Preparation only. No broker connectivity, policy adoption, order or Run 06 release is granted by this document.

Prepared by Claude (operational command) under OFC-044 from the [OFC-041 pathway](OFC-041_RUN06_RENEWAL_PATHWAY.md). Pin `feed27281feeb524b082d7e1fba2af626c9a34d3`, tree `4a9ce748666f0da507f6a5b9774bff2efe96a0ff`.

## Read this first: two gates before D11R

1. **GPT independent acceptance of `feed272` must be on record.** At the time of writing, no GPT acceptance of this pin is published in the repository. The latest GPT acceptance record (`3765b12`) concerns Run 03. Claude's review (`720aabf`) is non-author, not independent. The D11R release below is written to depend on that acceptance, so the release itself still holds that gate.
2. **D11R starts a same-UTC-day clock.** The evidence checker requires the D11R report to share the UTC date of every later feasibility check, and requires those checks before **23:00 UTC**. Once D11R runs, Stage D (GPT), D2R, D15R (with GPT closure), Step F, D13 and pre-START must all finish **by 6:00 pm US Eastern on that same UTC day**, which runs 7:00 pm to 7:00 pm Eastern. Run D11R only when you and GPT can complete that chain. If the day slips, D11R is simply renewed. It is never stretched.

## 1. Founder parameter-selection record — sign separately

> **FOUNDER SELECTION — OFC-044 / Run 06 headroom**
> I select a proposal-to-send bid headroom of **20 basis points** (`proposal_bid_headroom_bps = 20`) for Run 06 at implementation `feed27281feeb524b082d7e1fba2af626c9a34d3`, tree `4a9ce748666f0da507f6a5b9774bff2efe96a0ff`, profile OFC-014-B. The existing 1% modeled EXIT stress is retained separately and unchanged. This value is a modeled design input, chosen on cost asymmetry for an operational test. It is not an estimate derived from the unrecorded Run 05 refreshed quote, and it guarantees no fill, sellability or venue rule. This is a selection only: no policy is adopted until a separate written D2R names the independently reconstructed digest. No order, broker connectivity or Run 06 release is authorized.
> Signed: __________ UTC: __________

## 2. Run 06 D11R authenticated read-only release — sign separately, after the selection

> **FOUNDER RELEASE — OFC-044 / Run 06 D11R**
> Conditional on GPT's independent acceptance of implementation `feed27281feeb524b082d7e1fba2af626c9a34d3` (tree `4a9ce748666f0da507f6a5b9774bff2efe96a0ff`) being recorded, I authorize **one** authenticated **read-only** Alpaca Paper preflight check for BTC/USD at that implementation with `--minimum-profile OFC-014-B --proposal-bid-headroom-bps 20`, to produce the Run 06 D11R report. GET requests only, to the intended Paper account. Preserve the private report, its manifest and the binding receipt outside Git. No orders, recovery, Stage D disclosure, D2R, D15R, Step F, D13 or pre-START is authorized. Activation NONE.
> Signed: __________ UTC: __________

## 3. Windows PowerShell 5.1

Use **one PowerShell window** for this and every later Run 06 stage. Later stages reuse `$Run06Report`.

### 3a. Offline setup: no broker contact, no credentials

Assumes your clone is at `%USERPROFILE%\Sentinel_EAR` with Python 3.12 available as `py -3.12`. It creates a separate clean worktree at the exact pin and runs both suites there.

```powershell
$Run06Pin  = 'feed27281feeb524b082d7e1fba2af626c9a34d3'
$Run06Tree = '4a9ce748666f0da507f6a5b9774bff2efe96a0ff'
$Run06Clone = Join-Path $HOME 'Sentinel_EAR'
$Run06Repo  = Join-Path $HOME 'Sentinel_EAR_run06'
$Run06Root  = Join-Path $HOME 'sentinel_paper_3000'
$Run06Bps   = '20'
if (-not (Test-Path -LiteralPath (Join-Path $Run06Clone '.git'))) { throw 'STOP: clone not found at %USERPROFILE%\Sentinel_EAR.' }
if (-not (Test-Path -LiteralPath $Run06Root)) { throw 'STOP: account-bound root sentinel_paper_3000 not found.' }
if (-not (Test-Path -LiteralPath $Run06Repo)) {
    git -C $Run06Clone fetch origin
    if ($LASTEXITCODE -ne 0) { throw 'STOP: fetch failed.' }
    git -C $Run06Clone worktree add --detach $Run06Repo $Run06Pin
    if ($LASTEXITCODE -ne 0) { throw 'STOP: worktree creation failed.' }
}
$Run06Tool = Join-Path $Run06Repo 'experiments\sl-pt-001\state_collector\EAR-0025\ofc018_run03_evidence.py'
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

**Expected:** `Ran 370 tests … OK`, then `Ran 214 tests … OK` (existing fixture warnings may print), then `RUN06 PIN VERIFIED; OFFLINE SUITES PASS`. These are Claude's Linux counts. A Windows difference in count is a STOP for review, not a pass.

### 3b. D11R: only after both signatures above, GPT acceptance recorded, and a full same-UTC-day window

```powershell
$Run06Report = & { $ErrorActionPreference = 'Stop'; Get-Run06Report 'D11R' }
& {
    $ErrorActionPreference = 'Stop'
    $Dir = Split-Path -Parent $Run06Report
    $J = Get-Content -Raw -LiteralPath $Run06Report | ConvertFrom-Json
    $Sha = (Get-FileHash -LiteralPath $Run06Report -Algorithm SHA256).Hash.ToLowerInvariant()
    $Sums = @(Get-Content -LiteralPath (Join-Path $Dir 'SHA256SUMS.txt'))
    if ($Sums -notcontains "$Sha  preflight_report.json") { throw 'STOP: report SHA-256 not in its manifest.' }
    $Pass = @($J.checks | Where-Object { $_.result -ceq 'PASS' }).Count
    if ($J.verdict -cne 'PREFLIGHT_PASS' -or $J.source -cne 'LIVE_READ_ONLY_PAPER' -or @($J.failed).Count -ne 0 -or
        $Pass -ne 14 -or @($J.checks).Count -ne 14) { throw 'STOP: verdict, source or 14/14 checks failed.' }
    if ([string]$J.data.positions.btc_qty -cne '0' -or @($J.data.positions.other_instruments).Count -ne 0 -or
        @($J.data.open_orders).Count -ne 0) { throw 'STOP: account not exact flat or open orders present.' }
    if ([string]$J.proposed_policy.fields.minimum_profile -cne 'OFC-014-B' -or
        [string]$J.proposed_policy.fields.proposal_bid_headroom_bps -cne '20' -or
        $J.proposed_policy.digest -cnotmatch '^[0-9a-f]{64}$') { throw 'STOP: profile, headroom or digest malformed.' }
    if ([decimal]$J.proposed_policy.mode_a_reservation_usd_at_ask -gt 150) { throw 'STOP: reservation exceeds R7 cap.' }
    'RUN06 D11R SUMMARY (sanitized)'
    "verdict:            $($J.verdict)  checks $Pass/14  source $($J.source)"
    "observed_utc:       $($J.observed_utc)"
    "report_sha256:      $Sha"
    "proposed_digest:    $($J.proposed_policy.digest)"
    "profile/headroom:   $($J.proposed_policy.fields.minimum_profile) / $($J.proposed_policy.fields.proposal_bid_headroom_bps) bp"
    "modeled BUY:        $($J.proposed_policy.mode_a_q_btc) BTC, reservation at ask USD $($J.proposed_policy.mode_a_reservation_usd_at_ask)"
    "exposure:           BTC 0, other instruments 0, open orders 0"
    "status:             $($J.proposed_policy.status)"
    'RUN06 D11R PASS - keep this window open; report stays private'
}
```

## 4. Expected terminal output (D11R)

The two credential prompts are masked. Then, in this order:

```
PREFLIGHT_PASS  source=LIVE_READ_ONLY_PAPER  folder=C:\Users\<you>\EAR-RUN06-D11R-<guid>\check_<UTC>_<hex>
  PASS account
  PASS account multiplier 1 and shorting off
  PASS asset BTC/USD metadata
  PASS positions identity
  PASS no open orders
  PASS order history listing
  PASS never-used COID returns NOT_FOUND
  PASS FILL activities readable
  PASS keyless BTC/USD latest quote
  PASS quote age <= 15 s
  PASS keyless BTC/USD 1-min bars, pagination explicit
  PASS BTC/USD 1-min bars complete and valid
  PASS Mode A size fits proposed R7/R8
  PASS execution-readiness evidence present
  <sha256>  preflight_report.json
  account binding receipt: RECORDED (private domain; outcome only)
RUN06 D11R SUMMARY (sanitized)
...
RUN06 D11R PASS - keep this window open; report stays private
```

The check names and order above were reproduced from the `feed272` preflight against the offline fixture with `--proposal-bid-headroom-bps 20`. Live adds the receipt line. The modeled BUY reservation should be near **$10.2**, the cost-basis floor plus fee and grid rounding, at roughly +$0.02 over the old sizing. It must not exceed the $150 R7 cap.

## 5. Mandatory stop conditions: any one ends D11R; do not retry under the same release

- The pin, tree or worktree is not clean, or either suite fails or shows unexpected counts.
- Any check not PASS, verdict not `PREFLIGHT_PASS`, source not `LIVE_READ_ONLY_PAPER`, or `account binding receipt:` anything other than `RECORDED` (`REFUSED` means wrong account or binding failure).
- The report hash is missing from its manifest, the headroom is not `20`, the profile is not `OFC-014-B`, or the digest is malformed.
- Any BTC or other position, or any open order. Exact flat is required.
- Any prompt or output you did not expect, including a credential prompt appearing more than twice.
- It is after 23:00 UTC (6:00 pm Eastern), or you cannot complete the rest of the chain on this UTC day.

On a STOP, close nothing and delete nothing, preserve the output folder, and return the STOP line. No second D11R under this release.

## 6. What to return (and what never to return)

**Return (sanitized):**
1. The signed selection record and the signed D11R release, each with its UTC time.
2. The 3a result: both `Ran … OK` counts and `RUN06 PIN VERIFIED; OFFLINE SUITES PASS`.
3. The 3b result: the `PREFLIGHT_PASS` line with the folder path redacted, the 14 PASS lines, the `RECORDED` receipt line, and the full `RUN06 D11R SUMMARY` block through `RUN06 D11R PASS`.
4. Or the first STOP line and everything printed before it.

**Never return or commit:** the `preflight_report.json` file, the binding receipt or registry, credentials, account numbers or IDs, or the equity figure. Stage D disclosure of policy fields is a **separate** approval: GPT reconstructs from the Tier 2 export, not from this return.

## 7. Next gates (unchanged, each separate)

Stage D export (disclosure approval) → GPT digest reconstruction → founder D2R signature naming that digest → D15R release and smoke, with GPT closure → Step F release → D13 and pre-START releases → Run 06 → offline closure ([OFC-041 §H](OFC-041_RUN06_RENEWAL_PATHWAY.md)). All on the same UTC day as D11R.

No broker connectivity, order, policy adoption, recovery or Run 06 release occurred in preparing this package.
