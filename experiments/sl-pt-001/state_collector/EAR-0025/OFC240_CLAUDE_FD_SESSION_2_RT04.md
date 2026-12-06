# OFC-240 — Claude return: FD-SESSION-2 pre-consumption readiness, RT04 successor and re-pinned package (**preparation only**)

Activation NONE. No session opening, journal edit, credentials, usable release, broker I/O or orders. This is
**author evidence, not independent acceptance**; Codex is to make one consolidated targeted verification of OFC-238 + C1.

**Basis.** OFC-240 (GPT `88e821a`). The founder adopted FD-SESSION-2:
- C1 pre-consumption readiness, with runtime revalidation;
- a refusal leaves the release unused until its original expiry;
- any further invocation or reissue requires a separate founder disposition;
- the session end is **confirmed** as entry deadline + 1800 s (issued + 2100 s);
- P-A is renewed for RT04 only.

## 1. Exact pins

| Item | Value |
|---|---|
| Candidate | **`5105fb0756a3f810cb1fed8a76bce9ae6f6c4b75`**, tree **`768296f2c9f635cc90d3c1edd450fc7e78367c96`** (branch `claude/ofc-240-preconsumption`, parent `2e4bfd1`) |
| Production delta | `harness/sl_pt_001i/p21_paper.py` only (+85/−13). Policy/D2R `700c4ad4…`, D11R `988d235f…`, `lifecycle.py`, binding, transport, exits and certification are unchanged. |
| Package commit | **`82b4679518439b4024f427b42d02a905a0e000c3`** (`ofc240/`). Its checker is the OFC-237 checker with only the candidate and tree pins changed. |
| `ofc240/rt04_check.py` | SHA-256 **`3b0f18bf2a4796febe48a368eb9955d968b18a11e841c3175ca305d1142e611d`** |
| `ofc240/FD-D13S_RT04_RELEASE_TEMPLATE.json` | SHA-256 `13c8ca9c67c02e8d6f08d599a471bf23204d86da34c3bfd08a99b242633ca859` (template only) |

## 2. The correction

**Position.** In `main(start)`, after admission (`check_release`) and `adopted_policy`, and **before `consume_release`**.

**What `preconsumption_readiness()` checks.** It reads only; it needs no credentials and no broker:
- **Identity:**
  - the registry loads (otherwise BindingRefused);
  - the paper root is registered and equals `--journal-dir`;
  - the root is not retired;
  - the renewal has a registered binding receipt;
  - `authority.lock` and `state.lock` are absent.
- **Integrity:** the registered journal exists and `Journal()` verifies the full hash chain.
- **Continuity:** `verify_predecessor`, covering:
  - the exact RT03 closure, release and scope;
  - the two authorized prior STARTs;
  - no later trading record;
  - an unused RT04 identity.
- **Capacity:** `readiness_failures(journal_capacity(records), …)`:
  - the R19 session count after the FD-SESSION-1 transition, and the rolling 24 h count;
  - R20;
  - R17 against the released session end;
  - one-use transition and exact session-end equality.

`journal_capacity()` mirrors `Engine._restore` line for line: canceled ZERO IOCs count, `NOT_SENT` is excluded, the
session count is taken by position after the latest SESSION_OPEN, and realized P&L comes from `ROUND_CLOSED`.

**On refusal.** The run stops with `pre-consumption readiness: … -- release NOT consumed and journal unchanged; any
further invocation or reissue requires separate founder disposition`. No marker is created, and no file is written or
created: the folder path is computed without `state_dir_for`, which would create it.

**Runtime revalidation is retained** at its original position. It runs under the authority and state locks, after
resume and before the transition and the START marker. It now calls the same `readiness_failures()` on the engine's
restored state.

**What the pre-check cannot do.** The account commitment check needs the live account, so it remains with the runtime
binding, after consumption.

**Race limit (no atomicity claimed).** The pre-check is not atomic with `consume_release` or with the lock acquisition.
- If another writer changes the journal in that interval, the runtime revalidation still refuses before any session,
  START, intent or POST (test R1). The release would then already be consumed.
- Governance permits no concurrent invocation, and the pre-check fails closed if either lock is held at check time.
- Between the checks, time only shrinks the 24 h windows. The 300 s Step F handoff and FD-C-4 bound everything else.

**No automatic retry or reissue exists.** An unused release can be presented again only by a new founder act, until
its original `expires_utc`, and every check re-runs (test C9). The admission deadlines still apply.

## 3. Evidence (author-run, offline)

**`ofc240/test_preconsumption.py`: 12/12**, through the **real `p21_paper.main(argv)`**. Only the private home, the
code identity and the clock are fixture-substituted. The test spies on:
- `consume_release`;
- credential reads (an `os.environ` stand-in);
- `paper_broker` and `LiveMarket`;
- `execute`.

| Test | Result |
|---|---|
| C1 rolling 24 h 6/6 | refused before consumption |
| C2 R20 loss stop | refused before consumption |
| C3 transition already used | refused before consumption |
| C4 `state.lock` held | refused before consumption |
| C5 unregistered root | refused before consumption |
| C6 journal integrity | refused before consumption |
| C7 tampered predecessor | refused before consumption |
| C8 R17 cutoff | refused before consumption |
| C9 the same unused release presented twice | refused twice, still unused |
| P1 positive | the pre-check passes and writes nothing; then the release is consumed once; credentials are read only after that; then one broker construction and `execute` |
| E1 counter equivalence | `journal_capacity()` equals `Engine._restore` on three real-shape journals (pre-RT04 exhausted 3/3, with realized P&L, after an RT04 transition and fill) |
| R1 runtime revalidation | after an inter-check journal change, the runtime still refuses with no START authority, intent or POST |

**Every early refusal (C1–C9) asserts all of the following:**
- the release marker is absent;
- no consume, execute, broker or market call was made;
- no credential was read;
- the journal is byte-identical;
- the complete private home and state folder snapshots are byte-identical.

**Mutation controls: 10/10 killed.** The mutants were:
- pre-check removed;
- consume moved before the check;
- canceled ZERO not counted;
- the `state.lock` check off;
- the root identity check off;
- the predecessor check off;
- the integrity check bypassed;
- runtime revalidation removed;
- the pre-check clock set to 0;
- transitions ignored.

**Unchanged suites pass:** ofc237 11/11 (real-shape history, transition, R17/R19/R20, synthetic BUY/EXIT), ofc218
16/16, ofc199 11/11, ofc164 31/31, i4 30/30.

**Package rehearsal.** This used a clean worktree at `5105fb0`, the exact checker bytes, `-B -E -s`, and the real-shape
history (RT03 killed by `session entry cap (R19)`, nothing sent).

| Scenario | Result |
|---|---|
| Fill | `pre` 24, `stepf-post` 27, `admit` 27, `post` **32/32**. BUY at 43737.01758 against send ask 43717.82, EXIT at 43706.7, flat. |
| Fill negatives | Unknown release, admit after START and a tampered predecessor all FAIL closed. |
| Daily cap exhausted | `pre`, `stepf-post` and `admit` all FAIL, and START refuses. |

**Runbook errata corrected.** The example now reads: the actual RT03 widened limit was 44314.794324, on a grid of 1e-6
or finer.

## 4. Founder decisions outstanding

1. Codex consolidated targeted independent verification of OFC-238 + C1 at `5105fb0` / `82b4679`, then acceptance.
2. FD-STEP-F RT04 by exact digest.
3. FD-D13S RT04 by exact digest. It must name:
   - RT03 `82c23a83…`;
   - `"FD-SESSION-1"`;
   - `session_end_utc` = issued + 2100 s;
   - cap `"15.00"`;
   - headroom `"5"`.

Sequencing is unchanged. If START prints a pre-consumption refusal, STOP; the release is unused, but re-running it
needs a separate founder disposition.

## 5. PowerShell 5.1 (fresh window)

**Phase 1 — stage, then pre-check.** No credentials.

```powershell
$ErrorActionPreference = 'Stop'
Remove-Item Env:PYTHONPATH, Env:PYTHONHOME, Env:PYTHONSTARTUP -ErrorAction SilentlyContinue
function G { $o = & git @args; if ($LASTEXITCODE -ne 0) { throw "git failed ($LASTEXITCODE)" }; $o }
$Root = Join-Path $env:USERPROFILE ('ofc240-rt04-' + (Get-Date -Format 'yyyyMMddHHmmss'))
$Repo = Join-Path $Root 'repo'; $Pkg = Join-Path $Root 'package'; $Out = Join-Path $Root 'stepf-rt04'; $StartOut = Join-Path $Root 'start-rt04'
$Candidate = '5105fb0756a3f810cb1fed8a76bce9ae6f6c4b75'; $Tree = '768296f2c9f635cc90d3c1edd450fc7e78367c96'
$PkgCommit = '82b4679518439b4024f427b42d02a905a0e000c3'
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
G -C $Repo archive --format=zip -o $Zip $PkgCommit experiments/sl-pt-001/state_collector/EAR-0025/ofc240
Expand-Archive -LiteralPath $Zip -DestinationPath $Pkg
$Check = Join-Path $Pkg 'experiments\sl-pt-001\state_collector\EAR-0025\ofc240\rt04_check.py'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Check).Hash.ToLower() -ne '3b0f18bf2a4796febe48a368eb9955d968b18a11e841c3175ca305d1142e611d') { throw 'CHECKER MISMATCH - STOP' }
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
- `AUTO BUY <id12> q=… L=… R=… (single START)`, where **L ≈ ask × 1.0005**. For example, the actual RT03 widened
  limit was 44314.794324 (the adopted price grid is 1e-6 or finer, not cents).
- After a fill: the hold, then `AUTO EXIT …`.
- Finally `<CLASSIFICATION>  certified=<yes|no>`, `START EXIT: 0`, and `SUCC_POST_CHECK PASS checks=32 failed=0`. The
  post check prints `INFO  START cap 15.00  BUY proposals …  BUY sent …  BUY refusals …`.
- **FD-SESSION-2 early refusal:** `refused: pre-consumption readiness: … -- release NOT consumed and journal unchanged;
  any further invocation or reissue requires separate founder disposition`, followed by a non-zero `START EXIT`. Nothing
  was read from the venue and no credentials were used. STOP and report; do not re-run without a founder disposition.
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

## 6. Limits

- The CLI tests substitute only the private home, the code identity and the clock. Native Windows, the private journal
  and the real venue were not exercised.
- The account commitment is verified only at runtime.
- There is no atomicity between the pre-check and consumption (see §2).
- `ofc132` was not run.
- These are author tests only.
