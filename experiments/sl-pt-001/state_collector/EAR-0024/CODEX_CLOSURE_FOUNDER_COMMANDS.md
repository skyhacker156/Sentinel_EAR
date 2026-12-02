# EAR-0024-CX founder relay

**HOLD. Activation NONE.** The only commands released here are for offline verification of the reviewed candidate. The manifest and command flow were exercised with Linux equivalents. This PowerShell sequence awaits Windows reproduction.

## 1. GitHub synchronization and offline checks

Use the existing `$HOME\Sentinel_EAR` checkout. The fetch contacts GitHub. Python tests use synthetic fixtures and disable socket connections. Code and evidence are read into temporary directories, separate from the execution checkout and paper state.

```powershell
$ErrorActionPreference = 'Stop'
$Repo = Join-Path $HOME 'Sentinel_EAR'
$Review = Read-Host 'Full Codex closure commit from the publication receipt'
$Candidate = '5b36b845f95f4130dc9e0bcea7f4fa007982326d'
$Tree = 'adaf53992bbe8339be6e1b3056a007c983f3bd59'
if ($Review -notmatch '^[0-9a-fA-F]{40}$') { throw 'A full closure commit is required.' }

git -C $Repo fetch --no-tags origin refs/heads/claude/ear-0024-closure refs/heads/codex/ear-0024-final-independent-closure
if ($LASTEXITCODE -ne 0) { throw 'GitHub fetch failed.' }
$ActualTree = git -C $Repo rev-parse "${Candidate}^{tree}"
if ($LASTEXITCODE -ne 0 -or $ActualTree -ne $Tree) { throw 'Candidate tree mismatch.' }

$Tmp = Join-Path ([IO.Path]::GetTempPath()) ('EAR-0024-CX-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $Tmp | Out-Null
$State = 'experiments/sl-pt-001/state_collector'
$Code = Join-Path $Tmp 'implementation'
$ReviewDir = Join-Path $Tmp 'review'
$CodeZip = Join-Path $Tmp 'implementation.zip'
$ReviewZip = Join-Path $Tmp 'review.zip'
git -C $Repo archive --format=zip "--output=$CodeZip" $Candidate
if ($LASTEXITCODE -ne 0) { throw 'Implementation archive failed.' }
git -C $Repo archive --format=zip "--output=$ReviewZip" $Review -- "$State/EAR-0024" "$State/EAR-0023/codex_reproduce_baseline.py"
if ($LASTEXITCODE -ne 0) { throw 'Closure archive failed.' }
Expand-Archive -LiteralPath $CodeZip -DestinationPath $Code
Expand-Archive -LiteralPath $ReviewZip -DestinationPath $ReviewDir

$Package = Join-Path $ReviewDir "$State/EAR-0024"
foreach ($Line in (Get-Content -LiteralPath (Join-Path $Package 'CODEX_CLOSURE_SHA256SUMS.txt'))) {
    if ($Line -notmatch '^([0-9a-f]{64})  (.+)$') { throw 'Invalid manifest line.' }
    $Expected = $Matches[1]
    $Item = Join-Path $Package $Matches[2]
    if ((Get-FileHash -LiteralPath $Item -Algorithm SHA256).Hash -ne $Expected) {
        throw "Checksum mismatch for $Item"
    }
}
py -3.12 --version
if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 is unavailable.' }
py -3.12 -B (Join-Path $ReviewDir "$State/EAR-0023/codex_reproduce_baseline.py") $Code --suites
if ($LASTEXITCODE -ne 0) { throw 'Suite failure.' }
py -3.12 -B (Join-Path $Package 'codex_closure_checks.py') $Code
if ($LASTEXITCODE -ne 0) { throw 'Original closure/control check failed.' }
py -3.12 -B (Join-Path $Package 'ear0024_fr_regressions.py') $Code --expect-reviewed
if ($LASTEXITCODE -ne 0) { throw 'FR counterexample result changed.' }
py -3.12 -B (Join-Path $Package 'ear0024_cx_targeted.py') $Code --option A --expect-reviewed
if ($LASTEXITCODE -ne 0) { throw 'Final targeted result changed.' }
'HOLD — known blocking behavior reproduced. End of offline verification.'
```

Return the two commit pins, candidate tree, Python version, test counts and named outcomes. The expected return is 214 legacy and 328 intraday passes, 15 original strict check and control passes, five FR counterexamples and two final targeted counterexamples. Any mismatch stops the sequence and goes to GPT. The two expected-counterexample flags reproduce this **HOLD**. For a replacement review, first verify that the fixtures still isolate the registry and broker. Adapt fixture interfaces as needed, then omit both flags, use the selected R20 option and require each corrected invariant to pass.

## 2. Distinct decisions and operation boundaries

| Stage | Action after the relevant release | Stop |
| --- | --- | --- |
| **D11 · read-only broker** | After independent closure of CX-01/02/03 and the CX-05 recovery defect, pin the implementation, choose R20 and receive separate D11 authorization. Run one fresh authenticated paper read-only preflight in the eventual D13 account and authority context. Verify the original manifest and keep the report private. | Failed required check, incorrect pin or missing authenticated continuity. |
| **D2 · offline adoption** | Use the accepted D11 evidence to derive and independently verify the exact private digest. Record the adopted formula, policy, D16 rounding and D18/D8 rules in an explicit founder decision. The approved public return can report digest-check agreement. | Any policy, report, digest, or private scope discrepancy. |
| **D15 · read-only broker, local journal changes** | After D2 adoption and separate D15 authorization, run smoke using the same pin, authenticated account and exclusive state root. Verify deliberate decline, zero intents, zero POSTs and the private checksum/journal results. | Any unexpected order path, stale preflight, unknown exposure or evidence mismatch. |
| **D13 · order-capable paper operation** | After D15 review and a separate explicit D13 release, use the same scope and signed incident procedure for one attended round trip with a separate approval for each leg. Preserve the outcome and independently reconstruct it. | Any unresolved acknowledgment, exposure, continuity or reconciliation discrepancy moves to the signed incident procedure. |

Connected PowerShell invocations require the replacement pin and its verified CLI. The online stages remain held at this review. One fresh D11, one independent digest comparison and one state root suffice for the accepted scope while it remains fresh. D15 and D13 stay distinct.
