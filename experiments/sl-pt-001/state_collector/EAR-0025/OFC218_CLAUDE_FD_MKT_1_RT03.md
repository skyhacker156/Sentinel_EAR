# OFC-218 — Claude return: FD-MKT-1 successor and RT03 operational package (**preparation only**)

Activation NONE. No broker I/O, orders, credentials, releases or founder PowerShell were executed. Author tests are
not independent acceptance. **Provenance:** the founder-relayed OFC-218 instruction adopting FD-MKT-1. At the time of
work, no OFC-218 dispatch was published on `gpt/strategic-dispatches` (latest: OFC-216).

## 1. Exact pins

| Item | Value |
|---|---|
| Successor candidate | **`01c16c12fa50f3ceb1c5f291c5d4b41b41ad309c`**, tree **`cf5e2f978f9c8c0b86c28585e798ad38e8464118`** (branch `claude/ofc-218-mkt-headroom`, parent `4e8a2d6`) |
| Production delta | `harness/sl_pt_001i/p21_paper.py` only (+60/−20). No change to `lifecycle.py`, the policy, the D2R digest `700c4ad4…`, D11R `988d235f…`, binding, journal or transport. |
| Package commit | **`e30eb7c06365bc9a26d4fe061d9cb7c4274443fb`** on `claude/ofc-040-reconstitution` |
| `ofc218/rt03_check.py` | SHA-256 **`4859b9289a6717b28cdce19bde1af28bd7d4f9aba1cd4abf61dfb5518034eb80`** |
| `ofc218/FD-D13S_RT03_RELEASE_TEMPLATE.json` | SHA-256 `3a2f5d62fdd290e260226dce22ef00df004d89236703f2507de0c965cd334f18` (template only; never a release) |
| Bound predecessor (RT02) | closure `2f973d44fe1e4176be3f3fcafe5bea3b60e3c1e8eb08acc2630a8e60f9862141`, FD-D13S release `920ed3c7b034346d908ec2ec52ea07e0ad722387f59f300b596608699c19c082`, scope `D13S_SINGLE_START_ROUND_TRIP` |

## 2. What changed (FD-MKT-1, minimal delta)

1. **Release.** FD-D13S `start` records require the exact key `entry_limit_headroom_bps` with the value exactly `"5"`.
   - Any other value, a missing key or a non-string is refused.
   - The value is journaled in the experiment marker and in `P21_START_AUTHORITY`.
2. **Headroom at proposal** (START only, BUY only).
   - L = ceil(ask × 1.0005) on the adopted price grid, computed from the **same** proposal quote.
   - q is re-derived by the existing first-contact sizing; it never rises with L.
   - R is re-derived by the existing reservation rule, then R7/R8 are re-checked.
   - The unchanged **$15 START cap** is checked **after** widening.
   - All of this happens before the proposal is recorded.
3. **Fail-closed marketability.**
   - At the send-time rule check, a BUY is refused if the fresh ask is above L.
   - The refusal happens before SEND_INTENT, so nothing is reserved or sent.
   - There is no repricing and no further entry (`max_entry_attempts=1` is unchanged). The result is NO_ENTRY.
4. **Predecessor binding (supersedes OFC-203).**
   - The constants now name the exact RT02 closure, release and START scope.
   - No chaining: the only START attempt allowed anywhere in the journal is the predecessor itself.
   - So RT03 can never become a predecessor, RT02 cannot be reused, and the RT03 experiment ID must be new.

**Unchanged:**
- EXIT pricing (floor(bid)) and the bounded exit loop (10 attempts within the exit deadline);
- the manual D13 path (no headroom);
- FD-C-4 deadlines, the FD-C-5 300 s handoff with PRE_START and X2;
- FD-C-6 and full certification (still `certified=no` after a fill, because no fee evidence writer exists);
- single START with zero human order prompts;
- the StubBroker guard;
- PRE_START feasibility, which stays unwidened so the X2 reproduction is untouched.

## 3. Evidence (author-run, Linux, offline; FakeAlpaca fills a marketable IOC at its limit, i.e. the worst-case price)

| Suite | Result |
|---|---|
| `ofc218/test_mkt_headroom.py` (new; actual RT02 quotes) | **14/14** |
| `ofc199/test_single_start.py` (adapted only for the new required field and scope constant) | 11/11 |
| `ofc164/test_p21_paper.py` | 31/31 |
| `tests_i/test_i4_execution.py` (structural / allowlist) | 30/30 |
| `ofc132/test_a_integration.py` | **not run**: needs the external `ofc110_f3` reference directory, which is absent here |

**Key RT02-fixture results.** Proposal quote 43706.48 / 43715.16; fresh send quote 43706.70 / 43717.82.

| Test | Result |
|---|---|
| G1 | One BUY at L = ceil(43715.16 × 1.0005), sent and filled. Exit at 43706.7. `ROUND_TRIP_COMPLETED_FLAT`, `certified=no`. R = **10.21**. RT02 history still verifies. |
| G3 (RT02 counterfactual, h = 0) | L = 43715.16 against ask 43717.82 is **refused, not sent**. |
| G2 | Send ask 43740.00 is above L: refused, no SEND_INTENT, one proposal only. |
| G4 | The cap binds after widening. |
| G6, G6b, G9 | No chaining after RT03; no RT02 reuse; an extra START is refused in isolation. |
| G10 | The predecessor scope must be START. |
| G11 | At ask 43716.58, R is re-derived as 10.22 and the order is sent. |
| G8 | The manual path is unchanged. |

**Mutation controls.** All **8/8** were killed:
- backstop removed;
- headroom not applied;
- chaining rule opened;
- release field unchecked;
- cap disabled;
- scope unchecked;
- old OFC-197 constant;
- R not re-derived.

**The adopted grid is private.** RT02's L equalled its ask (43715.16), which shows the adopted price increment divides
0.01. The RT03 L at RT02 quotes is therefore **43737.02** on a cent grid, or **43737.01758** on the fixture's 1e-9
grid. Both are marketable against 43717.82, and both give R = 10.21 (G1b). The worst extra cost versus the RT02 limit
is about $0.005.

**Package rehearsal** (offline, clean worktree at `01c16c1`, `-B -E -s`, the exact checker bytes). The history ran
D15R → RT01 manual NO_ENTRY → RT02 START NO_ENTRY (IOC canceled ZERO) → RT03.

| Mode | Result |
|---|---|
| `pre` | PASS 21/21 |
| `stepf-post` | PASS 24/24 (298 s remaining) |
| `admit` | PASS 24/24 |
| `post` | PASS **29/29**. FD-MKT-1 audit line: proposal ask 43715.16, L 43737.01758, send ask 43717.82, sent. |

The negative controls all fail closed: wrong Step F release, unknown START release, admit after START, and a tampered
predecessor folder.

## 4. Founder decisions required before any operation

1. Independent acceptance of candidate `01c16c1` (tree `cf5e2f97`) and of package `e30eb7c` (checker `4859b928…`).
2. **FD-STEP-F RT03**: exact digest, GET-only.
3. **FD-D13S RT03**: exact digest, naming:
   - predecessor `2f973d44…`;
   - `entry_limit_headroom_bps` `"5"`;
   - `max_buy_reservation_usd` `"15.00"`;
   - experiment `SLPT001-P21-RT03`.

## 5. Sequencing

Steps 2–6 run consecutively. Nothing is extended. Any failure or timeout means STOP and a separate disposition.

1. Stage, then run `pre`. Return the output, then stop until the acceptances.
2. Create the RT03 Step F record. Wait for the founder's FD-STEP-F naming its digest. Run Step F, then `stepf-post`.
3. Run `admit`. If fewer than 120 s remain, STOP.
4. Create the FD-D13S record (entry +300 s, exit +1500 s). Wait for the founder's FD-D13S naming its digest.
5. Run `admit` again, then START. There is one credential prompt and no order prompts.
6. Run `post` immediately.

## 6. PowerShell 5.1 (fresh window)

**Phase 1 — stage, then pre-check.** No credentials.

```powershell
$ErrorActionPreference = 'Stop'
Remove-Item Env:PYTHONPATH, Env:PYTHONHOME, Env:PYTHONSTARTUP -ErrorAction SilentlyContinue
function G { $o = & git @args; if ($LASTEXITCODE -ne 0) { throw "git failed ($LASTEXITCODE)" }; $o }
$Root = Join-Path $env:USERPROFILE ('ofc218-rt03-' + (Get-Date -Format 'yyyyMMddHHmmss'))
$Repo = Join-Path $Root 'repo'; $Pkg = Join-Path $Root 'package'; $Out = Join-Path $Root 'stepf-rt03'; $StartOut = Join-Path $Root 'start-rt03'
$Candidate = '01c16c12fa50f3ceb1c5f291c5d4b41b41ad309c'; $Tree = 'cf5e2f978f9c8c0b86c28585e798ad38e8464118'
$PkgCommit = 'e30eb7c06365bc9a26d4fe061d9cb7c4274443fb'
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
G -C $Repo archive --format=zip -o $Zip $PkgCommit experiments/sl-pt-001/state_collector/EAR-0025/ofc218
Expand-Archive -LiteralPath $Zip -DestinationPath $Pkg
$Check = Join-Path $Pkg 'experiments\sl-pt-001\state_collector\EAR-0025\ofc218\rt03_check.py'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Check).Hash.ToLower() -ne '4859b9289a6717b28cdce19bde1af28bd7d4f9aba1cd4abf61dfb5518034eb80') { throw 'CHECKER MISMATCH - STOP' }
$Ofc153 = Join-Path $env:TEMP 'ofc153-8344e97c76654965ab899edae0f2fa8f\evidence\check_2026-12-05T194744Z_e8d998'
$Report = Get-ChildItem -LiteralPath $Ofc153 -Recurse -File -Filter 'preflight_report.json' -ErrorAction SilentlyContinue |
          Where-Object { (Get-FileHash -Algorithm SHA256 -LiteralPath $_.FullName).Hash.ToLower() -eq $D11R } | Select-Object -First 1 -ExpandProperty FullName
if (-not $Report) { throw 'ACCEPTED D11R REPORT NOT FOUND - STOP' }
# predecessor: the RT02 START evidence folder (OFC-200 layout), located by its closure hash only (bounded search)
$Pred = Get-ChildItem -LiteralPath $env:USERPROFILE -Directory -Filter 'ofc200-succ-*' | ForEach-Object { Join-Path $_.FullName 'start-rt02' } |
        Where-Object { (Test-Path -LiteralPath (Join-Path $_ 'P21_OPERATIONAL_CLOSURE.json')) -and
                       (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $_ 'P21_OPERATIONAL_CLOSURE.json')).Hash.ToLower() -eq $PredSha } |
        Select-Object -First 1
if (-not $Pred) { throw 'RT02 CLOSURE (2f973d44...) NOT FOUND - STOP (never recreate it)' }
$StateRoot = (Get-Content -Raw -LiteralPath (Join-Path $env:LOCALAPPDATA 'SentinelEAR\registry\registry.json') | ConvertFrom-Json).paper.root
if (-not $StateRoot) { throw 'NO REGISTERED PAPER ROOT - STOP' }
function Chk { Push-Location (Join-Path $Repo 'harness'); try { py -3.12 -B -E -s -u $Check @args --d11r-report $Report --predecessor $Pred | Out-Host; $LASTEXITCODE } finally { Pop-Location } }
if ((Chk pre --out $Out)[-1] -ne 0) { throw 'PRE FAILED - STOP; return redacted output' }
```

**Expected:** `SUCC_PRE_CHECK PASS checks=21 failed=0`. Return the redacted output, then stop until the acceptances.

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
- Finally `<CLASSIFICATION>  certified=<yes|no>`, `START EXIT: 0`, and `SUCC_POST_CHECK PASS checks=29 failed=0`. The
  post check includes an `INFO  BUY proposal ask … L … sent …` line.
- **New outcome:** if the ask moves more than 5 bp before send, the BUY is refused with a `FD-MKT-1 … nonmarketable,
  not sent` failure and the attempt closes `NO_ENTRY`. There is no retry.
- `refused:` or a traceback means STOP and report.

**Reading the result** is unchanged from OFC-200:
- `ROUND_TRIP_COMPLETED_FLAT` and `EXITED_PENDING_ATTRIBUTION` are `certified=no`, because no positive fee evidence
  exists.
- `NO_ENTRY` with `certified=yes` means only that there were no fills.
- `RESIDUAL` and `UNRESOLVED` need separate founder disposition.

**Return**, redacted: the console output of each phase plus the record, renewal and closure SHA-256s. Never include
credentials, account identifiers, the root, commitments or private paths.

## 7. Limits

- **No fill is guaranteed.** A move of more than 5 bp before send still produces NO_ENTRY, by design. Paper-venue
  price improvement is unverified; the limit is a ceiling on the price paid.
- **Fixture quotes.** The quote sequence is synthetic: the switch at authorization reuses the actual RT02 quotes. The
  RT02 analog in the rehearsal was canceled by a venue ask above its limit, not by replaying the real venue state.
- **Unobserved environment.** Native Windows execution is unobserved. The predecessor search assumes the OFC-200
  `ofc200-succ-*\start-rt02` layout; if the folder is not found, STOP and never recreate it.
- **Not run here.** `ofc132` was not run (its external fixture directory is missing). No independent verification has
  been done; Codex is in reserve.
