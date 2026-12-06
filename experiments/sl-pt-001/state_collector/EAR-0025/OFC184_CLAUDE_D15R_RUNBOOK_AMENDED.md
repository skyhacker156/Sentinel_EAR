# OFC-184 — Amended D15R runbook and checker (Claude; **preparation only, not a release**)

Activation NONE. There were no production changes, no regression rerun, no credentials, no broker I/O, no real private state, and no usable release was issued or consumed. Founder PowerShell NONE until GPT reviews this package. The smoke itself requires a separate, explicit FD-D15R naming the exact record digest.

## Exact package

| Item | Value |
| --- | --- |
| Accepted production (unchanged) | `b4a9233d82a95e88a57b4c71674df6db783125f3`, tree `c2ffb0e5002c49ac2c510b3464835d470afa4754` |
| **Package commit** | **`0932da6110d7dc42b6816797977bd81af3c36e1a`** on `claude/ofc-040-reconstitution` |
| `ofc182/d15r_check.py` (amended) | SHA-256 **`688e5080cfeb7586da0a54f0ff9a4bee956339e988184934fe8b4ee643825c5c`** |
| `ofc182/FD-D15R_RELEASE_TEMPLATE.json` (unchanged; refuses by construction) | SHA-256 `127eae5a3b63ed9a0bdcd482f40e49239e253a830a9bb63f62a339b59291768d` |

This runbook supersedes `2751fea`.

## The six OFC-183 amendments

1. **Clean checkout and interpreter.**
   - The checker requires HEAD and tree, and `git status --porcelain --untracked-files=all --ignored` must exit 0 with empty output. All of this happens before importing any harness code.
   - It also requires no `PYTHONPATH`/`PYTHONHOME`/`PYTHONSTARTUP`, `-E -s` mode, the harness folder as the working directory, and modules loaded from this clone only.
   - The runbook uses a checked `G` wrapper that returns output and throws on any native error, clears those three variables, and runs Python with `-B -E -s`.
2. **D11R report discovery.** The runbook first searches the recorded OFC-153 evidence folder under `%TEMP%`, matching the full SHA-256 with `Get-FileHash -LiteralPath`. There is no profile-wide scan. If the report is not there, stop. The path stays local.
3. **Receipt and root continuity.**
   - `pre` requires that the private receipt at the accepted D11R digest and the registered paper commitment are both non-empty and equal (constant-time comparison, never printed).
   - The root is read from the registry. It is re-read immediately before the smoke and must be unchanged; there is never a new registration.
   - The live credential-to-account binding is established only by the smoke. That limit is stated.
4. **Record creation is separate from authority.**
   - Phase 3 only writes and hashes the exact bytes, and then stops.
   - Authority exists only once the founder's FD-D15R names that exact digest.
   - There is one attempt, starting within the 30-minute window.
   - Stop on a non-zero exit, missing output, an interruption, or a non-zero post-check. Evidence is preserved; there is no retry, and no lock or marker removal. Any lock disposition is a separate decision.
5. **Credential handling.**
   - An outer `try/finally` encloses the prompts, conversion, location change and invocation.
   - Each `SecureStringToBSTR` pointer is freed with `ZeroFreeBSTR` in its own `finally`.
   - Both environment variables are removed and both `SecureString`s disposed in the outer `finally`. There is a nested `Push-Location/Pop-Location` `finally`, and nothing is printed.
   - Managed plaintext copies cannot be guaranteed erased; close the window afterwards.
6. **The post-check proves the decline specifically.**
   - Seq values must be contiguous and equal to their physical index, and the hash chain must verify.
   - Exactly one journal marker must match the release, located by physical index, and bound to the candidate, policy and D11R.
   - The order must then be: sealed `proposal`-stage metadata, then exactly one **BUY** `PROPOSAL`, then one `DECLINED` with the **same full 64-hex id**, whose first 12 characters must equal the console prefix typed from the smoke line.
   - There must be zero trading events from the marker to the journal end, so run the post-check immediately.
   - Marker-file presence is reported as presence only, not as a count of consumptions.

Malformed registry or journal content fails closed. The lock paths are `%LOCALAPPDATA%\SentinelEAR\authority.lock` and `<registered root>\sl_pt_001i_state_paper\state.lock`.

**Check counts:**
- `pre`: **20** checks.
- `post`: **28** checks. A failure early in either mode ends the run with fewer checks.

## Targeted validation (Linux, CPython 3.12.3, `-B -E -s`; synthetic bound domain at clean `b4a9233`; synthetic report and policy digests substituted in checker memory only)

| Control | Result |
| --- | --- |
| pre, valid | PASS 20/20 |
| pre, wrong receipt commitment | FAIL (receipt ≠ registered commitment) |
| pre, malformed registry | FAIL closed |
| post, valid (approval-like input still declined) | PASS 28/28 |
| post, wrong console prefix | FAIL |
| post, unknown release | FAIL (marker file and journal marker) |
| post, authority lock held | FAIL |
| post, rehashed journal: proposal side EXIT | FAIL (not BUY) |
| post, rehashed journal: decline names another id | FAIL |
| post, rehashed journal: non-contiguous seq | FAIL (seq / chain) |
| post, rehashed journal: SEND_INTENT after marker | FAIL (unresolved and trading events) |
| post, untracked file in checkout | FAIL (not clean) before imports |
| run without `-E -s` | FAIL (interpreter isolation) |

Simulated POSTs: **0**. The clone stayed clean.

## PowerShell 5.1

**Phase 1 — stage.** Network allowed; no credentials. Open a fresh window.

```powershell
$ErrorActionPreference = 'Stop'
Remove-Item Env:PYTHONPATH, Env:PYTHONHOME, Env:PYTHONSTARTUP -ErrorAction SilentlyContinue
function G { $o = & git @args; if ($LASTEXITCODE -ne 0) { throw "git failed ($LASTEXITCODE)" }; $o }
$Root = Join-Path $env:USERPROFILE ('ofc184-d15r-' + (Get-Date -Format 'yyyyMMddHHmmss'))
$Repo = Join-Path $Root 'repo'; $Pkg = Join-Path $Root 'package'
$Candidate = 'b4a9233d82a95e88a57b4c71674df6db783125f3'; $Tree = 'c2ffb0e5002c49ac2c510b3464835d470afa4754'
$PkgCommit = '0932da6110d7dc42b6816797977bd81af3c36e1a'
$Policy = '700c4ad4db0e7186805a67bd6e09278bfdb7ea86596585439a94eca249445352'
$D11R = '988d235f493d714cb9ac3b29f39bdce1cf2c5b14bd43f155c902d77cdf0a2997'
New-Item -ItemType Directory -Path $Root | Out-Null
G -c core.autocrlf=false clone --no-checkout https://github.com/skyhacker156/Sentinel_EAR.git $Repo | Out-Null
G -C $Repo config core.autocrlf false
G -C $Repo fetch --no-tags origin $Candidate $PkgCommit | Out-Null
G -C $Repo checkout --detach $Candidate 2>$null | Out-Null
if ((G -C $Repo rev-parse 'HEAD^{tree}') -ne $Tree) { throw 'TREE MISMATCH - STOP' }
if (G -C $Repo status --porcelain --untracked-files=all --ignored) { throw 'CHECKOUT NOT CLEAN - STOP' }
$Zip = Join-Path $Root 'pkg.zip'
G -C $Repo archive --format=zip -o $Zip $PkgCommit experiments/sl-pt-001/state_collector/EAR-0025/ofc182
Expand-Archive -LiteralPath $Zip -DestinationPath $Pkg
$Check = Join-Path $Pkg 'experiments\sl-pt-001\state_collector\EAR-0025\ofc182\d15r_check.py'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Check).Hash.ToLower() -ne '688e5080cfeb7586da0a54f0ff9a4bee956339e988184934fe8b4ee643825c5c') { throw 'CHECKER MISMATCH - STOP' }
Write-Host 'STAGED'
```

**Phase 2 — pre-check.** Read-only; no credentials.

```powershell
$Ofc153 = Join-Path $env:TEMP 'ofc153-8344e97c76654965ab899edae0f2fa8f\evidence\check_2026-12-05T194744Z_e8d998'
$Report = Get-ChildItem -LiteralPath $Ofc153 -Recurse -File -Filter 'preflight_report.json' -ErrorAction SilentlyContinue |
          Where-Object { (Get-FileHash -Algorithm SHA256 -LiteralPath $_.FullName).Hash.ToLower() -eq $D11R } |
          Select-Object -First 1 -ExpandProperty FullName
if (-not $Report) { throw 'ACCEPTED D11R REPORT NOT FOUND IN OFC153 FOLDER - STOP (founder disposition)' }
$StateRoot = (Get-Content -Raw -LiteralPath (Join-Path $env:LOCALAPPDATA 'SentinelEAR\registry\registry.json') | ConvertFrom-Json).paper.root
if (-not $StateRoot) { throw 'NO REGISTERED PAPER ROOT - STOP (no new registration)' }
Push-Location (Join-Path $Repo 'harness')
try { py -3.12 -B -E -s $Check pre --d11r-report $Report; $Pre = $LASTEXITCODE } finally { Pop-Location }
if ($Pre -ne 0) { throw 'PRE-CHECK FAILED - STOP; return redacted output' }
```

**Expected:** `D15R_PRE_CHECK PASS checks=20 failed=0`.

**Phase 3 — create the exact record, then STOP.** This is not authority.

```powershell
$Inv = [Globalization.CultureInfo]::InvariantCulture; $F = "yyyy-MM-dd'T'HH:mm:ss'Z'"; $Now = (Get-Date).ToUniversalTime()
$Json = '{"gate":"FD-D15R","scope":"D15R_SMOKE_NON_SUBMITTING","candidate_commit":"' + $Candidate + '","policy_digest":"' + $Policy +
        '","d11r_report_sha256":"' + $D11R + '","experiment_id":"SLPT001-P21-RT01","issued_utc":"' + $Now.ToString($F, $Inv) +
        '","expires_utc":"' + $Now.AddMinutes(30).ToString($F, $Inv) + '"}'
$Release = Join-Path $Root 'FD-D15R_release.json'
[IO.File]::WriteAllText($Release, $Json, (New-Object Text.UTF8Encoding $false))
$ReleaseSha = (Get-FileHash -Algorithm SHA256 -LiteralPath $Release).Hash.ToLower()
Write-Host $Json; Write-Host "RECORD SHA-256: $ReleaseSha  -- STOP: smoke only after FD-D15R names this exact digest, within 30 minutes of issued_utc"
```

**Phase 4 — one attempt, only after the explicit FD-D15R naming `$ReleaseSha`.** Use the same window. At `type anything:`, type `DECLINE`.

```powershell
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Release).Hash.ToLower() -ne $ReleaseSha) { throw 'RECORD CHANGED - STOP' }
$Now2 = (Get-Content -Raw -LiteralPath (Join-Path $env:LOCALAPPDATA 'SentinelEAR\registry\registry.json') | ConvertFrom-Json).paper.root
if ($Now2 -ne $StateRoot) { throw 'REGISTERED ROOT CHANGED - STOP' }
Push-Location (Join-Path $Repo 'harness')
try { py -3.12 -B -E -s $Check pre --d11r-report $Report; $Pre2 = $LASTEXITCODE } finally { Pop-Location }
if ($Pre2 -ne 0) { throw 'PRE-CHECK FAILED IMMEDIATELY BEFORE SMOKE - STOP' }
$Smoke = $null; $k = $null; $s = $null
try {
  $k = Read-Host 'APCA_API_KEY_ID' -AsSecureString
  $s = Read-Host 'APCA_API_SECRET_KEY' -AsSecureString
  $M = [Runtime.InteropServices.Marshal]
  $b = $M::SecureStringToBSTR($k); try { $env:APCA_API_KEY_ID = $M::PtrToStringBSTR($b) } finally { $M::ZeroFreeBSTR($b) }
  $b = $M::SecureStringToBSTR($s); try { $env:APCA_API_SECRET_KEY = $M::PtrToStringBSTR($b) } finally { $M::ZeroFreeBSTR($b) }
  Push-Location (Join-Path $Repo 'harness')
  try {
    py -3.12 -B -E -s -m sl_pt_001i.p21_paper smoke --release-record $Release --release-sha256 $ReleaseSha `
       --adopt-policy-digest $Policy --d11r-report $Report --journal-dir $StateRoot --out (Join-Path $Root 'd15r-out')
    $Smoke = $LASTEXITCODE
  } finally { Pop-Location }
} finally {
  Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue
  if ($k) { $k.Dispose() }; if ($s) { $s.Dispose() }
}
Write-Host "D15R EXIT: $Smoke"
```

**Expected:** `D15R SMOKE proposal <12 hex> BUY q=… L=… R=… (non-submitting: declined whatever is typed)`, then `SMOKE_DECLINED`, then `D15R EXIT: 0`. Anything else, including an interruption, means STOP. There is no retry and no lock or marker removal.

**Phase 5 — post-check, immediately.** No credentials.

```powershell
$Prefix = Read-Host 'Type the 12 hex characters printed after "D15R SMOKE proposal"'
Push-Location (Join-Path $Repo 'harness')
try { py -3.12 -B -E -s $Check post --release-sha256 $ReleaseSha --console-prefix $Prefix; $Post = $LASTEXITCODE } finally { Pop-Location }
Write-Host "POST EXIT: $Post"
```

**Expected:** `D15R_POST_CHECK PASS checks=28 failed=0`. Close the window afterwards.

**Return:** the record JSON and its SHA-256, plus the console output of Phases 2, 4 and 5. Redact any private path, for example in a traceback. Never include credentials, account identifiers, commitments or the registered root.

## Remaining limitations (unchanged and stated)

- The smoke does not check raw account eligibility or X2. Step F and PRE_START enforce them.
- Native Windows execution of this package is unobserved, as are the actual receipt, root and account continuity, a fresh quote, and the founder release.
- The marker file cannot count historical consumptions.
- Step F and D13 remain separately gated, and full certification remains intact.
