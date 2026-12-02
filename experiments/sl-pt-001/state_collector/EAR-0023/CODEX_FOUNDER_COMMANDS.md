# EAR-0023 | Founder PowerShell stages

Activation: NONE. **Only A and B are the current executable waypoint.**
C uses authorized paper GETs. D and E process local evidence. F and G are
separate future operations with their own prerequisites and founder releases.
Run one stage at a time. Keep raw evidence and the state root outside Git.

## A. Synchronize and verify the pinned checkout

**Working directory:** existing local Sentinel_EAR checkout. **Preconditions:**
clean working tree, GitHub read access. **Expected:** exact detached
implementation and tree below, with review scripts available from the Codex
branch. **Stop:** fetch or pin mismatch, or dirty tree. **Produces:** Git
objects and a temporary copy of the two test runners. **Network:** GitHub
only. **Credentials:** existing GitHub access if needed; no broker
credentials. **Broker state:** unchanged.

```powershell
Set-Location -LiteralPath (Join-Path $HOME 'Sentinel_EAR') -ErrorAction Stop
$Repo = (Get-Location).Path
$Impl = '9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65'
$EvidenceBranch = 'codex/ear-0023-independent-verification'
$Dirty = git status --porcelain
if ($LASTEXITCODE -ne 0 -or $Dirty) { throw 'Use a clean checkout.' }
git fetch --no-tags origin refs/heads/claude/ear-0022-final-preparation
if ($LASTEXITCODE -ne 0) { throw 'Could not fetch the implementation.' }
git fetch --no-tags origin "refs/heads/${EvidenceBranch}"
if ($LASTEXITCODE -ne 0) { throw 'Could not fetch the independent evidence.' }
$Evidence = git rev-parse FETCH_HEAD
if ($LASTEXITCODE -ne 0) { throw 'Could not determine the evidence pin.' }
git switch --detach $Impl
if ($LASTEXITCODE -ne 0 -or (git rev-parse HEAD) -ne $Impl) { throw 'Checkout pin mismatch.' }
if ((git rev-parse 'HEAD^{tree}') -ne '63931f9554fba5b333abe5e2243255cb4a932b26') { throw 'Tree pin mismatch.' }
$Collector = 'experiments/sl-pt-001/state_collector/EAR-0023'
$Tools = Join-Path ([IO.Path]::GetTempPath()) ('EAR-0023-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $Tools -ErrorAction Stop | Out-Null
foreach ($Name in @('codex_reproduce_baseline.py', 'codex_reproduce_ear0022.py')) {
    $Source = git show "${Evidence}:$Collector/$Name"
    if ($LASTEXITCODE -ne 0) { throw "Could not retrieve $Name" }
    $Source | Set-Content -LiteralPath (Join-Path $Tools $Name) -Encoding UTF8 -ErrorAction Stop
}
"Implementation $Impl"
"Evidence $Evidence"
```

## B. Execute local suites and falsifiers

**Working directory:** checkout root and variables from A. **Preconditions:**
Python 3.12 and exact A pins. **Expected:** 214 legacy and 307 intraday tests
pass, then N1–N4 reproduce. A reproduced N2 or N3 is an open finding.
**Stop:** unexpected result or test failure. **Produces:** console evidence,
temporary fixture journals outside the repository. **Network:** blocked by
the runner for Python socket connections. **Credentials:** none. **Broker
state:** unchanged.

```powershell
Set-Location -LiteralPath $Repo -ErrorAction Stop
py -3.12 --version
if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 is unavailable.' }
py -3.12 -B (Join-Path $Tools 'codex_reproduce_baseline.py') $Repo --suites
if ($LASTEXITCODE -ne 0) { throw 'Offline suites failed.' }
py -3.12 -B (Join-Path $Tools 'codex_reproduce_ear0022.py') $Repo
if ($LASTEXITCODE -ne 0) { throw 'Targeted reproduction differs.' }
```

## C. D11 read-only preflight, separate release required

**Working directory:** `harness` at the eventual authorized implementation
pin. **Preconditions:** founder D11 authorization for the named paper account,
approved R20 basis, and review of the exact implementation to be used.
Reverify A and B against any replacement pin. **Expected:** console
`PREFLIGHT_PASS` with `LIVE_READ_ONLY_PAPER` and no failed required checks.
**Stop:** nonzero process exit, failed/missing evidence, wrong environment,
or any required check failure. **Produces:** private
`check_*/preflight_report.json` and `SHA256SUMS.txt`. **Network:** GET to
Alpaca paper and keyless market-data hosts. **Credentials:** paper only,
entered locally as temporary process environment variables. **Broker
state:** no mutation.

Define this helper locally for separately authorized C, F or G. Its
definition alone does not contact Alpaca. Use a fresh shell without broker
variables, which this helper also clears on exit.

```powershell
function Invoke-EarPaperCommand ([string[]]$ChildArguments) {
    try {
        foreach ($Item in @(
            @{ Name = 'APCA_API_KEY_ID'; Prompt = 'Authorized Alpaca PAPER key ID' },
            @{ Name = 'APCA_API_SECRET_KEY'; Prompt = 'Authorized Alpaca PAPER secret' }
        )) {
            $Secure = Read-Host $Item.Prompt -AsSecureString
            $Ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($Secure)
            try {
                [Environment]::SetEnvironmentVariable($Item.Name,
                    [Runtime.InteropServices.Marshal]::PtrToStringBSTR($Ptr), 'Process')
            } finally {
                [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($Ptr)
                $Secure.Dispose()
            }
        }
        & py -3.12 @ChildArguments
        if ($LASTEXITCODE -ne 0) { throw "EAR command exited $LASTEXITCODE. Preserve its artifacts." }
    } finally {
        Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue
    }
}
```

After D11 release only:

```powershell
Set-Location -LiteralPath (Join-Path $Repo 'harness') -ErrorAction Stop
$D11Root = Join-Path $HOME ('EAR-D11-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $D11Root -ErrorAction Stop | Out-Null
Invoke-EarPaperCommand @('-B','-m','sl_pt_001i.preflight','check','--live-read-only','--out',$D11Root)
$D11 = @(Get-ChildItem -LiteralPath $D11Root -Directory -Filter 'check_*')
if ($D11.Count -ne 1) { throw 'Missing or ambiguous D11 evidence directory.' }
$D11Dir = $D11[0].FullName
$ReportPath = Join-Path $D11Dir 'preflight_report.json'
$Report = Get-Content -LiteralPath $ReportPath -Raw -ErrorAction Stop | ConvertFrom-Json -ErrorAction Stop
$Report.verdict
if ($Report.verdict -ne 'PREFLIGHT_PASS' -or $Report.source -ne 'LIVE_READ_ONLY_PAPER' -or $Report.failed) {
    throw 'D11 failed. Preserve evidence and stop for review.'
}
```

## D. Verify and sanitize evidence

**Working directory:** any local directory. **Preconditions:** C evidence
directory or the corresponding private failure evidence. **Expected:**
manifest hash match and a summary containing only whitelisted fields.
**Stop:** missing or unmatched manifest, sensitive fields, or unreviewed
summary. **Produces:** private originals and a reduced evidence summary
outside the repository. **Network:** none. **Credentials:** none.
**Broker state:** unchanged.

```powershell
$ReportPath = Join-Path $D11Dir 'preflight_report.json'
$Manifest = Join-Path $D11Dir 'SHA256SUMS.txt'
$Entry = @(Get-Content -LiteralPath $Manifest -ErrorAction Stop |
    Where-Object { $_ -match '^[0-9a-fA-F]{64}\s+\*?preflight_report\.json$' })
if ($Entry.Count -ne 1) { throw 'Missing or ambiguous report manifest entry.' }
$Expected = ($Entry[0] -split '\s+')[0]
if ((Get-FileHash -LiteralPath $ReportPath -Algorithm SHA256 -ErrorAction Stop).Hash -ne $Expected) {
    throw 'Report manifest mismatch.'
}
$Report = Get-Content -LiteralPath $ReportPath -Raw | ConvertFrom-Json -ErrorAction Stop
$Summary = [ordered]@{
    dispatch = 'EAR-0023'; stage = 'D11'; implementation = $Impl
    verdict = $Report.verdict; source = $Report.source; report_manifest_verified = $true
    checks = @($Report.checks | ForEach-Object { [ordered]@{ check = $_.check; result = $_.result } })
}
$SummaryPath = Join-Path $D11Root 'D11_REVIEW_SUMMARY.json'
$Summary | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $SummaryPath -Encoding UTF8 -ErrorAction Stop
$SummaryPath
```

Keep original report, raw hashes and any journals local. Review the emitted
summary before sharing it. Exclude account IDs, account-derived tags,
credentials, raw responses, order/venue identifiers, cash and position details
from the repository. Review policy inputs separately through the founder's
approved private channel. Return all authorized attempts, including failures.

## E. Prepare a D2 record for explicit adoption

**Working directory:** `harness` at the release candidate. **Preconditions:**
accepted D11 report, verified manifest and founder R20 choice implemented in
the pin. **Expected:** independent digest matches the report; private draft
shows the proposed policy and has no signature. **Stop:** failed D11,
digest mismatch, unresolved R20 decision, or inconsistent asset/account
evidence. **Produces:** private draft only. **Network:** none.
**Credentials:** none. **Broker state:** unchanged.

```powershell
Set-Location -LiteralPath (Join-Path $Repo 'harness') -ErrorAction Stop
$Report = Get-Content -LiteralPath $ReportPath -Raw | ConvertFrom-Json -ErrorAction Stop
if ($Report.verdict -ne 'PREFLIGHT_PASS' -or $Report.source -ne 'LIVE_READ_ONLY_PAPER') { throw 'Accepted D11 PASS required.' }
$Digest = py -3.12 -I -c "import hashlib,json,sys; p=json.load(open(sys.argv[1],encoding='utf-8'))['proposed_policy']; fields={k:str(v) for k,v in p['fields'].items()}; print(hashlib.sha256(json.dumps(fields,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest())" $ReportPath
if ($LASTEXITCODE -ne 0 -or $Digest -ne $Report.proposed_policy.digest) { throw 'Policy digest mismatch.' }
$Fields = $Report.proposed_policy.fields
@"
EAR-0023 D2 DRAFT - no adoption
Implementation $Impl
Policy digest $Digest
R20 USD $($Fields.daily_loss_stop)
R7 USD $($Fields.max_buy_reservation)
R8 USD $($Fields.max_btc_notional)
R12 USD $($Fields.equity_buy_gate)
Minimum BTC $($Fields.min_order_size) / quantity step $($Fields.qty_increment) / price step $($Fields.price_increment)
Founder R20 decision and adoption signature pending
"@ | Set-Content -LiteralPath (Join-Path $D11Root 'D2_PRIVATE_DRAFT.txt') -Encoding UTF8 -ErrorAction Stop
```

## F. D15 read-only smoke, separate release required

**Working directory:** `harness` at the approved implementation.
**Preconditions:** accepted current preflight, privately verified same paper
account and registered state root, exact separately adopted D2 digest,
D15 authorization. **Expected:** `SMOKE_DECLINED`, zero sends, no new
`SEND_INTENT`. **Stop:** mismatch, exception, failed reconciliation or
unexpected order evidence. **Produces:** smoke result, terminal text,
journal snapshot and manifest outside Git. **Network:** read-only GETs.
**Credentials:** the same authorized paper account, through the helper.
**Broker state:** no mutation. Local journal state may change.

```powershell
Set-Location -LiteralPath (Join-Path $Repo 'harness') -ErrorAction Stop
$StateRoot = Read-Host 'Approved private state root outside the repository'
$AdoptedDigest = Read-Host 'Exact separately adopted D2 digest'
if ($AdoptedDigest -ne $Report.proposed_policy.digest) { throw 'D2 mismatch.' }
Invoke-EarPaperCommand @('-B','-m','sl_pt_001i.mode_a','smoke','--preflight-report',$ReportPath,'--adopt-policy-digest',$AdoptedDigest,'--journal-dir',$StateRoot,'--live')
```

## G. D13 attended paper execution, documented and on HOLD

**Working directory:** `harness` at the separately accepted execution commit.
**Preconditions:** all P0s closed and reproduced, accepted D11, adopted D2,
verified D15 on the same binding and one approved state root, exact
session/incident plan, explicit D13 release. **Expected:** user present for
each displayed approval, bounded entry/exit, and independently reviewed
reconciliation. **Stop:** scope or account mismatch, stale approval, unknown
submit, unresolved or inconsistent state. Follow the approved incident plan
with exposure and evidence preserved. **Produces:** run result, terminal
text, journal snapshot and manifest outside Git, or partial evidence on
failure. **Network:** paper and keyless market-data reads plus possible
paper POSTs. **Credentials:** authorized paper account only.
**Broker state:** paper orders and positions can change.

Reference CLI for a future release after reconciliation. The flag records
an operator declaration and grants no founder authority.

```powershell
Set-Location -LiteralPath (Join-Path $Repo 'harness') -ErrorAction Stop
Invoke-EarPaperCommand @('-B','-m','sl_pt_001i.mode_a','run','--preflight-report',$ReportPath,'--adopt-policy-digest',$AdoptedDigest,'--journal-dir',$StateRoot,'--live','--paper-orders-authorized')
```
