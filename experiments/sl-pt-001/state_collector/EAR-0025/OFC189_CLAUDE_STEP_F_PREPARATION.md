# OFC-189 — Step F GET-only operational renewal package (Claude; **preparation only, not a release**)

Activation NONE. There were no production changes, no regression rerun, no credentials, no broker I/O, and no release was issued or consumed. Founder PowerShell NONE until GPT reviews this package. Step F requires a separate, explicit **FD-STEP-F naming the exact record digest**.

## Exact package

| Item | Value |
| --- | --- |
| Accepted production (unchanged) | `b4a9233d82a95e88a57b4c71674df6db783125f3`, tree `c2ffb0e5002c49ac2c510b3464835d470afa4754` |
| **Package commit** | **`f997a62e99283a6d7b1b3aa94c15fa6e57c88a04`** on `claude/ofc-040-reconstitution` |
| `ofc189/stepf_check.py` | SHA-256 **`0171c684f46fa1cc1d7d83d66a322bfe06061a1c2d21900975b05b361b7ba5fe`** |
| `ofc189/FD-STEP-F_RELEASE_TEMPLATE.json` | SHA-256 `f16470736165ca8bd18161e8a3bac7f1fb1fc5b37ec73575f86b3dacce54eea7`; refuses by construction (verified) |
| Pinned continuity | D2R `700c4ad4…49445352`, D11R `988d235f…37e79c1`, experiment `SLPT001-P21-RT01`, closed D15R release `72647316f7b814288a5db960cacc280e9f03ed9c33d33b36a9a31010f37e79c1` |

The D11R value above is abbreviated; the full digest is `988d235f493d714cb9ac3b29f39bdce1cf2c5b14bd43f155c902d77cdf0a2997`.

## Accepted Step F interface (inspected at `b4a9233`; no guessed flags)

**Command** (cwd `<clone>\harness`):
`py -3.12 -B -E -s -m sl_pt_001i.p21_paper stepf --release-record R --release-sha256 H --adopt-policy-digest P --d11r-report F --journal-dir ROOT --out NEWDIR`

**Release keys:** exactly `gate=FD-STEP-F`, `scope=STEP_F_RENEWAL_GET_ONLY`, `candidate_commit`, `policy_digest`, `d11r_report_sha256`, `experiment_id`, `issued_utc`, `expires_utc`.
- There are no deadline keys; those exist only for D13.
- issued ≤ now < expires is checked at start only.

**Gate, before any credential is read or any network call is made:**
- record bytes match the digest;
- unique keys, exact scope;
- the release window;
- the commit is HEAD with clean tracked files;
- the D11R report hash, and the adopted policy reproducing from it;
- then the one-use marker is consumed.

**Run, in order:**
1. A GET-only broker; the authority lock; FD-2 binding (the D11R receipt, the registered root and the live account commitment); the state lock; resume.
2. The Step F marker, carrying candidate, tree, policy, D11R and experiment.
3. A fresh account read.
4. **Raw eligibility**: JSON-`false` flags, `USD`, `ACTIVE` ×2, multiplier 1.
5. **`check_feasibility("STEP_F")`**: a sealed metadata GET plus a fresh quote. **X2** is enforced here as exact `freeze` reproduction of the adopted fields from live cash and equity; otherwise it refuses with `exact adopted policy fields changed` (that is a STOP, with no refreeze). R7/R8/R12 are also checked here.
6. A fresh reconcile, which must be flat with no open orders.
7. The renewal export (`P21_STEP_F_RENEWAL.json`, `BTCUSD_asset.raw`, `SHA256SUMS`) into the **new** `--out` folder. It is verified by the accepted reader against the local journal and the private provenance.
8. The renewal receipt is recorded under FD-2.
9. Output: `STEP_F_RENEWAL_EXPORTED  folder=<path>`. That path is private; redact it.

## Checker (`stepf_check.py`; read-only, never writes)

**`pre` (22 checks).** It checks the following, failing closed on malformed state:
- the OFC-184 environment and clean-pin checks, and that the evidence folder is outside the clone and does not yet exist;
- the registry, the key, the registered root, and the D11R receipt equal to the registered commitment;
- both locks absent;
- the journal: contiguous seq and an intact chain, nothing unresolved, no halt;
- **D15R closure continuity**: exactly one marker for `72647316…` and no trading event since;
- no D13 attempt yet;
- the D11R report hash, and the D2R policy reproducing from it.

**`post` (30 checks):**
- the same base checks;
- the marker file present (presence only);
- **exactly one Step F journal marker** for the release, bound to candidate, tree, policy, D11R and experiment;
- zero trading events to the journal end;
- **the renewal verifies with the accepted reader**: X2 policy reproduction, the eligibility projection, sizing, quote and metadata freshness, R7/R8/R12, flat and reconciled, and local journal plus private-provenance linkage, pinned to commit, tree, policy, D11R, experiment, stage and side;
- the renewal is bound to this release and this marker;
- the **renewal receipt** equals the registered commitment.

**`post` then prints:** the renewal SHA-256, the account cash and equity with q, L and R, the evidence time, and the **D13 admission deadline = evidence time + 300 s (UTC)**.

**Targeted validation** (Linux, CPython 3.12.3, `-B -E -s`; synthetic bound domain at clean `b4a9233`; synthetic report and policy digests substituted in checker memory only):

| Control | Result |
| --- | --- |
| pre, valid after a D15R-marker fixture | PASS 22/22 |
| pre, evidence folder inside the clone | FAIL |
| pre, uninitialised domain | FAIL closed |
| post, valid | PASS 30/30, and the deadline was printed |
| post, unknown release | FAIL |
| post, re-manifested tampered renewal (q) | FAIL (reader) |
| post, missing renewal receipt | FAIL |
| **X2 drift** (equity 2999.99) | Step F itself refused with `exact adopted policy fields changed`; post FAIL |

Simulated POSTs: 0. The clone stayed clean.

## Handoff semantics (H = 300 s; no extension and no new authority)

**What D13 checks at admission:**
- now − min(renewal quote time, metadata receipt) ≤ 300 s;
- the same experiment, policy, D11R, commit and tree;
- the renewal is linked to the local journal and provenance;
- **no** later trading, feasibility or experiment record. A second Step F or smoke supersedes the renewal.
- After that, D13 runs a **fresh PRE_START**: raw eligibility, X2 and a fresh quote.

**D13 record:** it carries entry = issued + 5 min and exit = entry + 20 min. It needs nothing from Step F, but it must be authorized before it is used.

**Practical sequencing (a founder choice; I implement neither as a default):**
- **S-1 — consecutive.** The founder decides FD-STEP-F, runs Step F and the post-check, then creates the D13 record and decides FD-D13 naming its digest, then runs D13. All of this must happen **before the printed admission deadline**: about 4 minutes after `post`. Feasible only if both decisions are taken by the founder in-session.
- **S-2 — rehearsal, then a fresh renewal.** This Step F serves as a reviewed rehearsal (GPT reconciles its output). Later, a **new** FD-STEP-F and Step F run immediately before D13 under S-1 timing. One extra release is consumed; no evidence is extended.

The D13 runbook is a separate package that has not been prepared in this cycle.

## PowerShell 5.1

**Phase 1 — stage.** Use a fresh window; no credentials.

```powershell
$ErrorActionPreference = 'Stop'
Remove-Item Env:PYTHONPATH, Env:PYTHONHOME, Env:PYTHONSTARTUP -ErrorAction SilentlyContinue
function G { $o = & git @args; if ($LASTEXITCODE -ne 0) { throw "git failed ($LASTEXITCODE)" }; $o }
$Root = Join-Path $env:USERPROFILE ('ofc189-stepf-' + (Get-Date -Format 'yyyyMMddHHmmss'))
$Repo = Join-Path $Root 'repo'; $Pkg = Join-Path $Root 'package'; $Out = Join-Path $Root 'stepf-evidence'
$Candidate = 'b4a9233d82a95e88a57b4c71674df6db783125f3'; $Tree = 'c2ffb0e5002c49ac2c510b3464835d470afa4754'
$PkgCommit = 'f997a62e99283a6d7b1b3aa94c15fa6e57c88a04'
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
G -C $Repo archive --format=zip -o $Zip $PkgCommit experiments/sl-pt-001/state_collector/EAR-0025/ofc189
Expand-Archive -LiteralPath $Zip -DestinationPath $Pkg
$Check = Join-Path $Pkg 'experiments\sl-pt-001\state_collector\EAR-0025\ofc189\stepf_check.py'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Check).Hash.ToLower() -ne '0171c684f46fa1cc1d7d83d66a322bfe06061a1c2d21900975b05b361b7ba5fe') { throw 'CHECKER MISMATCH - STOP' }
$Ofc153 = Join-Path $env:TEMP 'ofc153-8344e97c76654965ab899edae0f2fa8f\evidence\check_2026-12-05T194744Z_e8d998'
$Report = Get-ChildItem -LiteralPath $Ofc153 -Recurse -File -Filter 'preflight_report.json' -ErrorAction SilentlyContinue |
          Where-Object { (Get-FileHash -Algorithm SHA256 -LiteralPath $_.FullName).Hash.ToLower() -eq $D11R } |
          Select-Object -First 1 -ExpandProperty FullName
if (-not $Report) { throw 'ACCEPTED D11R REPORT NOT FOUND - STOP' }
$StateRoot = (Get-Content -Raw -LiteralPath (Join-Path $env:LOCALAPPDATA 'SentinelEAR\registry\registry.json') | ConvertFrom-Json).paper.root
if (-not $StateRoot) { throw 'NO REGISTERED PAPER ROOT - STOP' }
Write-Host 'STAGED'
```

**Phase 2 — pre-check.**

```powershell
Push-Location (Join-Path $Repo 'harness')
try { py -3.12 -B -E -s $Check pre --d11r-report $Report --out $Out; $Pre = $LASTEXITCODE } finally { Pop-Location }
if ($Pre -ne 0) { throw 'PRE-CHECK FAILED - STOP; return redacted output' }
```

**Expected:** `STEPF_PRE_CHECK PASS checks=22 failed=0`.

**Phase 3 — create the exact record, then STOP.** This is not authority.

```powershell
$Inv = [Globalization.CultureInfo]::InvariantCulture; $F = "yyyy-MM-dd'T'HH:mm:ss'Z'"; $Now = (Get-Date).ToUniversalTime()
$Json = '{"gate":"FD-STEP-F","scope":"STEP_F_RENEWAL_GET_ONLY","candidate_commit":"' + $Candidate + '","policy_digest":"' + $Policy +
        '","d11r_report_sha256":"' + $D11R + '","experiment_id":"SLPT001-P21-RT01","issued_utc":"' + $Now.ToString($F, $Inv) +
        '","expires_utc":"' + $Now.AddMinutes(30).ToString($F, $Inv) + '"}'
$Release = Join-Path $Root 'FD-STEP-F_release.json'
[IO.File]::WriteAllText($Release, $Json, (New-Object Text.UTF8Encoding $false))
$ReleaseSha = (Get-FileHash -Algorithm SHA256 -LiteralPath $Release).Hash.ToLower()
Write-Host $Json; Write-Host "RECORD SHA-256: $ReleaseSha  -- STOP: run only after FD-STEP-F names this exact digest, within 30 minutes of issued_utc"
```

**Phase 4 — one attempt, only after the explicit FD-STEP-F naming `$ReleaseSha`.** This is GET-only: no prompt and no order.

```powershell
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Release).Hash.ToLower() -ne $ReleaseSha) { throw 'RECORD CHANGED - STOP' }
if ((Get-Content -Raw -LiteralPath (Join-Path $env:LOCALAPPDATA 'SentinelEAR\registry\registry.json') | ConvertFrom-Json).paper.root -ne $StateRoot) { throw 'REGISTERED ROOT CHANGED - STOP' }
Push-Location (Join-Path $Repo 'harness')
try { py -3.12 -B -E -s $Check pre --d11r-report $Report --out $Out; $Pre2 = $LASTEXITCODE } finally { Pop-Location }
if ($Pre2 -ne 0) { throw 'PRE-CHECK FAILED IMMEDIATELY BEFORE STEP F - STOP' }
$StepF = $null; $k = $null; $s = $null
try {
  $k = Read-Host 'APCA_API_KEY_ID' -AsSecureString
  $s = Read-Host 'APCA_API_SECRET_KEY' -AsSecureString
  $M = [Runtime.InteropServices.Marshal]
  $b = $M::SecureStringToBSTR($k); try { $env:APCA_API_KEY_ID = $M::PtrToStringBSTR($b) } finally { $M::ZeroFreeBSTR($b) }
  $b = $M::SecureStringToBSTR($s); try { $env:APCA_API_SECRET_KEY = $M::PtrToStringBSTR($b) } finally { $M::ZeroFreeBSTR($b) }
  Push-Location (Join-Path $Repo 'harness')
  try {
    py -3.12 -B -E -s -m sl_pt_001i.p21_paper stepf --release-record $Release --release-sha256 $ReleaseSha `
       --adopt-policy-digest $Policy --d11r-report $Report --journal-dir $StateRoot --out $Out
    $StepF = $LASTEXITCODE
  } finally { Pop-Location }
} finally {
  Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue
  if ($k) { $k.Dispose() }; if ($s) { $s.Dispose() }
}
Write-Host "STEP F EXIT: $StepF"
```

**Expected:** `STEP_F_RENEWAL_EXPORTED  folder=…` (redact the path), then `STEP F EXIT: 0`. **STOP** on any `refused:` line, including `exact adopted policy fields changed` (an X2 failure: no refreeze), on ineligibility, on a traceback, or on an interruption. There is no retry and no lock or marker removal.

**Phase 5 — post-check, immediately.**

```powershell
Push-Location (Join-Path $Repo 'harness')
try { py -3.12 -B -E -s $Check post --d11r-report $Report --release-sha256 $ReleaseSha --out $Out; $Post = $LASTEXITCODE } finally { Pop-Location }
Write-Host "POST EXIT: $Post"
```

**Expected:** `STEPF_POST_CHECK PASS checks=30 failed=0`, plus the `INFO` lines: the renewal SHA-256, the account values, and the D13 admission deadline. Close the window afterwards.

**Return** (redacted):
- the record JSON and its SHA-256;
- the Phase 2, 4 and 5 console output, without private paths;
- the renewal SHA-256, and optionally `P21_STEP_F_RENEWAL.json`. It holds cash and equity and eligibility flags, but no account identifier.

## Limitations

- The live credential-to-account binding is established inside Step F, not by the pre-check.
- The renewal is valid for D13 for only 300 s from its evidence time. It is superseded by any later experiment or feasibility record.
- Native Windows execution of this package is unobserved.
- The marker file cannot count historical consumptions.
- D13 remains separately gated. FD-C-7 P-A, FD-V-2 and full FD-C-3 certification are preserved.
