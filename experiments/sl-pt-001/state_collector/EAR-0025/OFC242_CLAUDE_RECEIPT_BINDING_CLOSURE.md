# OFC-242 — Claude return: renewal-receipt binding closure and re-pinned RT04 package (**preparation only**)

Activation NONE. No session opening, credentials, usable release, broker I/O or orders. This is **author evidence, not
independent acceptance**; Codex is to verify only the receipt closure, the positive control and the affected pins.

**Basis.** OFC-242 (Codex independent return `9afee468` → HOLD on `5105fb0`). The single binding finding: the
CLI's `preconsumption_readiness` checked only that the renewal digest was *present* in the receipts. It did not check
that the receipt *value* equals the registered paper commitment, which the checker already did.

## 1. Exact pins

| Item | Value |
|---|---|
| Candidate | **`760790b9cba94fe1cabaadd8e2d19ef3a5975724`**, tree **`fa3a97c8caa7089c27167c769a1354a1d90ce638`** (branch `claude/ofc-242-receipt`, parent `5105fb0`) |
| Production delta | `harness/sl_pt_001i/p21_paper.py` **+5 lines** in `preconsumption_readiness` (plus `import hmac`, already present) |
| Package commit | **`8f5df4df419f5e46a305e4dfad517db7a8422b6b`** (`ofc242/`). Its checker equals the OFC-240 checker except for the candidate and tree pins. |
| `ofc242/rt04_check.py` | SHA-256 **`eadedc58b569a25205c52a2316b7b77a804d55ff5ec032536366fdc7f9395da5`** |
| `ofc242/FD-D13S_RT04_RELEASE_TEMPLATE.json` | SHA-256 `4ff1d02821c77c403b6f7d2f879fa231e4bb83789470b5027cc71ae35f065d32` (template only) |

## 2. The correction and its evidence (author-run, offline)

**The change.** When the renewal digest is registered, its receipt value must be a non-empty string equal, compared
with `hmac.compare_digest`, to `registry.paper.commitment`. This is the checker's `same()` rule.
- Otherwise the run is refused **before `consume_release`** with `renewal binding receipt does not equal the
  registered paper commitment`.
- An absent receipt keeps its own refusal: `renewal has no registered binding receipt`.
- The runtime live-account binding (`bind_execution` plus the verifier) is unchanged.

**`ofc240/test_preconsumption.py`: 15/15**, through the real `main()`. The new controls:

| Test | Result |
|---|---|
| C10 (Codex's case) | The registered renewal digest has a contradictory value (`"0"×64`): refused |
| C11 | An empty value is refused, and so is an empty value with an empty registered commitment |
| C12 | An absent receipt is still refused, with the distinct message |
| P1 (matching receipt, unchanged) | Proceeds normally: the release is consumed once, credentials are read only afterwards, then one broker construction and `execute` |

Every refusal asserts all of the following:
- the release marker is absent;
- no consume, execute, broker or market call was made;
- the CLI read no credential;
- the journal is byte-identical;
- the private home and state folder snapshots are byte-identical.

The other controls (C1–C9, E1, R1) are unchanged and pass. That covers the retired root and the remaining identity,
integrity, continuity and capacity checks.

**Mutation controls: 3/3 killed** by C10 and C11:
- value comparison removed (this equals `5105fb0`);
- empty value accepted;
- comparison always true.

**Unchanged runtime.** `ofc237` passes 11/11. Nothing else changed, so the other suites were not re-run.

**Package rehearsal** (exact checker bytes, clean worktree at `760790b`, `-B -E -s`, real-shape history):

| Scenario | Result |
|---|---|
| Fill | `pre` 24, `stepf-post` 27, `admit` 27, `post` 32. BUY 43737.01758 / EXIT 43706.7, flat. |
| Negatives | Unknown release, admit after START and a tampered predecessor all FAIL closed. |
| Daily cap exhausted | Fails in every pre-START mode; START refuses. |

These four positive checker counts remain author evidence. Codex's independent `pre` failed closed on missing private
evidence, which is expected outside the founder machine.

**Unchanged and still disclosed:**
- The inter-check race: the pre-check is not atomic with consumption; runtime revalidation under the locks remains.
  No atomicity is claimed.
- The PowerShell wrapper prompts for credentials before the CLI. "No credential reads" means the CLI read none, not
  that the operator saw no prompt.

## 3. Founder decisions outstanding

1. Codex targeted verification of the receipt closure at `760790b` / `8f5df4d`, then acceptance.
2. FD-STEP-F RT04 and FD-D13S RT04 by exact digests. They carry the same fields as in OFC-240:
   - RT03 `82c23a83…`;
   - `"FD-SESSION-1"`;
   - session end at issued + 2100 s;
   - cap `"15.00"`;
   - headroom `"5"`.

Native Windows, an actual fill and positive fee evidence are still outstanding.

## 4. PowerShell 5.1 (fresh window)

**Phase 1 — stage, then pre-check.** No credentials.

```powershell
$ErrorActionPreference = 'Stop'
Remove-Item Env:PYTHONPATH, Env:PYTHONHOME, Env:PYTHONSTARTUP -ErrorAction SilentlyContinue
function G { $o = & git @args; if ($LASTEXITCODE -ne 0) { throw "git failed ($LASTEXITCODE)" }; $o }
$Root = Join-Path $env:USERPROFILE ('ofc242-rt04-' + (Get-Date -Format 'yyyyMMddHHmmss'))
$Repo = Join-Path $Root 'repo'; $Pkg = Join-Path $Root 'package'; $Out = Join-Path $Root 'stepf-rt04'; $StartOut = Join-Path $Root 'start-rt04'
$Candidate = '760790b9cba94fe1cabaadd8e2d19ef3a5975724'; $Tree = 'fa3a97c8caa7089c27167c769a1354a1d90ce638'
$PkgCommit = '8f5df4df419f5e46a305e4dfad517db7a8422b6b'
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
G -C $Repo archive --format=zip -o $Zip $PkgCommit experiments/sl-pt-001/state_collector/EAR-0025/ofc242
Expand-Archive -LiteralPath $Zip -DestinationPath $Pkg
$Check = Join-Path $Pkg 'experiments\sl-pt-001\state_collector\EAR-0025\ofc242\rt04_check.py'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Check).Hash.ToLower() -ne 'eadedc58b569a25205c52a2316b7b77a804d55ff5ec032536366fdc7f9395da5') { throw 'CHECKER MISMATCH - STOP' }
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
  was read from the venue and the CLI read no credentials (the wrapper still prompts for them before it starts). STOP and report; do not re-run without a founder disposition.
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

## 5. Limits

These are author tests only. Native Windows, the private journal and registry, and the real venue were not exercised.
`ofc132` was not run.
