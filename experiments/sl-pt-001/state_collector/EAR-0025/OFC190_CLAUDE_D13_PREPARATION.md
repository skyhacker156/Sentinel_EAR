# OFC-190 — D13 manually governed paper round-trip runbook (Claude; **preparation only, not a release**)

Activation NONE. There were no production changes, no regression rerun, no credentials, no broker I/O, and no release was issued or consumed. This is prepared **before** the actual Step F.

- Founder PowerShell: only the OFC-189 Step F Phases 1–2, plus Phase D0 below, until GPT reviews this package.
- Step F and D13 each require their own explicit founder decision naming the exact record digest. There is no pre-authorization.

## Exact package

| Item | Value |
| --- | --- |
| Accepted production (unchanged) | `b4a9233d82a95e88a57b4c71674df6db783125f3`, tree `c2ffb0e5002c49ac2c510b3464835d470afa4754` |
| **Package commit** | **`5182af9740be0803f98bd0523fddaa96f9dce5b7`** on `claude/ofc-040-reconstitution` |
| `ofc190/d13_check.py` | SHA-256 **`4caa5ef63b3e72f33127bdd715112b049adfde1708f88a90ed14ad085b5a7a89`** |
| `ofc190/FD-D13_RELEASE_TEMPLATE.json` | SHA-256 `f8f057be4c722549bb1b6e24b9037f8024a0b2107a6997807a910231301fdd89`; refuses by construction (verified) |
| Step F package (OFC-189) | `f997a62`, `stepf_check.py` SHA-256 `0171c684…` |

**Pinned continuity:**

| Item | Value |
| --- | --- |
| D2R | `700c4ad4db0e7186805a67bd6e09278bfdb7ea86596585439a94eca249445352` |
| D11R | `988d235f493d714cb9ac3b29f39bdce1cf2c5b14bd43f155c902d77cdf0a2997` |
| Experiment | `SLPT001-P21-RT01` |
| Closed D15R release | `72647316…79c1` |

## Accepted D13 interface (inspected at `b4a9233`)

**Command** (cwd `<clone>\harness`):
`py -3.12 -B -E -s -m sl_pt_001i.p21_paper run --release-record R --release-sha256 H --adopt-policy-digest P --d11r-report F --journal-dir ROOT --out NEWDIR --renewal STEPF_FOLDER`

**Release record** (FD-C-4). Its keys are exactly the following; anything else is refused before credentials:
- `gate=FD-D13` and `scope=D13_ONE_ROUND_TRIP`;
- `candidate_commit`, `policy_digest`, `d11r_report_sha256`, `experiment_id`;
- `issued_utc`;
- `entry_deadline_utc` = issued + 300 s;
- `exit_deadline_utc` = entry deadline + 1200 s, which must also equal `expires_utc`.

A correctly built record was accepted. Entry + 301 s was refused.

**Run, in order:**
1. **Gate.** Bytes and digest, the window, the commit, the D11R report and policy, then the one-use marker. Credentials are read only after this.
2. **Order-capable paper broker.** This is the only command that constructs one.
3. **Binding.** The authority lock, then FD-2 binding to **the renewal's receipt**, the registered root and the live account.
4. **State lock and resume.**
5. **Admission** (`accept_renewal`). Each of these must hold:
   - the accepted reader passes, pinned to commit, tree, policy, D11R, experiment, stage and side;
   - the renewal is linked to the local journal and the private provenance;
   - **its age is ≤ 300 s**, measured from its older quote or metadata time;
   - no later attempt, feasibility or trading record exists;
   - ledger cash and the flat state equal the renewal's.
6. **D13 marker**, carrying the renewal SHA and the tree. The two deadlines are set.
7. **Fresh PRE_START.** Raw eligibility on the fresh account read, then `check_feasibility("PRE_START")`, which covers **X2** exact policy reproduction, the sealed metadata, a fresh quote and R7/R8/R12. Only then are sends released.

**The round trip (`run_mode_a`; one entry attempt):**
- **BUY.** The console shows `PROPOSAL BUY <id12> q=… L=… R=… -- type APPROVE <id12> to approve; anything else declines`.
  - The approval token is exactly `APPROVE <id12>`. It must be typed within **90 s** of the proposal (R13); anything else declines and ends the entry phase.
  - The entry deadline is checked at the final send boundary.
- **Hold**, about 2 minutes, aligned to the bar.
- **EXIT.** `PROPOSAL EXIT <id12> …`, sized on venue-reconciled inventory. It needs its own `APPROVE <id12>`.
  - If an EXIT is refused or unfilled after a terminal outcome, a **new** EXIT proposal (new id) may follow, each with its own approval. This is capped at 10 attempts and stops at the exit deadline.
  - Declining an exit, or passing the exit deadline, stops further submissions; the residual is reported.
- **Fixed rules.** No retry or resubmission, no top-up or second entry, no recovery.
- **Close.** The closure is computed, `P21_ATTEMPT_END` is written, and the projection is exported. The final line is `<CLASSIFICATION>  certified=<yes|no>  folder=<path>`; the path is private.

## Checker (`d13_check.py`; read-only)

**`admit` (20 checks).**
- Clean pin, environment and folders outside the clone; registry and root; locks absent; journal chain; D11R file; D15R continuity.
- **The renewal receipt equals the registered commitment.**
- Exactly one Step F marker for the *named* FD-STEP-F release, and no D13 attempt yet.
- **The renewal is admissible now** under the accepted reader, including the 300 s limit and the journal and provenance linkage. It is bound to that release and marker, and not superseded or used.
- It prints the renewal SHA-256, **the admission deadline and the seconds remaining**.

**`post` (22 checks).**
- The same base checks.
- Release marker presence; **exactly one D13 attempt** for the release; the marker binds candidate, tree, policy, D11R, experiment and the renewal.
- **The closure verifies against the local journal** with the accepted reader: terminal anchor, projection and outcome.
- At most one entry order.
- It prints the classification, certification and blockers, the quantities, the unattributed shortfall with its **conditional** bound, and the closure SHA-256.

**Targeted validation** (Linux, CPython 3.12.3, `-B -E -s`; synthetic domain at clean `b4a9233`; synthetic report and policy digests in checker memory only; fixture clock via the hidden `--at-utc-ns`):

| Control | Result |
| --- | --- |
| admit, right after Step F | PASS 20/20, 298 s remaining |
| admit, wrong Step F release | FAIL |
| admit, after 301 s | FAIL (stale) |
| admit, fresh second renewal | PASS |
| admit, first renewal after the second | FAIL |
| D13 with typed approvals | buy and sell POSTs, then `ROUND_TRIP_COMPLETED_FLAT certified=no` (fee evidence missing) |
| post, after D13 | PASS 22/22 |
| admit, after D13 | FAIL (renewal used; a D13 attempt exists) |
| post, unknown release | FAIL |
| declined entry | `NO_ENTRY`, 0 POSTs; post PASS |

The clone stayed clean.

## Sequencing (S-1, consecutive, both decisions in-session; nothing is extended)

| Time | Action | Bound |
| --- | --- | --- |
| before | OFC-189 Phases 1–2 and D0: stage, pre-check, D13 checker staged | none |
| T0 | Step F Phase 3: create the record → **founder FD-STEP-F naming its digest** → Phase 4 Step F → Phase 5 post (prints the admission deadline A) | Step F record window 30 min |
| T0 + ~1 min | **D1** `admit` (prints the seconds remaining). **If fewer than 120 s remain, or it FAILs, STOP.** A new renewal needs separate disposition; nothing is repeated automatically. | A = evidence + 300 s |
| | **D2** create the D13 record (issued = now), then **founder FD-D13 naming its digest** | entry deadline = issued + 5 min |
| before A | **D3** recheck the digest and root, `admit` PASS, run D13: approve the BUY within 90 s, the hold, approve the EXIT within 90 s | code refuses if late; exit deadline = issued + 25 min |
| end | **D4** `post` immediately | none |

If time runs out at any point, **stop**. There is no waiver, retry or automatic renewal.

## PowerShell 5.1 (the same window as OFC-189 Phases 1–2; variables `$Root $Repo $Pkg $Report $StateRoot $Out $Policy $D11R $Candidate` are already set)

**Phase D0 — stage the D13 checker.** Do this now, before Step F; it is read-only.

```powershell
$D13Commit = '5182af9740be0803f98bd0523fddaa96f9dce5b7'
G -C $Repo fetch --no-tags origin $D13Commit | Out-Null
$Zip2 = Join-Path $Root 'pkg13.zip'
G -C $Repo archive --format=zip -o $Zip2 $D13Commit experiments/sl-pt-001/state_collector/EAR-0025/ofc190
Expand-Archive -LiteralPath $Zip2 -DestinationPath $Pkg -Force
$D13Check = Join-Path $Pkg 'experiments\sl-pt-001\state_collector\EAR-0025\ofc190\d13_check.py'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $D13Check).Hash.ToLower() -ne '4caa5ef63b3e72f33127bdd715112b049adfde1708f88a90ed14ad085b5a7a89') { throw 'D13 CHECKER MISMATCH - STOP' }
if (G -C $Repo status --porcelain --untracked-files=all --ignored) { throw 'CHECKOUT NOT CLEAN - STOP' }
$D13Out = Join-Path $Root 'd13-evidence'
Write-Host 'D13 CHECKER STAGED'
```

**Then** run OFC-189 Step F Phases 3–5 exactly as written. Phase 4 needs FD-STEP-F naming `$ReleaseSha`. Keep `$StepFSha = $ReleaseSha` after Step F succeeds:

```powershell
$StepFSha = $ReleaseSha
```

**Phase D1 — admission check.** No credentials.

```powershell
Push-Location (Join-Path $Repo 'harness')
try { py -3.12 -B -E -s $D13Check admit --d11r-report $Report --stepf-release-sha256 $StepFSha --renewal $Out; $Adm = $LASTEXITCODE } finally { Pop-Location }
if ($Adm -ne 0) { throw 'ADMISSION FAILED - STOP (no automatic renewal)' }
```

**Expected:** `D13_ADMIT_CHECK PASS checks=20 failed=0`, with `seconds remaining N`. If N < 120, STOP.

**Phase D2 — create the exact D13 record, then the founder decides.**

```powershell
$Inv = [Globalization.CultureInfo]::InvariantCulture; $F = "yyyy-MM-dd'T'HH:mm:ss'Z'"
$Now = (Get-Date).ToUniversalTime(); $Now = $Now.AddTicks(-($Now.Ticks % [TimeSpan]::TicksPerSecond))
$Json = '{"gate":"FD-D13","scope":"D13_ONE_ROUND_TRIP","candidate_commit":"' + $Candidate + '","policy_digest":"' + $Policy +
        '","d11r_report_sha256":"' + $D11R + '","experiment_id":"SLPT001-P21-RT01","issued_utc":"' + $Now.ToString($F, $Inv) +
        '","entry_deadline_utc":"' + $Now.AddSeconds(300).ToString($F, $Inv) +
        '","exit_deadline_utc":"' + $Now.AddSeconds(1500).ToString($F, $Inv) +
        '","expires_utc":"' + $Now.AddSeconds(1500).ToString($F, $Inv) + '"}'
$D13Release = Join-Path $Root 'FD-D13_release.json'
[IO.File]::WriteAllText($D13Release, $Json, (New-Object Text.UTF8Encoding $false))
$D13Sha = (Get-FileHash -Algorithm SHA256 -LiteralPath $D13Release).Hash.ToLower()
Write-Host $Json; Write-Host "FD-D13 RECORD SHA-256: $D13Sha  -- run only after the founder's FD-D13 names this digest"
```

**Phase D3 — one D13 attempt.** Only after the explicit FD-D13 naming `$D13Sha`, and before the admission deadline.

```powershell
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $D13Release).Hash.ToLower() -ne $D13Sha) { throw 'RECORD CHANGED - STOP' }
if ((Get-Content -Raw -LiteralPath (Join-Path $env:LOCALAPPDATA 'SentinelEAR\registry\registry.json') | ConvertFrom-Json).paper.root -ne $StateRoot) { throw 'REGISTERED ROOT CHANGED - STOP' }
Push-Location (Join-Path $Repo 'harness')
try { py -3.12 -B -E -s $D13Check admit --d11r-report $Report --stepf-release-sha256 $StepFSha --renewal $Out; $Adm2 = $LASTEXITCODE } finally { Pop-Location }
if ($Adm2 -ne 0) { throw 'ADMISSION FAILED IMMEDIATELY BEFORE D13 - STOP' }
$D13 = $null; $k = $null; $s = $null
try {
  $k = Read-Host 'APCA_API_KEY_ID' -AsSecureString
  $s = Read-Host 'APCA_API_SECRET_KEY' -AsSecureString
  $M = [Runtime.InteropServices.Marshal]
  $b = $M::SecureStringToBSTR($k); try { $env:APCA_API_KEY_ID = $M::PtrToStringBSTR($b) } finally { $M::ZeroFreeBSTR($b) }
  $b = $M::SecureStringToBSTR($s); try { $env:APCA_API_SECRET_KEY = $M::PtrToStringBSTR($b) } finally { $M::ZeroFreeBSTR($b) }
  Push-Location (Join-Path $Repo 'harness')
  try {
    py -3.12 -B -E -s -m sl_pt_001i.p21_paper run --release-record $D13Release --release-sha256 $D13Sha `
       --adopt-policy-digest $Policy --d11r-report $Report --journal-dir $StateRoot --out $D13Out --renewal $Out
    $D13 = $LASTEXITCODE
  } finally { Pop-Location }
} finally {
  Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue
  if ($k) { $k.Dispose() }; if ($s) { $s.Dispose() }
}
Write-Host "D13 EXIT: $D13"
```

**At each `>` prompt:**
- To approve, type exactly what the PROPOSAL line asks: `APPROVE <id12>`. Use that line's own 12 characters, and type within 90 s.
- Typing anything else declines.
- Never approve a line you have not read: side, q, L and R.
- After a BUY fill, wait about 2 minutes for the EXIT proposal; approve it the same way.
- If `EXIT refused`, `EXIT not proposed` or `EXIT declined` appears, do not retry. Let the run finish and report.
- Do not close the window or press Ctrl+C. The run ends on its own, at the latest at the exit deadline plus the closure.

**Phase D4 — post-check, immediately.**

```powershell
Push-Location (Join-Path $Repo 'harness')
try { py -3.12 -B -E -s $D13Check post --d11r-report $Report --release-sha256 $D13Sha --renewal $Out --out $D13Out; $P13 = $LASTEXITCODE } finally { Pop-Location }
Write-Host "D13 POST EXIT: $P13"
```

**Expected:** `D13_POST_CHECK PASS checks=22 failed=0`, plus the `INFO` lines. Close the window afterwards.

## Reading the result honestly

| Classification | Meaning |
| --- | --- |
| `EXITED_PENDING_ATTRIBUTION` | The expected result if the venue deducts the BTC fee intraday. Exited on the venue-reported basis; the shortfall is unattributed. The bound is **conditional on the recorded discrepancy only**; it is no guarantee against stale, hidden or later-posted holdings. `certified=no`. |
| `ROUND_TRIP_COMPLETED_FLAT` | The venue showed no shortfall. Still `certified=no`, because positive attributable fee evidence is missing. |
| `NO_ENTRY` | Declined or unfilled. `certified=yes` here only means there were no fills to certify. |
| `RESIDUAL` / `UNRESOLVED` | Separate founder disposition. There is no automatic recovery. |

**FD-C-3 full certification is not attainable with this candidate.** A future CFEE GET read is separately gated, with no mapping adopted. Nothing here guarantees an exit or flatness.

**Return** (redacted): the console output of D1–D4, without folder paths. Never include credentials, account identifiers, commitments or the root. Optionally return `P21_OPERATIONAL_CLOSURE.json`, which is a public-safe projection.

## Limitations

- Native Windows execution is unobserved. The real admission timing, PRE_START, X2 and fills are unobserved.
- Practical timing is tight, about 4 minutes from Step F post to D13 start.
- The `--at-utc-ns` option exists for offline validation only.
- No subsequent entry, top-up, recovery, automatic trading or live capital. FD-C-7 P-A and FD-V-2 are preserved.
