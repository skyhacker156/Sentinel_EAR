# PORTFOLIO-RECONCILIATION-001 — Bounded documentary reconciliation (Claude)

Founder dispatch SUBUTAI — PORTFOLIO RECONCILIATION, 2026-12-20. Documentary only.
No self-verification, execution, acquisition, new campaign or protocol amendment.
All STOP and HOLD conditions preserved. Activation NONE.

Labels: **[EST]** established in the record with non-author check · **[AUTH]** author-reported
(Claude) · **[FDR]** founder-reported, not in record · **[UNV]** unverified · **[DEP]** unresolved dependency.

## 1. BRIDGE-001 — latest candidate, verification, blockers, authorization

| Item | State |
|---|---|
| Latest operative candidate | BRIDGE-001-B-C3.1 `980125b23fbde1981bed3b10a6c9013bb60c343c` (consolidated spec + Codex packets) |
| Status | **STOP, adopted by founder 2026-12-19**; terminal closeout `a469d7cb` [EST: founder decision recorded] |
| Classification | Negative design assessment, not an empirical result. Nothing acquired or executed |
| Codex C3.1-V Stage 1 | `70d9df693196f27a5a9f15728762f3cc1e02d5e2`, **Provisional HOLD**. Gives the B2 counterexample (b=0, z=10, P(Y=4)=.51, P(Y=10)=.49: remove 6.94 vs retain 3.06) [EST: non-author]. Disclosed it is not context-blind |
| Codex Stage 2 | Unopened; stood down by closeout |
| Mathematical STOP assessment | `a5616a62` — B2 claim false; population empty as declared (z=0 whenever D>T); repaired population near-forced [AUTH; B2 defect independently shown by Codex; emptiness and near-forcing are author derivations, UNV] |
| Earlier non-author checks | Codex C2-V final `2dd27d81` (HOLD; V11 clearance); Gemini C1 HOLD `db647ce1`, C2 PASS `eb1c935a`, C3 REVISE `0c6c404d` (blinding compromised, disclosed) |
| Outstanding blockers | None operative: line closed. Any salvage would need new constants, review cycle, BTS written terms, time-zone confirmation and acquisition (closeout §3) |
| Authorization | None live. Closeout: no new BRIDGE assignment; removed from Codex queue (SL-GOV-FOUNDATION-001 `87a0d74`) |
| Charter | Goal 2 **unmet** [EST: founder decision] |
| Founder action pending [DEP] | Command Center archival of `SL-D-95F0CA1B6689`, `SL-D-9F54A3EDF855`, `SL-D-4DC7C9D47078`, `SL-D-5DF85D846053` per closeout; completion not visible in Git |

## 2. Why BRIDGE-001 was omitted from the resumption recommendation

It is closed STOP by founder decision, and the closeout forbids a new assignment, so it is
not a resumable line. PORTFOLIO-REASSESSMENT-001 lists it as a design-level negative finding
(§1 row 4) and an abandoned line (§4), which is correct. The omission in the 2026-12-20 sync
return (`f18e2a9`) was a presentation gap: it should have listed BRIDGE explicitly as
**closed, not resumable**. No substantive change.

## 3. AR-MINI-001 E1 — artifacts required for preservation

**Record state first.**
- Protocol AR-MINI-001-A-C1 `fc996b45`, SHA-256 `9f6b513ad31a09840bce10004176ba2092677169bab727d35707518ba857040e` [EST: frozen].
- Implementation I1-C1 code `885def7e4f7f9671668f37e76a50669311ff79f3`, pin `6c3bd760` [AUTH].
- **No Codex verification of I1-C1 exists in Git** (no `*ar-mini-001-i1-c1-v*` branch). The only review is AR-MINI-001-V `cb0faf2` = **HOLD E1** on the prior candidate [DEP].
- **No E1 authorization is recorded in Git.** I1-C1 states "E1 is not authorized" [DEP].
- That E1 was executed is [FDR] only (CLAUDE-CAMPAIGN-001, SL-KNOW-001 §2.5). No E1 result has been seen by Claude.

Preserving the output records what happened; it does not cure the missing verification or authorization, which must be stated with any committed result.

**Artifacts (founder-local), as written by the pinned code:**

| Artifact | Path (Windows) | Integrity reference |
|---|---|---|
| Result | `%USERPROFILE%\SentinelRuns\ARMINI001_<yyyyMMddTHHmmssZ>\AR_MINI_001_RESULT.json` | sidecar below; JSON embeds `protocol_sha256`, `python`, `numpy` |
| Result checksum | same folder, `AR_MINI_001_RESULT.json.sha256` | written by `armini.py` at run time |
| Single-execution marker | `%USERPROFILE%\.sentinel_markers\AR-MINI-001_9f6b513ad31a0984_I1-C1.marker` | contains `reserved_utc … protocol …` |
| Code actually run | the folder `run_armini.ps1` was launched from | `armini.py` `cdc840a0…c30a`, `test_armini.py` `6b46c4ad…fbb5`, `run_armini.ps1` `3ee893fc…2094`, `requirements.txt` `5c12d85e…59d5` |
| Console output | only if the founder saved it | launcher does not write a log |

Expected: exactly one `ARMINI001_*` folder and one marker. More than one folder, or a result without a marker, is a no-rerun / provenance anomaly to report, not resolve.

## 4. PowerShell 5.1 — founder-local evidence preservation (read and copy only)

Nothing below runs the experiment. Set the two paths first.

```powershell
$code = 'C:\path\to\armini'        # folder run_armini.ps1 was launched from
$repo = 'C:\path\to\Sentinel_EAR'  # local clone
# 1. Marker
$m = Join-Path $env:USERPROFILE '.sentinel_markers\AR-MINI-001_9f6b513ad31a0984_I1-C1.marker'
if (Test-Path $m) { Get-Content $m } else { Write-Host 'NO MARKER - stop and report' }
# 2. Run folders (expect exactly one)
$runs = @(Get-ChildItem (Join-Path $env:USERPROFILE 'SentinelRuns') -Directory -Filter 'ARMINI001_*')
$runs | Select-Object Name, LastWriteTime
if ($runs.Count -ne 1) { Write-Host "RUN COUNT $($runs.Count) - stop and report" }
# 3. Result checksum
$r = Join-Path $runs[0].FullName 'AR_MINI_001_RESULT.json'
$got = (Get-FileHash -Algorithm SHA256 $r).Hash.ToLower()
$exp = ((Get-Content "$r.sha256") -split '\s+')[0]
"result: $got  expected: $exp  match: $($got -eq $exp)"
# 4. Code hashes actually run
Get-FileHash -Algorithm SHA256 (Join-Path $code 'armini.py'),(Join-Path $code 'test_armini.py'),(Join-Path $code 'run_armini.ps1'),(Join-Path $code 'requirements.txt') | ForEach-Object { "$($_.Hash.ToLower())  $(Split-Path $_.Path -Leaf)" }
# 5. Copy into the repo on a founder branch (no merge)
$dst = Join-Path $repo 'evidence\ar-mini-001-e1'
New-Item -ItemType Directory -Force $dst | Out-Null
Copy-Item $r, "$r.sha256" $dst
Copy-Item $m (Join-Path $dst 'marker.txt')
git -C $repo checkout -b founder/ar-mini-001-e1
git -C $repo add evidence/ar-mini-001-e1
git -C $repo commit -m "AR-MINI-001 E1: founder-local result, checksum and marker (preservation only; I1-C1 unverified, E1 authorization not in record)"
git -C $repo push -u origin founder/ar-mini-001-e1
```

Stop conditions: no marker; run count ≠ 1; `match: False`; any code hash differing from §3. Report the
output instead of committing. Paste the step 4 output into chat so the code provenance can be recorded.

## 5. SENTINEL-METHODS-001 R2 freeze integrity and verification queue

Mechanical integrity check executed by Claude (author) on 2026-12-20 — a checksum comparison,
**not** a verification of the note's claims:
- All 11 entries in `methods/MANIFEST.sha256` at `dfb41d73` match file contents (OK ×11).
- R2_FREEZE table hashes equal the manifest for METHODS_NOTE, CLAIMS_LEDGER, EVIDENCE_INDEX, VERIFICATION_REQUIREMENTS, R2_CHANGES.
- `dfb41d73` → branch tip `dc5a212` adds only `R2_FREEZE.md` and `.sha256`; no manuscript change. `R2_FREEZE.md` matches its sidecar `83890226…a110`.
- R2-V packet (`4ce74d3`): `r2v/R2V_MANIFEST.sha256` 4/4 OK.

**Queue** [DEP]: priority V1, V3, V4, V5, V7, V13, V17, V18 — packet ready, **not started** (no
`codex/methods-r2-v` branch). Open at recorded priority: V2, V6, V8, V9, V10, V12, V14, V15, V16.
Closed by non-author: V11 only (Codex `2dd27d81`). Founder must relay the packet to Codex.

## 6. Single highest-value research action needing no Codex verification

**Q-SEIS F3 literature check** (documentary): does published seismology already characterize
first-posted versus reviewed magnitude revision? It is the gating question in
PORTFOLIO-REASSESSMENT-001 §6-B; it needs no data, compute, acquisition or verifier; and it decides
whether a Goal 2 charter amendment is worth proposing. If the answer is "already characterized",
Q-SEIS is closed cheaply; if not, a prospective-only design can be framed.
Requires a founder dispatch. It opens no line and amends nothing.

## Summary of dependencies

1. Codex: R2-V priority checks (methods note).
2. Founder: Command Center BRIDGE archival; AR-MINI-001 E1 preservation per §4; record whether E1 was authorized.
3. Founder: decide on the Q-SEIS F3 literature check.
4. Founder: annual report (SL-G1, `65de923`).
