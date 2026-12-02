# EAR-0024 | Founder PowerShell package

Activation: NONE. **The baseline offline stage is available now.** The
corrected candidate and an executable D13 release are separate dependencies.
Use the exact implementation and evidence hashes confirmed by GPT.

## A. Synchronize and run the offline baseline

Use the clean existing Sentinel_EAR checkout. GitHub access is used only to
fetch evidence. Offline test processes block Python socket connections.
No broker credentials are needed. The commands produce temporary review
scripts and console test evidence. Stop on a pin mismatch or test failure.

```powershell
Set-Location -LiteralPath (Join-Path $HOME 'Sentinel_EAR') -ErrorAction Stop
$Repo = (Get-Location).Path
$Baseline = '9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65'
$Dirty = git status --porcelain
if ($LASTEXITCODE -ne 0 -or $Dirty) { throw 'Use a clean Sentinel_EAR checkout.' }
git fetch --no-tags origin refs/heads/claude/ear-0022-final-preparation
if ($LASTEXITCODE -ne 0) { throw 'Baseline fetch failed.' }
git fetch --no-tags origin refs/heads/codex/ear-0024-independent-closure
if ($LASTEXITCODE -ne 0) { throw 'Independent evidence fetch failed.' }
$Evidence = git rev-parse FETCH_HEAD
if ($LASTEXITCODE -ne 0) { throw 'Independent evidence pin unavailable.' }
git switch --detach $Baseline
if ($LASTEXITCODE -ne 0 -or (git rev-parse HEAD) -ne $Baseline) { throw 'Baseline pin mismatch.' }
$Tools = Join-Path ([IO.Path]::GetTempPath()) ('EAR-0024-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $Tools -ErrorAction Stop | Out-Null
$Sources = @{
    'run_suites.py' = 'experiments/sl-pt-001/state_collector/EAR-0023/codex_reproduce_baseline.py'
    'run_closure.py' = 'experiments/sl-pt-001/state_collector/EAR-0024/codex_closure_checks.py'
}
foreach ($Name in $Sources.Keys) {
    $Text = git show "${Evidence}:$($Sources[$Name])"
    if ($LASTEXITCODE -ne 0) { throw "Unable to read $Name at $Evidence" }
    $Text | Set-Content -LiteralPath (Join-Path $Tools $Name) -Encoding UTF8 -ErrorAction Stop
}
"Baseline $Baseline; evidence $Evidence"
py -3.12 --version
if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 unavailable.' }
py -3.12 -B (Join-Path $Tools 'run_suites.py') $Repo --suites
if ($LASTEXITCODE -ne 0) { throw 'Baseline suite failure.' }
py -3.12 -B (Join-Path $Tools 'run_closure.py') $Repo --expect-baseline
if ($LASTEXITCODE -ne 0) { throw 'Unexpected baseline reproduction.' }
```

Expected: 214 legacy and 307 intraday tests pass; ten named baseline defect
signatures reproduce; five controls pass. The expected defect return does
not authorize any later stage.

## B. Corrected candidate offline, pending implementation pin

Use the same repository root and temporary runners from A. Use the exact
commit and branch supplied by GPT after candidate publication. This is a
staged command sequence. The fixture setup must first be reconciled with
the actual candidate interface and pinned test package. GitHub access is
for fetching code; test processes remain offline. Stop on a mismatch,
failure, or unreviewed fixture adaptation. Return commands, pins and
test results. Broker state and credentials are outside this step.

```powershell
Set-Location -LiteralPath $Repo -ErrorAction Stop
$Candidate = '<full corrected implementation commit from GPT>'
$CandidateBranch = '<corrected implementation branch from GPT>'
if ($Candidate -notmatch '^[0-9a-fA-F]{40}$' -or $CandidateBranch.StartsWith('<')) {
    throw 'Corrected candidate has not been pinned.'
}
git fetch --no-tags origin "refs/heads/$CandidateBranch"
if ($LASTEXITCODE -ne 0) { throw 'Corrected candidate fetch failed.' }
git switch --detach $Candidate
if ($LASTEXITCODE -ne 0 -or (git rev-parse HEAD) -ne $Candidate) { throw 'Candidate pin mismatch.' }
py -3.12 -B (Join-Path $Tools 'run_suites.py') $Repo --suites
if ($LASTEXITCODE -ne 0) { throw 'Candidate suite failure.' }
py -3.12 -B (Join-Path $Tools 'run_closure.py') $Repo
if ($LASTEXITCODE -ne 0) { throw 'Candidate closure or control check failed.' }
```

Expected: applicable suites and all adapted independent strict-mode checks
pass. Setup errors, blocked positive paths or a broader suite count do not
establish closure. Review actual startup, state and broker call traces.

## C through G. Separately governed stages

| Stage | Working directory and prerequisite | Expected evidence and stop | Network, credentials, broker effect |
| --- | --- | --- | --- |
| C · D11 | `harness` at the implementation GPT accepts, after separate D11 release and verified private account binding | Read-only preflight PASS and verified local report hash. Stop on any mismatch or required check failure. Preserve raw private report. | Paper GETs and keyless quote GETs; authorized paper credentials handled privately on founder machine; no broker mutation. |
| D · Export | Private evidence folder, after artifact verification and explicit approval of the exact whitelist | Sanitized result only. Stop if schema is unknown or output includes a disallowed field. | Offline; no credentials or broker mutation. |
| E · D2 | `harness` at same candidate, after D11 and founder R20 choice | Independently recomputed digest and private draft. Stop on differing freeze basis or digest. Adoption requires explicit founder action. | Offline; no credentials or broker mutation. |
| F · D15 | `harness`, same candidate and same verified account/state root, after D2 and separate D15 release | Smoke declined, zero new intents, zero POSTs, verified private journal evidence. Stop on any mismatch or unexpected broker state. | Read-only GETs and private paper credentials; no broker mutation. Local journal can change. |
| G · D13 | `harness`, separately accepted execution pin, all closures and D15 evidence reviewed, explicit D13 release | One attended, bounded and reconciled paper round trip or an accurately classified failure. Stop on scope, account, timing or evidence mismatch and follow the agreed incident rule. | Paper POST possible, separate founder paper credentials and authority required. Paper broker state can change. |

Exact corrected C, E, F and G invocations depend on the accepted pin and
its verified interface. EAR-0023 commands describe the old pin and must
not be used as the corrected-candidate release. Do not combine D15 and D13
in one runnable script.

### Evidence export rule for GPT reconciliation

Resolve the competing export proposals with one procedure: preserve the
exact report, receipt, manifests, account-binding material, logs and
private policy inputs locally, byte-for-byte. A repository return may
contain only explicitly approved, reviewed whitelist fields: dispatch,
stage, exact code/test pins, verdict, allowed per-check statuses, refusal
class and counts, and booleans such as `private_hash_verified`. Do not
publish raw reports, response headers, account/order identifiers,
hashes derived from those identifiers or raw sensitive account data.
A redacted copy cannot substitute for the original in private
verification. The actual D2 digest and derivation inputs remain private
unless separately authorized for disclosure. The public summary never
adopts a policy or changes an execution gate.
