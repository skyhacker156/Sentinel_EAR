# OFC-220 — Claude return: RT03 admission binding, checker alignment and re-pinned package (**preparation only**)

Activation NONE. No broker I/O, orders, credentials, releases or founder PowerShell were executed. Author tests are
not independent acceptance.

**Provenance.** This work follows the founder-relayed OFC-220 instruction. No OFC-218 or OFC-220 dispatch, and no
independent finding, was published on any branch at the time of work. The four items below are my reading of the
instruction against the code.

## 1. Exact pins

| Item | Value |
|---|---|
| Candidate | **`b9b9a0ef49643bd78b299fb87bd11c77014dfdf4`**, tree **`83291825abad421b540d3613d0eedff2c19511b9`** (branch `claude/ofc-220-admission`, parent `01c16c1`) |
| Production delta | `p21_paper.py` +8 lines, admission only. The FD-MKT-1 mechanism, predecessor binding, policy/D2R `700c4ad4…`, D11R `988d235f…`, X2, deadlines and certification are byte-unchanged. |
| Package commit | **`a4300d525603f983d29f0beb6fa9e890186bd4bb`** (`ofc220/`). The OFC-218 package `e30eb7c` is superseded but kept. |
| `ofc220/rt03_check.py` | SHA-256 **`1dc1fde238616ce13fcd21a74ccf43cf4961ac9807b80183e003401df3ae272c`** |
| `ofc220/FD-D13S_RT03_RELEASE_TEMPLATE.json` | SHA-256 `0fc991c0932d29c68b63d70c03af9a5893e81da64818297265e1f89708781cfc` (template only) |

## 2. Changes

1. **Exact RT03 identity at admission.** `check_release("start")` now refuses any `experiment_id` other than
   `SLPT001-P21-RT03`. Before, any well-formed ID passed admission. The RT03 Step F renewal is bound to the same ID
   through the existing renewal admission.
2. **$15.00 ceiling at admission.** `max_buy_reservation_usd` must be in (0, 15.00]. Before, the bound was the
   format only (≤ 9999.99). A lower cap is still allowed and never widens policy.
3. **Checker cap evidence** (`post`). The START marker cap must equal the `P21_START_AUTHORITY` cap. It must lie in
   (0, 15.00] and bound every recorded BUY reservation. The cap is printed.
4. **Checker: legitimate pre-proposal refusals** (`post`). The OFC-218 FD-MKT-1 audit required exactly one BUY
   proposal, so a legitimate cap, deadline, R7/R8 or unresolved-order refusal would have **failed** `post`. Now the
   audit accepts:
   - one BUY proposal at ceil(ask × 1.0005), sent only if marketable; or
   - zero proposals with a recorded BUY `P21_PROPOSAL_REFUSED`, nothing sent, and a `NO_ENTRY` outcome.
5. **Actual predecessor folder discovery** (runbook). The OFC-218 runbook looked only in `ofc200-succ-*\start-rt02`.
   The search now goes by **closure hash only**, across every `ofc*` folder under the profile and each one's
   immediate subfolders, whatever the folder names are.
   - It reports the number of matches.
   - An optional `$PredOverride` path is hash-checked the same way.
   - Nothing is ever recreated, and the checker re-verifies the chosen folder against the journal.

## 3. Evidence (author-run, Linux, offline)

| Suite | Result |
|---|---|
| `ofc218/test_mkt_headroom.py` | **16/16**: +G12 exact identity (RT02/RT04/suffix/prefix/fixture/lowercase refused); +G13 ceiling (15.00/14.99/10.21/0.01 accepted; 15.01/16.00/100.00/9999.99 refused) |
| `ofc199/test_single_start.py` | 11/11. Direct gate tests now use the production identity. |
| `ofc164/test_p21_paper.py` | 31/31 |
| `tests_i/test_i4_execution.py` | 30/30 |

**New mutation controls (3/3 killed):**
- ceiling removed → G13;
- identity check removed → G12;
- ceiling raised to 16.00 → G13.

The OFC-218 mutants are unaffected: the code they target is unchanged.

**Package rehearsal.** This used the exact checker bytes, a clean worktree at `b9b9a0e` and `-B -E -s`. The history
ran D15R → RT01 manual NO_ENTRY → RT02 START canceled ZERO → RT03 on the actual RT02 quotes. Each RT03 scenario
uses a fresh history.

| RT03 scenario | Outcome | `post` |
|---|---|---|
| Fill (send ask 43717.82) | L 43737.01758 sent → exit 43706.7 → `ROUND_TRIP_COMPLETED_FLAT`, certified=no | **PASS 30/30** (pre 21, stepf-post 24, admit 24) |
| Cap refusal (cap 10.00 < R 10.21) | no proposal recorded, nothing sent, `NO_ENTRY` | **PASS 30/30** (previously FAIL) |
| Entry deadline passed | no proposal, nothing sent, `NO_ENTRY` | **PASS 30/30** (previously FAIL) |
| FD-MKT-1 backstop (send ask 43740.00) | proposal recorded, not sent, `NO_ENTRY` | PASS 30/30 |
| Cap 16.00 injected below admission | round trip | **FAIL** (cap evidence), as required |
| Unknown release / admit after START / tampered predecessor | — | FAIL closed |

## 4. Founder decisions

1. Independent acceptance of `b9b9a0e` and package `a4300d5`.
2. FD-STEP-F RT03 by exact digest.
3. FD-D13S RT03 by exact digest, naming:
   - predecessor `2f973d44…`;
   - headroom `"5"`;
   - cap `"15.00"`;
   - experiment `SLPT001-P21-RT03`.

The OFC-218 sequencing is unchanged.

## 5. PowerShell 5.1 (fresh window)

**Phase 1 — stage, then pre-check.** No credentials.

```powershell
$ErrorActionPreference = 'Stop'
Remove-Item Env:PYTHONPATH, Env:PYTHONHOME, Env:PYTHONSTARTUP -ErrorAction SilentlyContinue
function G { $o = & git @args; if ($LASTEXITCODE -ne 0) { throw "git failed ($LASTEXITCODE)" }; $o }
$Root = Join-Path $env:USERPROFILE ('ofc220-rt03-' + (Get-Date -Format 'yyyyMMddHHmmss'))
$Repo = Join-Path $Root 'repo'; $Pkg = Join-Path $Root 'package'; $Out = Join-Path $Root 'stepf-rt03'; $StartOut = Join-Path $Root 'start-rt03'
$Candidate = 'b9b9a0ef49643bd78b299fb87bd11c77014dfdf4'; $Tree = '83291825abad421b540d3613d0eedff2c19511b9'
$PkgCommit = 'a4300d525603f983d29f0beb6fa9e890186bd4bb'
$Policy = '700c4ad4db0e7186805a67bd6e09278bfdb7ea86596585439a94eca249445352'
$D11R = '988d235f493d714cb9ac3b29f39bdce1cf2c5b14bd43f155c902d77cdf0a2997'
$PredSha = '2f973d44fe1e4176be3f3fcafe5bea3b60e3c1e8eb08acc2630a8e60f9862141'
New-Item -ItemType Directory -Path $Root | Out-Null
G -c core.autocrlf=false clone --no-checkout https://github.com/skyhacker156/Sentinel_EAR.git $Repo | Out-Null
G -C $Repo config core.autocrlf false
G -C $Repo fetch --no-tags origin $Candidate $PkgCommit | Out-Null
G -C $Repo checkout --detach $Candidate 2>$null | Out-Null
if ((G -C $Repo rev-parse 'HEAD^{tree}') -ne $Tree) { throw 'TREE MISMATCH - STOP' }
if (G -C $Repo status --porcelain --untracked-files=all --ignored) { throw 'CHECKOUT NOT CLEAN - STOP' }
$Zip = Join-Path $Root 'pkg.zip'
G -C $Repo archive --format=zip -o $Zip $PkgCommit experiments/sl-pt-001/state_collector/EAR-0025/ofc220
Expand-Archive -LiteralPath $Zip -DestinationPath $Pkg
$Check = Join-Path $Pkg 'experiments\sl-pt-001\state_collector\EAR-0025\ofc220\rt03_check.py'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Check).Hash.ToLower() -ne '1dc1fde238616ce13fcd21a74ccf43cf4961ac9807b80183e003401df3ae272c') { throw 'CHECKER MISMATCH - STOP' }
$Ofc153 = Join-Path $env:TEMP 'ofc153-8344e97c76654965ab899edae0f2fa8f\evidence\check_2026-12-05T194744Z_e8d998'
$Report = Get-ChildItem -LiteralPath $Ofc153 -Recurse -File -Filter 'preflight_report.json' -ErrorAction SilentlyContinue |
          Where-Object { (Get-FileHash -Algorithm SHA256 -LiteralPath $_.FullName).Hash.ToLower() -eq $D11R } | Select-Object -First 1 -ExpandProperty FullName
if (-not $Report) { throw 'ACCEPTED D11R REPORT NOT FOUND - STOP' }
# predecessor: the actual RT02 START evidence folder, DISCOVERED BY CLOSURE HASH ONLY (read-only, bounded to ofc*
# folders directly under the profile and their immediate subfolders; any folder name is accepted if the hash matches)
$PredOverride = ''   # optional: paste the RT02 START evidence folder path if known; it is hash-checked like any other
$Cands = foreach ($d in @(Get-ChildItem -LiteralPath $env:USERPROFILE -Directory -Filter 'ofc*' -ErrorAction SilentlyContinue)) {
  foreach ($x in @($d) + @(Get-ChildItem -LiteralPath $d.FullName -Directory -ErrorAction SilentlyContinue)) { $x.FullName }
}
if ($PredOverride) { $Cands = @($PredOverride) }
$Found = @($Cands | Where-Object { $f = Join-Path $_ 'P21_OPERATIONAL_CLOSURE.json'
                                    (Test-Path -LiteralPath $f -PathType Leaf) -and
                                    (Get-FileHash -Algorithm SHA256 -LiteralPath $f).Hash.ToLower() -eq $PredSha } | Sort-Object -Unique)
Write-Host "RT02 CLOSURE FOLDERS MATCHING 2f973d44...: $($Found.Count)"
if ($Found.Count -lt 1) { throw 'RT02 CLOSURE (2f973d44...) NOT FOUND - STOP (never recreate it; set $PredOverride only to an existing folder)' }
$Pred = $Found[0]
$StateRoot = (Get-Content -Raw -LiteralPath (Join-Path $env:LOCALAPPDATA 'SentinelEAR\registry\registry.json') | ConvertFrom-Json).paper.root
if (-not $StateRoot) { throw 'NO REGISTERED PAPER ROOT - STOP' }
function Chk { Push-Location (Join-Path $Repo 'harness'); try { py -3.12 -B -E -s -u $Check @args --d11r-report $Report --predecessor $Pred | Out-Host; $LASTEXITCODE } finally { Pop-Location } }
if ((Chk pre --out $Out)[-1] -ne 0) { throw 'PRE FAILED - STOP; return redacted output' }
```

**Expected:** `RT02 CLOSURE FOLDERS MATCHING 2f973d44...: 1` (2 or more is acceptable only for byte-identical copies; the checker re-verifies the chosen folder) and `SUCC_PRE_CHECK PASS checks=21 failed=0`. Return the redacted output, then stop until the acceptances.

**Phase 2 — RT03 Step F record**, then FD-STEP-F.

```powershell
$Inv = [Globalization.CultureInfo]::InvariantCulture; $F = "yyyy-MM-dd'T'HH:mm:ss'Z'"
function NowUtc { $n = (Get-Date).ToUniversalTime(); $n.AddTicks(-($n.Ticks % [TimeSpan]::TicksPerSecond)) }
$N = NowUtc
$SJson = '{"gate":"FD-STEP-F","scope":"STEP_F_RENEWAL_GET_ONLY","candidate_commit":"' + $Candidate + '","policy_digest":"' + $Policy +
         '","d11r_report_sha256":"' + $D11R + '","experiment_id":"SLPT001-P21-RT03","issued_utc":"' + $N.ToString($F, $Inv) +
         '","expires_utc":"' + $N.AddMinutes(30).ToString($F, $Inv) + '"}'
$SRel = Join-Path $Root 'FD-STEP-F_rt03.json'; [IO.File]::WriteAllText($SRel, $SJson, (New-Object Text.UTF8Encoding $false))
$SSha = (Get-FileHash -Algorithm SHA256 -LiteralPath $SRel).Hash.ToLower(); Write-Host $SJson; Write-Host "FD-STEP-F RT03 SHA-256: $SSha  -- STOP until FD-STEP-F names it"
```

**Phase 3 — Step F.** Run only after the founder's FD-STEP-F names `$SSha`.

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
if ((Chk admit --renewal $Out --stepf-release-sha256 $SSha)[-1] -ne 0) { throw 'ADMISSION FAILED - STOP' }
```

**Expected:**
- `STEP_F_RENEWAL_EXPORTED` (redact the path);
- `SUCC_STEPF_POST_CHECK PASS checks=24`;
- `SUCC_ADMIT_CHECK PASS checks=24`, with the R value and the seconds remaining. If fewer than 120 s remain, STOP.

**Phase 4 — FD-D13S RT03 record**, then FD-D13S. The cap is fixed at `15.00`; the headroom at `"5"`.

```powershell
$N = NowUtc
$DJson = '{"gate":"FD-D13S","scope":"D13S_SINGLE_START_ROUND_TRIP","candidate_commit":"' + $Candidate + '","policy_digest":"' + $Policy +
         '","d11r_report_sha256":"' + $D11R + '","experiment_id":"SLPT001-P21-RT03","issued_utc":"' + $N.ToString($F, $Inv) +
         '","entry_deadline_utc":"' + $N.AddSeconds(300).ToString($F, $Inv) + '","exit_deadline_utc":"' + $N.AddSeconds(1500).ToString($F, $Inv) +
         '","expires_utc":"' + $N.AddSeconds(1500).ToString($F, $Inv) + '","predecessor_closure_sha256":"' + $PredSha +
         '","max_buy_reservation_usd":"15.00","entry_limit_headroom_bps":"5"}'
$DRel = Join-Path $Root 'FD-D13S_rt03.json'; [IO.File]::WriteAllText($DRel, $DJson, (New-Object Text.UTF8Encoding $false))
$DSha = (Get-FileHash -Algorithm SHA256 -LiteralPath $DRel).Hash.ToLower(); Write-Host $DJson; Write-Host "FD-D13S RT03 SHA-256: $DSha  -- START only after FD-D13S names it"
```

**Phase 5 — the single START.** Run only after FD-D13S names `$DSha`, and before the admission deadline. Do not type
anything after the credentials. Do not close the window or press Ctrl+C.

```powershell
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $DRel).Hash.ToLower() -ne $DSha) { throw 'RECORD CHANGED - STOP' }
if ((Get-Content -Raw -LiteralPath (Join-Path $env:LOCALAPPDATA 'SentinelEAR\registry\registry.json') | ConvertFrom-Json).paper.root -ne $StateRoot) { throw 'ROOT CHANGED - STOP' }
if ((Chk admit --renewal $Out --stepf-release-sha256 $SSha)[-1] -ne 0) { throw 'ADMISSION FAILED IMMEDIATELY BEFORE START - STOP' }
$rc = WithCreds { py -3.12 -B -E -s -u -m sl_pt_001i.p21_paper start --release-record $DRel --release-sha256 $DSha --adopt-policy-digest $Policy --d11r-report $Report --journal-dir $StateRoot --out $StartOut --renewal $Out --predecessor-closure $Pred }
Write-Host "START EXIT: $($rc[-1])"
$P = (Chk post --renewal $Out --release-sha256 $DSha --out $StartOut)[-1]; Write-Host "POST EXIT: $P"
```

**Expected console:**
- `AUTO BUY <id12> q=… L=… R=… (single START)`, where **L ≈ ask × 1.0005**. For example, at RT02 quotes L would be
  43737.02 on a cent grid.
- After a fill: the hold, then `AUTO EXIT …`.
- Finally `<CLASSIFICATION>  certified=<yes|no>`, `START EXIT: 0`, and `SUCC_POST_CHECK PASS checks=30 failed=0`. The
  post check prints `INFO  START cap 15.00  BUY proposals …  BUY sent …  BUY refusals …`.
- **New outcome:** if the ask moves more than 5 bp before send, the BUY is refused with a `FD-MKT-1 … nonmarketable,
  not sent` failure and the attempt closes `NO_ENTRY`. There is no retry. A recorded cap or entry-deadline refusal also closes `NO_ENTRY`;
  in each of these cases `post` still passes, and the `INFO BUY refusal` line or the `sent False` line says why.
- `refused:` or a traceback means STOP and report.

**Reading the result** is unchanged from OFC-200:
- `ROUND_TRIP_COMPLETED_FLAT` and `EXITED_PENDING_ATTRIBUTION` are `certified=no`, because no positive fee evidence
  exists.
- `NO_ENTRY` with `certified=yes` means only that there were no fills.
- `RESIDUAL` and `UNRESOLVED` need separate founder disposition.

**Return**, redacted: the console output of each phase plus the record, renewal and closure SHA-256s. Never include
credentials, account identifiers, the root, commitments or private paths.

## 6. Limits

- The PowerShell has not been executed: there is no PowerShell here, and native Windows execution is unobserved.
- The discovery search is bounded to `ofc*` folders at depth ≤ 2 under the profile. If RT02's evidence lives
  elsewhere, set `$PredOverride` to that existing folder; it is still hash-checked.
- No fill is guaranteed. A move of more than 5 bp still ends in NO_ENTRY, with no retry.
- The quote sequence is a fixture switch at authorization.
- `ofc132` was not run (its external fixture directory is missing).
- No independent verification has been done.
