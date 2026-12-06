# OFC-237 — Claude return: FD-SESSION-1 RT04 successor and re-pinned package (**preparation only**)

Activation NONE. No session was opened, no journal was changed, and there were no credentials, usable releases, broker
I/O or orders. Author tests are not independent verification.

**Basis.** The OFC-237 dispatch (GPT `3975549`): FD-SESSION-1 was adopted, bound to RT03 closure `82c23a83…` and
release `3e583c71…`. Earlier tool fetches used a single-branch refspec; this cycle read the published OFC-217 to OFC-237
dispatches directly.

## 1. Exact pins

| Item | Value |
|---|---|
| Candidate | **`2e4bfd1a41127ac01036950f62f0df0e8ad00d67`**, tree **`d84bee967a7f45fcd3dcedddffbb538b34e7f507`** (branch `claude/ofc-237-session`, parent `b9b9a0e`) |
| Production delta | `harness/sl_pt_001i/p21_paper.py` only (+78/−13). `lifecycle.py`, the policy/D2R `700c4ad4…`, D11R `988d235f…`, X2, binding, transport, exits and certification are unchanged. |
| Package commit | **`866c26efd72501b78048c6a45acf119d67c9a282`** (`ofc237/`) |
| `ofc237/rt04_check.py` | SHA-256 **`353943f7301724706b15e9e3d38e909f15147758b332bce73369c5eca201575c`** |
| `ofc237/FD-D13S_RT04_RELEASE_TEMPLATE.json` | SHA-256 `5d5e578967dfed67eb5b9f8f7c0258f60b6db826487e691b1859428e694b75dc` (template only) |

## 2. Session boundary and R17 timing — **founder confirmation requested**

- **Boundary.** The new session opens **only** inside the released RT04 START. It ends at `session_end = entry_deadline
  + 1800 s`, where 1800 s is the adopted D2R `entry_cutoff_s`. That is issued + 2100 s.
- **R17 is unchanged.** Entries are refused from `session_end − 1800 s`, which is exactly the FD-C-4 entry deadline.
  The session is bounded, not indefinite.
- **Why this boundary.** It is derived from two adopted values; no new parameter is introduced:
  - a shorter end would close entries before the entry deadline (R17 tighter than needed);
  - a longer end, or no end, would be the indefinite-session workaround OFC-237 forbids.

  Because session length had no prior definition, please **confirm this derivation as part of acceptance**. The
  release must state `session_end_utc` exactly. Admission and the engine both refuse any other value.
- **Exits.** The E1 session-flatten rule is not used on the P2.1 path. Exits stay under FD-C-4 and the existing
  machine-managed exit loop.

## 3. What changed

1. **Admission** (`check_release start`). It requires:
   - exactly `SLPT001-P21-RT04`;
   - predecessor `82c23a83…`;
   - `session_transition: "FD-SESSION-1"`;
   - `session_end_utc` = entry deadline + 1800 s;
   - cap ≤ 15.00 and headroom `"5"`.

   Exact keys apply.
2. **Prospective entry-capacity readiness.** This runs in `execute(start)`, after predecessor and renewal verification
   and before any session transition, START marker or START authority. It applies the send-time rules to the one entry:
   - R19 session count after the transition, if one is released (otherwise the current session);
   - R19 rolling 24 h count, counting canceled ZERO IOCs as the engine does;
   - the R20 loss stop;
   - R17 against the session end the entry would run under;
   - exact session-end equality and one-use.

   It fails closed with `P21_START_READINESS_REFUSED`; nothing is started or sent. The release marker file is still
   consumed in `main` before credentials, as it is for any refusal. To stop *before* a release is spent, the checker's
   `pre`, `stepf-post` and `admit` evaluate the same capacity from the local journal.
3. **One-use transition.** A single `SESSION_OPEN` is written immediately before the START marker. It carries:
   - the bounded end;
   - `transition: FD-SESSION-1`;
   - the release, experiment and predecessor.

   The transition is refused if any FD-SESSION-1 transition already exists. It is never triggered by exhaustion and
   there is no reset path. Runtime R17/R19/R20 enforcement at send is unchanged and now runs under the bounded session.
4. **Binding and no chaining.** The journal must hold exactly the two authorized prior STARTs (RT02, RT03), with RT03
   last.
5. **Unchanged:** FD-MKT-1 5 bp with fail-closed marketability, single START with zero prompts, the $15 cap, X2, the
   H300 handoff and full certification.

## 4. Evidence (author-run, offline, Linux)

| Suite | Result |
|---|---|
| `ofc237/test_session_rt04.py` (new) | **11/11** |
| `ofc218` | 16/16 (binding and identity assertions moved to RT03/RT04; execute-level tests use pre-FD-SESSION-1 records) |
| `ofc199` | 11/11 |
| `ofc164` | 31/31 |
| `tests_i/test_i4_execution.py` | 30/30 |

**Real-shape history.** The fixture reproduces the actual shape:
- `SESSION_OPEN` with no end;
- a 3-day-old legacy BUY that was sent and canceled ZERO, present in the venue history;
- RT01 manual, sent and canceled;
- RT02 START, sent and canceled;
- RT03 START under the accepted RT03 behaviour: AUTHORIZATION_KILLED `session entry cap (R19)`, nothing sent,
  NO_ENTRY.

**Controls:**

| Test | Result |
|---|---|
| S1 | RT04 makes one transition right before the marker, sends one BUY at ceil(43715.16 × 1.0005), exits, flat, `certified=no` |
| S2 | Runtime R17 fires at send under the transitioned session |
| N1 | No transition → refused at readiness (`R19 3/3`) before any START record |
| N2 | Repeated transition → refused |
| N3 | Rolling 24 h cap exhausted → refused |
| N4 | R20 loss stop → refused |
| N5 | R17 past the cutoff → refused; a longer session end → refused |
| N6 | Altered history → journal integrity failure at seq 1 |
| N7 | Admission refuses wrong identity, cap > 15.00, wrong or missing transition fields, and the RT02 predecessor |
| N8 | No RT05 after RT04 |

**Mutation controls: 13/13 killed.** The mutants were:
- readiness removed;
- transition removed;
- one-use off;
- daily check off;
- R20 off;
- R17 off;
- end equality off;
- admission fields off;
- session not reset;
- prior-START count 3;
- cutoff 2400;
- engine session end not applied;
- old RT02 binding.

**Package rehearsal.** This used the exact checker bytes, a clean worktree at `2e4bfd1` and `-B -E -s`, on the same
real-shape history.

| Scenario | Result |
|---|---|
| Fill | `pre` PASS 24, `stepf-post` PASS 27, `admit` PASS 27. Each prints the old session exhausted at 3/3 and rolling 24 h at 2/6. RT04 transitions, BUY L 43737.01758 against send ask 43717.82, exit 43706.7, `ROUND_TRIP_COMPLETED_FLAT`. `post` PASS **32/32**. |
| Fill negatives | Unknown release, admit after START and a tampered predecessor all FAIL closed. |
| Daily cap exhausted | `pre`, `stepf-post` and `admit` all **FAIL** before any START release; the engine also refuses. |

## 5. Founder decisions

1. Confirm the §2 session boundary (`session_end = entry deadline + 1800 s`).
2. Independent verification and acceptance of `2e4bfd1` and package `866c26e`.
3. P-A renewal for RT04.
4. FD-STEP-F RT04 by exact digest.
5. FD-D13S RT04 by exact digest. It must name:
   - RT03 closure `82c23a83…`;
   - `"FD-SESSION-1"`;
   - `session_end_utc` = issued + 2100 s;
   - cap `"15.00"`;
   - headroom `"5"`.

The OFC-218 sequencing is unchanged. The RT03 evidence folder is located by hash only.

## 6. PowerShell 5.1 (fresh window)

**Phase 1 — stage, then pre-check.** No credentials.

```powershell
$ErrorActionPreference = 'Stop'
Remove-Item Env:PYTHONPATH, Env:PYTHONHOME, Env:PYTHONSTARTUP -ErrorAction SilentlyContinue
function G { $o = & git @args; if ($LASTEXITCODE -ne 0) { throw "git failed ($LASTEXITCODE)" }; $o }
$Root = Join-Path $env:USERPROFILE ('ofc237-rt04-' + (Get-Date -Format 'yyyyMMddHHmmss'))
$Repo = Join-Path $Root 'repo'; $Pkg = Join-Path $Root 'package'; $Out = Join-Path $Root 'stepf-rt04'; $StartOut = Join-Path $Root 'start-rt04'
$Candidate = '2e4bfd1a41127ac01036950f62f0df0e8ad00d67'; $Tree = 'd84bee967a7f45fcd3dcedddffbb538b34e7f507'
$PkgCommit = '866c26efd72501b78048c6a45acf119d67c9a282'
$Policy = '700c4ad4db0e7186805a67bd6e09278bfdb7ea86596585439a94eca249445352'
$D11R = '988d235f493d714cb9ac3b29f39bdce1cf2c5b14bd43f155c902d77cdf0a2997'
$PredSha = '82c23a83c7da76e25e65f10da839c6c802de063991ae7e645199c48a97d53ce1'
New-Item -ItemType Directory -Path $Root | Out-Null
G -c core.autocrlf=false clone --no-checkout https://github.com/skyhacker156/Sentinel_EAR.git $Repo | Out-Null
G -C $Repo config core.autocrlf false
G -C $Repo fetch --no-tags origin $Candidate $PkgCommit | Out-Null
G -C $Repo checkout --detach $Candidate 2>$null | Out-Null
if ((G -C $Repo rev-parse 'HEAD^{tree}') -ne $Tree) { throw 'TREE MISMATCH - STOP' }
if (G -C $Repo status --porcelain --untracked-files=all --ignored) { throw 'CHECKOUT NOT CLEAN - STOP' }
$Zip = Join-Path $Root 'pkg.zip'
G -C $Repo archive --format=zip -o $Zip $PkgCommit experiments/sl-pt-001/state_collector/EAR-0025/ofc237
Expand-Archive -LiteralPath $Zip -DestinationPath $Pkg
$Check = Join-Path $Pkg 'experiments\sl-pt-001\state_collector\EAR-0025\ofc237\rt04_check.py'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Check).Hash.ToLower() -ne '353943f7301724706b15e9e3d38e909f15147758b332bce73369c5eca201575c') { throw 'CHECKER MISMATCH - STOP' }
$Ofc153 = Join-Path $env:TEMP 'ofc153-8344e97c76654965ab899edae0f2fa8f\evidence\check_2026-12-05T194744Z_e8d998'
$Report = Get-ChildItem -LiteralPath $Ofc153 -Recurse -File -Filter 'preflight_report.json' -ErrorAction SilentlyContinue |
          Where-Object { (Get-FileHash -Algorithm SHA256 -LiteralPath $_.FullName).Hash.ToLower() -eq $D11R } | Select-Object -First 1 -ExpandProperty FullName
if (-not $Report) { throw 'ACCEPTED D11R REPORT NOT FOUND - STOP' }
# predecessor: the actual RT03 START evidence folder, DISCOVERED BY CLOSURE HASH ONLY (read-only, bounded to ofc*
# folders directly under the profile and their immediate subfolders; any folder name is accepted if the hash matches)
$PredOverride = ''   # optional: paste the RT03 START evidence folder path if known; it is hash-checked like any other
$Cands = foreach ($d in @(Get-ChildItem -LiteralPath $env:USERPROFILE -Directory -Filter 'ofc*' -ErrorAction SilentlyContinue)) {
  foreach ($x in @($d) + @(Get-ChildItem -LiteralPath $d.FullName -Directory -ErrorAction SilentlyContinue)) { $x.FullName }
}
if ($PredOverride) { $Cands = @($PredOverride) }
$Found = @($Cands | Where-Object { $f = Join-Path $_ 'P21_OPERATIONAL_CLOSURE.json'
                                    (Test-Path -LiteralPath $f -PathType Leaf) -and
                                    (Get-FileHash -Algorithm SHA256 -LiteralPath $f).Hash.ToLower() -eq $PredSha } | Sort-Object -Unique)
Write-Host "RT03 CLOSURE FOLDERS MATCHING 82c23a83...: $($Found.Count)"
if ($Found.Count -lt 1) { throw 'RT03 CLOSURE (82c23a83...) NOT FOUND - STOP (never recreate it; set $PredOverride only to an existing folder)' }
$Pred = $Found[0]
$StateRoot = (Get-Content -Raw -LiteralPath (Join-Path $env:LOCALAPPDATA 'SentinelEAR\registry\registry.json') | ConvertFrom-Json).paper.root
if (-not $StateRoot) { throw 'NO REGISTERED PAPER ROOT - STOP' }
function Chk { Push-Location (Join-Path $Repo 'harness'); try { py -3.12 -B -E -s -u $Check @args --d11r-report $Report --predecessor $Pred | Out-Host; $LASTEXITCODE } finally { Pop-Location } }
if ((Chk pre --out $Out)[-1] -ne 0) { throw 'PRE FAILED - STOP; return redacted output' }
```

**Expected:** `RT03 CLOSURE FOLDERS MATCHING 82c23a83...: 1` (2 or more is acceptable only for byte-identical copies; the checker re-verifies the chosen folder) and `SUCC_PRE_CHECK PASS checks=24 failed=0`. Return the redacted output, then stop until the acceptances. The output also prints two capacity lines:
  - `INFO  current session SESSION_OPEN seq … end none: 3/3 counted entries (exhausted: RT04 requires the FD-SESSION-1 transition)`;
  - `INFO  rolling 24 h entries N/6 …`.

  Any FAIL on the transition, 24 h capacity or R20 check means STOP.

**Phase 2 — RT04 Step F record**, then FD-STEP-F.

```powershell
$Inv = [Globalization.CultureInfo]::InvariantCulture; $F = "yyyy-MM-dd'T'HH:mm:ss'Z'"
function NowUtc { $n = (Get-Date).ToUniversalTime(); $n.AddTicks(-($n.Ticks % [TimeSpan]::TicksPerSecond)) }
$N = NowUtc
$SJson = '{"gate":"FD-STEP-F","scope":"STEP_F_RENEWAL_GET_ONLY","candidate_commit":"' + $Candidate + '","policy_digest":"' + $Policy +
         '","d11r_report_sha256":"' + $D11R + '","experiment_id":"SLPT001-P21-RT04","issued_utc":"' + $N.ToString($F, $Inv) +
         '","expires_utc":"' + $N.AddMinutes(30).ToString($F, $Inv) + '"}'
$SRel = Join-Path $Root 'FD-STEP-F_rt04.json'; [IO.File]::WriteAllText($SRel, $SJson, (New-Object Text.UTF8Encoding $false))
$SSha = (Get-FileHash -Algorithm SHA256 -LiteralPath $SRel).Hash.ToLower(); Write-Host $SJson; Write-Host "FD-STEP-F RT04 SHA-256: $SSha  -- STOP until FD-STEP-F names it"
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
- `SUCC_STEPF_POST_CHECK PASS checks=27`;
- `SUCC_ADMIT_CHECK PASS checks=27`, with the R value and the seconds remaining. If fewer than 120 s remain, STOP.

**Phase 4 — FD-D13S RT04 record**, then FD-D13S. The cap is fixed at `15.00`; the headroom at `"5"`.

```powershell
$N = NowUtc
$DJson = '{"gate":"FD-D13S","scope":"D13S_SINGLE_START_ROUND_TRIP","candidate_commit":"' + $Candidate + '","policy_digest":"' + $Policy +
         '","d11r_report_sha256":"' + $D11R + '","experiment_id":"SLPT001-P21-RT04","issued_utc":"' + $N.ToString($F, $Inv) +
         '","entry_deadline_utc":"' + $N.AddSeconds(300).ToString($F, $Inv) + '","exit_deadline_utc":"' + $N.AddSeconds(1500).ToString($F, $Inv) +
         '","expires_utc":"' + $N.AddSeconds(1500).ToString($F, $Inv) + '","predecessor_closure_sha256":"' + $PredSha +
         '","max_buy_reservation_usd":"15.00","entry_limit_headroom_bps":"5","session_transition":"FD-SESSION-1","session_end_utc":"' +
         $N.AddSeconds(2100).ToString($F, $Inv) + '"}'
$DRel = Join-Path $Root 'FD-D13S_rt04.json'; [IO.File]::WriteAllText($DRel, $DJson, (New-Object Text.UTF8Encoding $false))
$DSha = (Get-FileHash -Algorithm SHA256 -LiteralPath $DRel).Hash.ToLower(); Write-Host $DJson; Write-Host "FD-D13S RT04 SHA-256: $DSha  -- START only after FD-D13S names it"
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
- `AUTO BUY <id12> q=… L=… R=… (single START)`, where **L ≈ ask × 1.0005**. For example, at RT03 quotes L would be
  43737.02 on a cent grid.
- After a fill: the hold, then `AUTO EXIT …`.
- Finally `<CLASSIFICATION>  certified=<yes|no>`, `START EXIT: 0`, and `SUCC_POST_CHECK PASS checks=32 failed=0`. The
  post check prints `INFO  START cap 15.00  BUY proposals …  BUY sent …  BUY refusals …`.
- **FD-SESSION-1:** `post` prints `INFO  FD-SESSION-1 SESSION_OPEN seq …  end <issued+2100 s>  session entries 0|1`. If START refuses
  with `prospective … capacity exhausted`, `daily loss stop (R20)` or `entry cutoff … (R17)`, nothing was started or sent.
  That is the readiness gate working; STOP and report.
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

## 7. Limits

- The real journal's legacy records are reproduced by shape, not bytes. I have not read the private journal; seq
  numbers are as reported.
- PowerShell has not been executed here.
- No fill is guaranteed. A move of more than 5 bp still ends NO_ENTRY, with no retry.
- `ofc132` was not run.
- These are author tests only; Codex independent verification is pending.
