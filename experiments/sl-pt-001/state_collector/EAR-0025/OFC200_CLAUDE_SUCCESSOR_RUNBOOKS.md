# OFC-200 — Successor (FD-AUTH-1 single START) readiness and execution runbooks (Claude; **preparation only**)

> **Re-pinned by OFC-203** to the corrected successor `4e8a2d6` (tree `952f2632`), package commit `1d89b3a`, checker SHA-256 `4306735a…`. The FD-D13S template now names the corrected candidate (SHA-256 `5c656db8…`; it still refuses by construction) and the OFC-197 predecessor `962e94dc…`. The successor experiment id `SLPT001-P21-RT02` must differ from the predecessor's (`SLPT001-P21-RT01`), and the code now refuses any other predecessor or any START chaining.

Activation NONE. There were no production changes, no releases, no credentials, no broker I/O and no orders. Prior journal and closure evidence are only read.

**Prerequisites before any step beyond Phases 1–2:**
- **Acceptance** of successor `4e8a2d6d153d5aa8b44cdede4b50d090f7c18d94` (tree `952f263230a0c371da48d43e837220a121f06323`). It is **not yet accepted**.
- A **renewed explicit FD-C-7 P-A** adoption for this successor.
- The founder's **cap value**.
- Separate exact-digest **FD-STEP-F (RT02)** and **FD-D13S** decisions.

## Exact package

| Item | Value |
| --- | --- |
| **Package commit** | **`1d89b3a00ed62253653f2ca95ace3a8ee0e92955`** on `claude/ofc-040-reconstitution` |
| `ofc200/succ_check.py` | SHA-256 **`4306735aa3b63934f83d5a23960ee493fcb88c6c1ffc512785a5a4ce8455bd18`**; read-only; modes `pre` / `stepf-post` / `admit` / `post` |
| `ofc200/FD-D13S_RELEASE_TEMPLATE.json` | SHA-256 `5c656db8…188b` (re-pinned by OFC-203); refuses by construction (verified) |
| Pinned continuity | D2R `700c4ad4…49445352`; D11R `988d235f…0a2997`; experiment **`SLPT001-P21-RT02`** |
| Closed D15R release | `72647316…79c1` |
| **Predecessor** (OFC-197 NO_ENTRY) | closure `962e94dc14289492ee74b94686efef1b02409b0651004c7d82e475375cb38734`, release `3332fc3d…a5d` |

## Checker (read-only; fails closed; prints no private path, commitment or credential)

All modes check:
- the successor commit and tree, a fully clean clone, `-E -s` mode, and folders outside the clone;
- the registry and root, the D11R receipt equal to the registered commitment, and both locks absent;
- the journal: contiguous seq and an intact chain, nothing unresolved, no halt;
- the D11R file and that the D2R policy reproduces from it;
- D15R continuity;
- that the **predecessor** is the OFC-197 NO_ENTRY closure, re-verified against this journal with the successor's own `verify_predecessor`, and bound to release `3332fc3d…`.

**Mode-specific checks:**

| Mode | Checks | Adds |
| --- | --- | --- |
| `pre` | 21 | No D13 attempt after the predecessor; the Step F folder does not exist yet. |
| `stepf-post` | 24 | Exactly one RT02 Step F marker for the release; the renewal receipt; the renewal verifies (accepted reader, pinned RT02 and successor tree). Prints the START admission deadline and seconds remaining. |
| `admit` | 24 | The renewal is admissible **now** (300 s), belongs to the named Step F release, and is not superseded or used. Prints the seconds remaining. |
| `post` | 28 | Exactly one START attempt and exactly two D13 attempts in total. The marker binds candidate, tree, policy, D11R, experiment, renewal, predecessor and `SINGLE_START`. Closure and **latency** verify. Every authorization is `SINGLE_START:<sha>` (none human). One START record with 0 human prompts. At most one entry order. Prints the outcome, the certification and the latency rows. |

**Targeted validation** (Linux, CPython 3.12.3, `-B -E -s`; synthetic domain at clean `8b577a3`, repeated with identical results at the corrected `4e8a2d6` under OFC-203; the real successor `execute` path; synthetic report, policy and predecessor digests substituted in checker memory only):

| Control | Result |
| --- | --- |
| Predecessor: a real manual D13 attempt, declined | NO_ENTRY |
| pre | PASS 21/21 |
| stepf-post | PASS 24/24 (298 s remaining) |
| admit | PASS 24/24 |
| admit, wrong Step F release | FAIL |
| **START** | `AUTO BUY` and `AUTO EXIT` with no prompt (any prompt raises); buy and sell POSTs; `ROUND_TRIP_COMPLETED_FLAT certified=no` |
| post | PASS 28/28, latency rows printed |
| post, unknown release | FAIL |
| admit after START | FAIL (predecessor no longer latest) |
| post with a tampered predecessor folder | FAIL |

The clone stayed clean. Synthetic latency values are 0 because the fixture clock does not advance; they are not real measurements.

## Sequencing (consecutive; nothing is extended; any failure or timeout means STOP and a separate disposition)

1. **Phases 1–2.** Do these now: stage and pre-check.
2. **RT02 Step F.** Create the record, then the founder's FD-STEP-F naming its digest, then Step F, then `stepf-post`.
3. **`admit`.** If fewer than 120 s remain, STOP.
4. **FD-D13S record** (issued now; entry +300 s; exit +1500 s; predecessor `962e94dc…`; the founder's cap), then the founder's FD-D13S naming its digest.
5. **`admit` again, then START.** There is one prompt for credentials only; after that there are **no per-order prompts**.
6. **`post`, immediately.**

## PowerShell 5.1 (fresh window)

**Phase 1 — stage.** No credentials.

```powershell
$ErrorActionPreference = 'Stop'
Remove-Item Env:PYTHONPATH, Env:PYTHONHOME, Env:PYTHONSTARTUP -ErrorAction SilentlyContinue
function G { $o = & git @args; if ($LASTEXITCODE -ne 0) { throw "git failed ($LASTEXITCODE)" }; $o }
$Root = Join-Path $env:USERPROFILE ('ofc200-succ-' + (Get-Date -Format 'yyyyMMddHHmmss'))
$Repo = Join-Path $Root 'repo'; $Pkg = Join-Path $Root 'package'; $Out = Join-Path $Root 'stepf-rt02'; $StartOut = Join-Path $Root 'start-rt02'
$Candidate = '4e8a2d6d153d5aa8b44cdede4b50d090f7c18d94'; $Tree = '952f263230a0c371da48d43e837220a121f06323'
$PkgCommit = '1d89b3a00ed62253653f2ca95ace3a8ee0e92955'
$Policy = '700c4ad4db0e7186805a67bd6e09278bfdb7ea86596585439a94eca249445352'
$D11R = '988d235f493d714cb9ac3b29f39bdce1cf2c5b14bd43f155c902d77cdf0a2997'
$PredSha = '962e94dc14289492ee74b94686efef1b02409b0651004c7d82e475375cb38734'
New-Item -ItemType Directory -Path $Root | Out-Null
G -c core.autocrlf=false clone --no-checkout https://github.com/skyhacker156/Sentinel_EAR.git $Repo | Out-Null
G -C $Repo config core.autocrlf false
G -C $Repo fetch --no-tags origin $Candidate $PkgCommit | Out-Null
G -C $Repo checkout --detach $Candidate 2>$null | Out-Null
if ((G -C $Repo rev-parse 'HEAD^{tree}') -ne $Tree) { throw 'TREE MISMATCH - STOP' }
if (G -C $Repo status --porcelain --untracked-files=all --ignored) { throw 'CHECKOUT NOT CLEAN - STOP' }
$Zip = Join-Path $Root 'pkg.zip'
G -C $Repo archive --format=zip -o $Zip $PkgCommit experiments/sl-pt-001/state_collector/EAR-0025/ofc200
Expand-Archive -LiteralPath $Zip -DestinationPath $Pkg
$Check = Join-Path $Pkg 'experiments\sl-pt-001\state_collector\EAR-0025\ofc200\succ_check.py'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Check).Hash.ToLower() -ne '4306735aa3b63934f83d5a23960ee493fcb88c6c1ffc512785a5a4ce8455bd18') { throw 'CHECKER MISMATCH - STOP' }
$Ofc153 = Join-Path $env:TEMP 'ofc153-8344e97c76654965ab899edae0f2fa8f\evidence\check_2026-12-05T194744Z_e8d998'
$Report = Get-ChildItem -LiteralPath $Ofc153 -Recurse -File -Filter 'preflight_report.json' -ErrorAction SilentlyContinue |
          Where-Object { (Get-FileHash -Algorithm SHA256 -LiteralPath $_.FullName).Hash.ToLower() -eq $D11R } | Select-Object -First 1 -ExpandProperty FullName
if (-not $Report) { throw 'ACCEPTED D11R REPORT NOT FOUND - STOP' }
# predecessor: the OFC-190 D13 evidence folder, located by its closure hash only (bounded search)
$Pred = Get-ChildItem -LiteralPath $env:USERPROFILE -Directory -Filter 'ofc189-stepf-*' | ForEach-Object { Join-Path $_.FullName 'd13-evidence' } |
        Where-Object { (Test-Path -LiteralPath (Join-Path $_ 'P21_OPERATIONAL_CLOSURE.json')) -and
                       (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $_ 'P21_OPERATIONAL_CLOSURE.json')).Hash.ToLower() -eq $PredSha } |
        Select-Object -First 1
if (-not $Pred) { throw 'PREDECESSOR CLOSURE (962e94dc...) NOT FOUND - STOP (never recreate it)' }
$StateRoot = (Get-Content -Raw -LiteralPath (Join-Path $env:LOCALAPPDATA 'SentinelEAR\registry\registry.json') | ConvertFrom-Json).paper.root
if (-not $StateRoot) { throw 'NO REGISTERED PAPER ROOT - STOP' }
function Chk { Push-Location (Join-Path $Repo 'harness'); try { py -3.12 -B -E -s -u $Check @args --d11r-report $Report --predecessor $Pred | Out-Host; $LASTEXITCODE } finally { Pop-Location } }
Write-Host 'STAGED'
```

**Phase 2 — pre-check.**

```powershell
if ((Chk pre --out $Out)[-1] -ne 0) { throw 'PRE FAILED - STOP; return redacted output' }
```

**Expected:** `SUCC_PRE_CHECK PASS checks=21 failed=0`. Return the redacted output, then **stop here** until acceptance and the decisions listed at the top.

**Phase 3 — RT02 Step F.** Create the record, then FD-STEP-F, then run.

```powershell
$Inv = [Globalization.CultureInfo]::InvariantCulture; $F = "yyyy-MM-dd'T'HH:mm:ss'Z'"
function NowUtc { $n = (Get-Date).ToUniversalTime(); $n.AddTicks(-($n.Ticks % [TimeSpan]::TicksPerSecond)) }
$N = NowUtc
$SJson = '{"gate":"FD-STEP-F","scope":"STEP_F_RENEWAL_GET_ONLY","candidate_commit":"' + $Candidate + '","policy_digest":"' + $Policy +
         '","d11r_report_sha256":"' + $D11R + '","experiment_id":"SLPT001-P21-RT02","issued_utc":"' + $N.ToString($F, $Inv) +
         '","expires_utc":"' + $N.AddMinutes(30).ToString($F, $Inv) + '"}'
$SRel = Join-Path $Root 'FD-STEP-F_rt02.json'; [IO.File]::WriteAllText($SRel, $SJson, (New-Object Text.UTF8Encoding $false))
$SSha = (Get-FileHash -Algorithm SHA256 -LiteralPath $SRel).Hash.ToLower(); Write-Host $SJson; Write-Host "FD-STEP-F RT02 SHA-256: $SSha  -- STOP until FD-STEP-F names it"
```

**After the founder's FD-STEP-F naming `$SSha`**, define the credential helper and run Step F:

```powershell
function WithCreds([scriptblock]$Body) {
  $k = $null; $s = $null
  try {
    $k = Read-Host 'APCA_API_KEY_ID' -AsSecureString; $s = Read-Host 'APCA_API_SECRET_KEY' -AsSecureString
    $M = [Runtime.InteropServices.Marshal]
    $b = $M::SecureStringToBSTR($k); try { $env:APCA_API_KEY_ID = $M::PtrToStringBSTR($b) } finally { $M::ZeroFreeBSTR($b) }
    $b = $M::SecureStringToBSTR($s); try { $env:APCA_API_SECRET_KEY = $M::PtrToStringBSTR($b) } finally { $M::ZeroFreeBSTR($b) }
    Push-Location (Join-Path $Repo 'harness'); try { & $Body | Out-Host; $LASTEXITCODE } finally { Pop-Location }
  } finally { Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue; if ($k) { $k.Dispose() }; if ($s) { $s.Dispose() } }
}
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $SRel).Hash.ToLower() -ne $SSha) { throw 'RECORD CHANGED - STOP' }
if ((Chk pre --out $Out)[-1] -ne 0) { throw 'PRE FAILED - STOP' }
$rc = WithCreds { py -3.12 -B -E -s -u -m sl_pt_001i.p21_paper stepf --release-record $SRel --release-sha256 $SSha --adopt-policy-digest $Policy --d11r-report $Report --journal-dir $StateRoot --out $Out }
Write-Host "STEP F EXIT: $($rc[-1])"
if ($rc[-1] -ne 0) { throw 'STEP F FAILED - STOP (no retry)' }
if ((Chk stepf-post --out $Out --release-sha256 $SSha)[-1] -ne 0) { throw 'STEP F POST FAILED - STOP' }
```

**Expected:** `STEP_F_RENEWAL_EXPORTED` (redact the path), `SUCC_STEPF_POST_CHECK PASS checks=24`, and the seconds remaining.

**Phase 4 — admission, then the FD-D13S record.** `$Cap` is the founder's value, for example `'10.21'`. It must be ≥ the R printed by `stepf-post` or the entry is refused; it never widens policy.

```powershell
if ((Chk admit --renewal $Out --stepf-release-sha256 $SSha)[-1] -ne 0) { throw 'ADMISSION FAILED - STOP' }
$Cap = '<founder value d.dd>'
$N = NowUtc
$DJson = '{"gate":"FD-D13S","scope":"D13S_SINGLE_START_ROUND_TRIP","candidate_commit":"' + $Candidate + '","policy_digest":"' + $Policy +
         '","d11r_report_sha256":"' + $D11R + '","experiment_id":"SLPT001-P21-RT02","issued_utc":"' + $N.ToString($F, $Inv) +
         '","entry_deadline_utc":"' + $N.AddSeconds(300).ToString($F, $Inv) + '","exit_deadline_utc":"' + $N.AddSeconds(1500).ToString($F, $Inv) +
         '","expires_utc":"' + $N.AddSeconds(1500).ToString($F, $Inv) + '","predecessor_closure_sha256":"' + $PredSha +
         '","max_buy_reservation_usd":"' + $Cap + '"}'
$DRel = Join-Path $Root 'FD-D13S_rt02.json'; [IO.File]::WriteAllText($DRel, $DJson, (New-Object Text.UTF8Encoding $false))
$DSha = (Get-FileHash -Algorithm SHA256 -LiteralPath $DRel).Hash.ToLower(); Write-Host $DJson; Write-Host "FD-D13S SHA-256: $DSha  -- START only after FD-D13S names it"
```

**Phase 5 — the single START.** Only after FD-D13S naming `$DSha`, and before the printed admission deadline. **Do not type anything after the credentials; there are no order prompts.** Do not close the window or press Ctrl+C.

```powershell
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $DRel).Hash.ToLower() -ne $DSha) { throw 'RECORD CHANGED - STOP' }
if ((Get-Content -Raw -LiteralPath (Join-Path $env:LOCALAPPDATA 'SentinelEAR\registry\registry.json') | ConvertFrom-Json).paper.root -ne $StateRoot) { throw 'ROOT CHANGED - STOP' }
if ((Chk admit --renewal $Out --stepf-release-sha256 $SSha)[-1] -ne 0) { throw 'ADMISSION FAILED IMMEDIATELY BEFORE START - STOP' }
$rc = WithCreds { py -3.12 -B -E -s -u -m sl_pt_001i.p21_paper start --release-record $DRel --release-sha256 $DSha --adopt-policy-digest $Policy --d11r-report $Report --journal-dir $StateRoot --out $StartOut --renewal $Out --predecessor-closure $Pred }
Write-Host "START EXIT: $($rc[-1])"
```

**Expected console:**
- `AUTO BUY <id12> q=… L=… R=… (single START)`.
- After a fill: about 2 minutes of hold, then `AUTO EXIT <id12> …`.
- A further `AUTO EXIT` may appear only after a terminally resolved exit, within the exit deadline.
- Finally `<CLASSIFICATION>  certified=<yes|no>  folder=…` (redact the path) and `START EXIT: 0`.
- `EXIT refused`, `EXIT not proposed`, `refused:` or a traceback means stop and report. There is no retry.

**Phase 6 — post-check, immediately.**

```powershell
$P = (Chk post --renewal $Out --release-sha256 $DSha --out $StartOut)[-1]; Write-Host "POST EXIT: $P"
```

**Expected:** `SUCC_POST_CHECK PASS checks=28 failed=0`, plus the outcome and latency `INFO` lines. Close the window afterwards.

## Reading the result (unchanged from OFC-190)

| Classification | Meaning |
| --- | --- |
| `EXITED_PENDING_ATTRIBUTION` | The likely result with an intraday BTC fee. The bound is conditional on the recorded discrepancy only. |
| `ROUND_TRIP_COMPLETED_FLAT` | Still `certified=no` (no positive fee evidence). |
| `NO_ENTRY` | `certified=yes` means only that there were no fills. |
| `RESIDUAL` / `UNRESOLVED` | Separate founder disposition; no automatic action. |

No fill, exit or flatness is guaranteed. **The latency rows** separate:
- machine time: authorization → intent → send boundary, on the host clock;
- quote-relative intervals: these mix the **venue and host clocks**;
- START → send.

**Return** (redacted): the console output of each phase and the closure, renewal and record SHA-256s. Never include credentials, account identifiers, the root, commitments or private paths.

## Limitations

- **Console output.** The helpers pipe Python output to `Out-Host` (with `-u`, unbuffered) so it shows live while only the exit code is returned to the caller.

- Native Windows execution is unobserved.
- The bounded predecessor search assumes the OFC-189 `ofc189-stepf-*` layout; if it is not found, STOP and never recreate it.
- The Phase 3–5 timing window is about 4 minutes, the same as before.
- The `--at-utc-ns` option exists for offline validation only.
