# OFC-182 — D15R preparation: runbook and release template (Claude; **preparation only**)

Activation NONE. **This is not a release.** Nothing here authorizes D15R; the founder issues FD-D15R separately. No credentials, broker calls, release consumption or smoke run were made. Founder PowerShell NONE until FD-D15R.

## Pins

| Item | Value |
| --- | --- |
| Accepted candidate | `b4a9233d82a95e88a57b4c71674df6db783125f3`, tree `c2ffb0e5002c49ac2c510b3464835d470afa4754` (FD-C-ACCEPT, OFC-182) |
| D2R policy digest | `700c4ad4db0e7186805a67bd6e09278bfdb7ea86596585439a94eca249445352` |
| Accepted D11R report | `988d235f493d714cb9ac3b29f39bdce1cf2c5b14bd43f155c902d77cdf0a2997` |
| Package commit (this branch) | **`9c3a0e7a9466f20a2ab94c0bc2d9cc57684c6f83`** |

**Package files:**
- `ofc182/d15r_check.py`: blob `100ba546…`, file SHA-256 **`4185886dd6c7bc59b1576a65064099978dc85a5cfd9365bcd36be538c3210255`**. It is a read-only local check with `pre` and `post` modes.
- `ofc182/FD-D15R_RELEASE_TEMPLATE.json`: blob `02f39239…`. Its `TEMPLATE` times make it **refuse by construction**; this was verified (`release times are not YYYY-MM-DDTHH:MM:SSZ`).

## Accepted interface (inspected at `b4a9233`)

**Command** (cwd `<clone>\harness`):
`py -3.12 -B -m sl_pt_001i.p21_paper smoke --release-record R --release-sha256 H --adopt-policy-digest P --d11r-report F --journal-dir ROOT --out DIR`

**Gate**, in this order, before credentials or any I/O:
- the record bytes match the typed lowercase SHA-256;
- the JSON has unique keys and **exactly** these keys: `gate=FD-D15R`, `scope=D15R_SMOKE_NON_SUBMITTING`, `candidate_commit`, `policy_digest`, `d11r_report_sha256`, `experiment_id` (`[A-Z0-9][A-Z0-9-]{2,39}`), `issued_utc`, `expires_utc` (both `YYYY-MM-DDTHH:MM:SSZ`, with issued ≤ now < expires);
- the commit equals HEAD, and tracked files are clean;
- the D11R report SHA-256 equals the release value, and its `proposed_policy` reproduces the typed digest;
- then the **one-use marker** `%LOCALAPPDATA%\SentinelEAR\releases\<sha>.consumed` is created.

**Credentials** come from `APCA_API_KEY_ID` and `APCA_API_SECRET_KEY` in the session.

**Composition, in order:** account read, authority lock, FD-2 binding (D11R receipt, registered root and account commitment), the state lock on `<ROOT>\sl_pt_001i_state_paper`, then resume.
- The smoke builds **only a GET-only broker**. A sealed metadata GET produces one BUY proposal, which is DECLINED.
- The send gate stays closed under smoke. Locks are released in `finally`.

**Output:**
- `D15R SMOKE proposal <12 hex> BUY q=… L=… R=… (non-submitting: declined whatever is typed)`
- the prompt `type anything:`
- `SMOKE_DECLINED`, exit 0.
- Any refusal prints `refused: …` and exits non-zero.

## Precise limitations of the accepted smoke (stated, not claimed as enforced)

1. **No raw account eligibility and no X2 check in the smoke.** It does not apply `raw_eligibility_failures` or the exact live cash/equity policy reproduction (X2). Those run at Step F and PRE_START. The smoke can therefore PASS on an account that Step F would refuse.
2. **First-use root registration.** If no paper root is registered, the smoke registers whatever `--journal-dir` is given. The pre-check refuses before that can happen, and the runbook takes ROOT from the registry, not from guesswork.
3. **The gate checks only the commit and clean tracked files.** It does not check the tree. The pre-check checks the tree.
4. **The release is manual and operator-trusted, with no signature.** The marker is consumed before credentials are read, so any later failure burns the release and a new one is needed. There is no retry.
5. **The release window is checked at start only.** The smoke has no deadlines.
6. **`--out` is required but unused.** The smoke writes no artifact. The public return is the console output plus the post-check.
7. **Stale locks.** A hard kill can leave `authority.lock` or `state.lock`, and the next run refuses with an explicit message. Delete a lock only after the founder confirms no Sentinel process is running.
8. **Byte encoding.** Python accepts a UTF-8 BOM in the record. The SHA-256 binds the exact file bytes, so the hash must be taken from the written file (the runbook does this).

## Offline validation (Linux, CPython 3.12.3; FakeAlpaca; no network or credentials)

At a clean worktree of `b4a9233`:
- Two smokes ran through the accepted `execute` path, each consuming its release. Each printed the proposal line and `SMOKE_DECLINED` with **0 POSTs**.
- `post` on the second release: **D15R_POST_CHECK PASS** (21 checks).
- `post` on an unknown digest: FAIL, because the marker and consumption record are missing.
- `pre` passed every check except "D11R receipt". That failure is expected: the fixture's receipt belongs to its own synthetic report.
- The release written in the template's byte form was accepted by `check_release`; the template itself was refused.
- The worktree stayed clean throughout.

## Runbook — Windows PowerShell 5.1

**Phase 1 — staging.** Network allowed; no credentials. Use a fresh window.

```powershell
$ErrorActionPreference = 'Stop'
$Root = Join-Path $env:USERPROFILE ('ofc182-d15r-' + (Get-Date -Format 'yyyyMMddHHmmss'))
$Repo = Join-Path $Root 'repo'; $Pkg = Join-Path $Root 'package'
$Candidate = 'b4a9233d82a95e88a57b4c71674df6db783125f3'; $Tree = 'c2ffb0e5002c49ac2c510b3464835d470afa4754'
$PkgCommit = '9c3a0e7a9466f20a2ab94c0bc2d9cc57684c6f83'
$Policy = '700c4ad4db0e7186805a67bd6e09278bfdb7ea86596585439a94eca249445352'
$D11R = '988d235f493d714cb9ac3b29f39bdce1cf2c5b14bd43f155c902d77cdf0a2997'
function G { & git @args; if ($LASTEXITCODE -ne 0) { throw "git failed ($LASTEXITCODE)" } }
New-Item -ItemType Directory -Path $Root | Out-Null
G -c core.autocrlf=false clone --no-checkout https://github.com/skyhacker156/Sentinel_EAR.git $Repo
G -C $Repo config core.autocrlf false
G -C $Repo fetch --no-tags origin $Candidate $PkgCommit
G -C $Repo checkout --detach $Candidate
if ((git -C $Repo rev-parse 'HEAD^{tree}') -ne $Tree) { throw 'TREE MISMATCH - STOP' }
if (git -C $Repo status --porcelain --untracked-files=no) { throw 'CHECKOUT NOT CLEAN - STOP' }
$Zip = Join-Path $Root 'pkg.zip'
G -C $Repo archive --format=zip -o $Zip $PkgCommit experiments/sl-pt-001/state_collector/EAR-0025/ofc182
Expand-Archive -LiteralPath $Zip -DestinationPath $Pkg
$Check = Join-Path $Pkg 'experiments\sl-pt-001\state_collector\EAR-0025\ofc182\d15r_check.py'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Check).Hash.ToLower() -ne '4185886dd6c7bc59b1576a65064099978dc85a5cfd9365bcd36be538c3210255') { throw 'CHECK SCRIPT MISMATCH - STOP' }
Write-Host "STAGED $Root"
```

**Phase 2 — read-only pre-check.** No credentials.
- If the D11R report path is unknown, this lists matching files by SHA-256 only:
  `Get-ChildItem $env:USERPROFILE -Recurse -Filter preflight_report.json -ErrorAction SilentlyContinue | Where-Object { (Get-FileHash -Algorithm SHA256 $_.FullName).Hash.ToLower() -eq $D11R } | Select-Object -ExpandProperty FullName`

```powershell
$Report = '<full path printed above>'
$StateRoot = (Get-Content -Raw (Join-Path $env:LOCALAPPDATA 'SentinelEAR\registry\registry.json') | ConvertFrom-Json).paper.root
if (-not $StateRoot) { throw 'NO REGISTERED PAPER ROOT - STOP (first registration is a separate founder decision)' }
Push-Location (Join-Path $Repo 'harness')
py -3.12 -B $Check pre --d11r-report $Report
$Pre = $LASTEXITCODE; Pop-Location
if ($Pre -ne 0) { throw 'PRE-CHECK FAILED - STOP; return the output' }
```

**Expected:** `D15R_PRE_CHECK PASS` (15 checks). Stop on any FAIL.

**Phase 3 — release record.** Only if the founder decides to issue FD-D15R. This writes the founder-issued record and its digest; publishing the JSON and SHA-256 is the release.

```powershell
$Inv = [Globalization.CultureInfo]::InvariantCulture; $F = "yyyy-MM-dd'T'HH:mm:ss'Z'"
$Now = (Get-Date).ToUniversalTime()
$Json = '{"gate":"FD-D15R","scope":"D15R_SMOKE_NON_SUBMITTING","candidate_commit":"' + $Candidate +
        '","policy_digest":"' + $Policy + '","d11r_report_sha256":"' + $D11R +
        '","experiment_id":"SLPT001-P21-RT01","issued_utc":"' + $Now.ToString($F, $Inv) +
        '","expires_utc":"' + $Now.AddMinutes(30).ToString($F, $Inv) + '"}'
$Release = Join-Path $Root 'FD-D15R_release.json'
[IO.File]::WriteAllText($Release, $Json, (New-Object Text.UTF8Encoding $false))
$ReleaseSha = (Get-FileHash -Algorithm SHA256 -LiteralPath $Release).Hash.ToLower()
Get-Content -Raw $Release; Write-Host "FD-D15R SHA-256: $ReleaseSha"
```

**Phase 4 — the smoke.** Only after the explicit FD-D15R release, and within its 30-minute window. At `type anything:`, type `DECLINE` and press Enter.

```powershell
$k = Read-Host 'APCA_API_KEY_ID' -AsSecureString; $s = Read-Host 'APCA_API_SECRET_KEY' -AsSecureString
$B = [Runtime.InteropServices.Marshal]
$env:APCA_API_KEY_ID = $B::PtrToStringBSTR($B::SecureStringToBSTR($k)); $env:APCA_API_SECRET_KEY = $B::PtrToStringBSTR($B::SecureStringToBSTR($s))
Push-Location (Join-Path $Repo 'harness')
try {
  py -3.12 -B -m sl_pt_001i.p21_paper smoke --release-record $Release --release-sha256 $ReleaseSha `
     --adopt-policy-digest $Policy --d11r-report $Report --journal-dir $StateRoot --out (Join-Path $Root 'd15r-out')
  $Smoke = $LASTEXITCODE
} finally { Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue; Pop-Location }
Write-Host "D15R EXIT: $Smoke"
```

**Expected:** the `D15R SMOKE proposal … BUY …` line, then `SMOKE_DECLINED` and `D15R EXIT: 0`. On `refused:` or a traceback, stop. The release is used and is not retried.

**Phase 5 — read-only post-check.** No credentials.

```powershell
Push-Location (Join-Path $Repo 'harness'); py -3.12 -B $Check post --release-sha256 $ReleaseSha; $Post = $LASTEXITCODE; Pop-Location
Write-Host "POST EXIT: $Post"
```

**Expected:** `D15R_POST_CHECK PASS` (21 checks). These confirm:
- one D15R marker bound to candidate, policy and D11R;
- one proposal, which was DECLINED;
- zero `SEND_INTENT`, `ORDER_ACK`, `FILL`, `TERMINAL`, `AUTHORIZATION`, `AMBIGUOUS` and `LEDGER_HALT`;
- sealed metadata observed;
- the release consumed once;
- both locks absent and the journal chain intact.

**Return:** the release JSON and its SHA-256, plus the console output of Phases 2, 4 and 5. **Do not** publish the registered root path, any account identifier or credentials. The pre-check does not print the root unless `--show-root` is given.

## Next

GPT reviews this package; optionally, Codex reviews only this delta. Separately, the founder decides FD-D15R. Step F and D13 remain independently gated, and X2 is enforced at Step F and PRE_START.
