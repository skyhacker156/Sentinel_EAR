# SL-PT-001 · OFC-006B · D15 evidence verification (offline) and the refreshed feasibility check

**Participant:** Claude (Operational Lead). **Activation: NONE. D13 is NOT authorized. No orders.**

This package answers Codex's HOLD at `ea698d1d0019ff87fcd24d79e40e16cab3e8f9d0` (`CODEX_OFC_006_RETURN.md`). Codex asked for three outstanding D15 evidence outcomes, recomputed by you from the preserved bytes:
1. The three artifact hashes.
2. The proposal-to-decline identifier match.
3. D11 report SHA-256 equality.

**D15 is not repeated.** No defect requires it. The implementation pin `1f157ece…` is unchanged.

## 1. What the verifier checks (`ofc006b_d15_verify.py`, sha256 `c8ed6949cc835bb3db2a062f286a2ab427222843493de94f1c00c4f86e584138`)

It is **offline**:
- It imports no network module, and checks that itself.
- It makes no broker contact.
- It reads, and never writes to, the preserved files.
- It verifies the hash chain on a temporary **copy** of the snapshot.
- It uses the pinned harness only for its canonical-JSON and journal-chain functions.

| # | Dispatch item | Checks (each PASS/FAIL) |
|---|---|---|
| 1 | Locate artifacts | Exactly one `mode_a_smoke_*` folder in `sentinel_paper_3000`; no `mode_a_run_*` folder yet |
| 2 | Three hashes | The manifest lists exactly `journal_snapshot.jsonl`, `smoke_result.json`, `smoke_terminal.txt`; each SHA-256 is **recomputed from the bytes** and equals the manifest; the journal hash chain is recomputed |
| 3 | Identifier match | Exactly one PROPOSAL and one DECLINED. The proposal id equals the **canonical hash of the journaled proposal body**. DECLINED id = PROPOSAL id = `smoke_result.proposal_id`. The terminal shows the same id and its `APPROVE <12>` token. DECLINED comes after PROPOSAL. The proposal is BUY, OPERATIONAL_TEST, adopted digest. |
| 4 | D11 report | SHA-256 of the report bytes = the D11 folder manifest = `smoke_result.preflight_report_sha256`; the report proposes the adopted digest |
| 5 | Zero orders | Zero SEND_INTENT; no order, authorization, halt or refusal record of any kind; `orders_sent` 0; declined; journal verified; digest; recorded types = recomputed types; binding check PASS; closure FLAT and operationally closed with no reconciliation failure; operational-test banner |
| — | Continuity | The live account journal still **begins byte-for-byte with the D15 snapshot**, and **no record has been appended since D15** |
| 6 | Sanitized return | It writes `D15_VERIFICATION_RETURN.json` and `SHA256SUMS_D15.txt` to a new folder outside the repository |
| 7 | Exclusions | No proposal or authorization id, no D11 report hash, no balances, no raw journal or terminal text, no account or binding data. **A self-scan refuses to write** if a private value, or any 32+ hex string other than the three artifact hashes, the digest and the pin, would enter the return. |

**Exit codes:**
- 0: `D15 EVIDENCE VERIFIED`.
- 2: a check failed. The return is still written, marked `FAIL`, so the failure is preserved.
- 1: could not run, or refused to write.

**Tested by Claude** (author tests; not independent) on a simulated D15 built with the pinned `smoke` and `write_artifacts` code:
- **Clean folder:** all PASS.
- **Tampered terminal:** hash FAIL.
- **Altered report byte:** D11 equality FAIL.
- **Altered `smoke_result` proposal id:** hash FAIL and identifier FAIL.
- **Record appended to the live journal:** continuity FAIL.

## 2. Block V · Offline verification (no credentials; no broker; GitHub read only, to fetch the verifier)

Run in the same Windows PowerShell 5.1 window as before; `$ReportPath` is used if it is still set.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Set-Location -LiteralPath 'C:\Users\gosur\Sentinel_EAR'
    $Impl = '1f157ece60dc231979ee00f596b97c7dc17f2cc7'; $Tree = '283626bfb2f04bbd3648a37afb39dcaf36adf388'
    $Digest = 'e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b'
    $VerSha = 'c8ed6949cc835bb3db2a062f286a2ab427222843493de94f1c00c4f86e584138'
    $Dir = 'experiments/sl-pt-001/state_collector/EAR-0025'
    if ((git rev-parse HEAD) -ne $Impl -or (git rev-parse 'HEAD^{tree}') -ne $Tree -or (git status --porcelain)) { throw 'STOP: clean pinned checkout required.' }
    if (Get-Process -Name py, python -ErrorAction SilentlyContinue) { throw 'STOP: a Python process is running; close Sentinel first.' }

    git fetch origin claude/ear-0025-bounded-closure
    if ($LASTEXITCODE -ne 0) { throw 'STOP: fetch failed.' }
    $Tmp = Join-Path ([IO.Path]::GetTempPath()) ('ofc006b-' + [guid]::NewGuid().ToString('N')); New-Item -ItemType Directory $Tmp | Out-Null
    $V = Join-Path $Tmp 'ofc006b_d15_verify.py'
    cmd /c "git show origin/claude/ear-0025-bounded-closure:$Dir/ofc006b_d15_verify.py > `"$V`""
    if ((Get-FileHash $V -Algorithm SHA256).Hash.ToLower() -ne $VerSha) { throw 'STOP: verifier bytes differ from OFC-006B.' }

    if (-not $ReportPath -or -not (Test-Path -LiteralPath $ReportPath)) { $script:ReportPath = (Read-Host 'Path of the ACCEPTED private preflight_report.json').Trim('"') }
    $Rp = (Resolve-Path -LiteralPath $ReportPath).Path
    if ($Rp.StartsWith((Get-Location).Path, [StringComparison]::OrdinalIgnoreCase)) { throw 'STOP: the report must stay outside the repository.' }
    $StateRoot = Join-Path $HOME 'sentinel_paper_3000'
    if (-not (Test-Path -LiteralPath $StateRoot -PathType Container)) { throw 'STOP: state root not found.' }
    $script:D15VOut = Join-Path $HOME ('EAR-D15V-' + [guid]::NewGuid().ToString('N'))

    & py -3.12 -I -B $V --harness (Join-Path (Get-Location).Path 'harness') --state-root $StateRoot --report $Rp --digest $Digest --out $script:D15VOut
    $Exit = $LASTEXITCODE
    if ($Exit -eq 1) { throw 'STOP: verifier could not run or refused to write. Report the line above.' }

    $Ret = Join-Path $script:D15VOut 'D15_VERIFICATION_RETURN.json'
    $Acct = Read-Host 'Paper account number (local check only; never saved)'
    if (Select-String -LiteralPath $Ret -SimpleMatch -Pattern $Acct) { Remove-Variable Acct; Remove-Item -Recurse $script:D15VOut; throw 'STOP: identifier found; return deleted.' }
    Remove-Variable Acct
    $H = (Get-FileHash $Ret -Algorithm SHA256).Hash.ToLower()
    if ((Get-Content (Join-Path $script:D15VOut 'SHA256SUMS_D15.txt')) -ne "$H  D15_VERIFICATION_RETURN.json") { throw 'STOP: return manifest mismatch.' }
    Get-Content $Ret                      # REVIEW: outcomes, three artifact hashes, types, q and limit only
    if ($Exit -eq 0) { "D15 VERIFICATION RETURN READY (not published): sha256 $H" } else { "D15 VERIFICATION FAILED (exit 2): preserve $script:D15VOut and report; do not publish as a PASS." }
}
```

### Expected output

```
PASS  no network module loaded by this verifier  (none)
PASS  exactly one preserved D15 smoke folder  (1 found)
PASS  no D13 run folder yet  (0 found)
PASS  smoke manifest lists exactly the three artifacts  (journal_snapshot.jsonl,smoke_result.json,smoke_terminal.txt)
PASS  recomputed sha256 equals manifest: journal_snapshot.jsonl
PASS  recomputed sha256 equals manifest: smoke_result.json
PASS  recomputed sha256 equals manifest: smoke_terminal.txt
PASS  journal snapshot hash chain recomputed  (8 records)
PASS  exactly one PROPOSAL and one DECLINED  (1/1)
PASS  proposal side BUY, mode OPERATIONAL_TEST, policy digest adopted
PASS  proposal id is the canonical hash of the journaled proposal body
PASS  DECLINED proposal id == PROPOSAL id == smoke_result proposal id
PASS  terminal shows the same proposal id and its approval token
PASS  decline recorded after the proposal
PASS  D11 report bytes == D11 manifest == smoke_result.preflight_report_sha256
PASS  D11 report proposes the adopted digest
PASS  zero SEND_INTENT records
PASS  no order, authorization, halt or refusal record of any kind  (none)
PASS  smoke_result: SMOKE_TEST, declined, orders_sent 0, journal verified
PASS  smoke_result policy digest == adopted digest
PASS  smoke_result journal_types == recomputed snapshot types
PASS  account binding check outcome PASS
PASS  closure: operationally closed, FLAT, no reconciliation failure
PASS  operational-test banner on screen
PASS  live account journal begins with the D15 snapshot (continuity)  (records appended since D15: 0)
PASS  no record appended to the account journal since D15  (0)
  <64 hex>  journal_snapshot.jsonl
  <64 hex>  smoke_result.json
  <64 hex>  smoke_terminal.txt
D15 EVIDENCE VERIFIED  return sha256 <64 hex>
Paper account number (local check only; never saved): ...
{ ...the return... }
D15 VERIFICATION RETURN READY (not published): sha256 <64 hex>
```

**Stop conditions:**
- Any `STOP` or `FAIL` line, or exit 1 or 2.
- More than one smoke folder, or any run folder.
- Records appended since D15.

Preserve everything and report the lines. Do not delete or edit anything in `sentinel_paper_3000`.

## 3. Block P · Publish the sanitized return (GitHub only)

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Set-Location -LiteralPath 'C:\Users\gosur\Sentinel_EAR'
    $Impl = '1f157ece60dc231979ee00f596b97c7dc17f2cc7'; $FEv = 'cc71b5ddcd061d2ce0a3781ee4c14769ac2f99fa'
    $Ev = 'experiments\sl-pt-001\state_collector\EAR-0025\founder_evidence'
    $Ret = Join-Path $script:D15VOut 'D15_VERIFICATION_RETURN.json'
    if (-not $script:D15VOut -or -not (Test-Path $Ret)) { throw 'STOP: run block V first.' }
    if ((Get-Content $Ret -Raw | ConvertFrom-Json).verdict -ne 'D15 EVIDENCE VERIFIED') { throw 'STOP: the return is not a PASS.' }
    if ((Read-Host 'Type PUBLISH to publish the sanitized D15 verification return') -ne 'PUBLISH') { throw 'ABORTED.' }
    if (git status --porcelain) { throw 'STOP: working tree not clean.' }
    git fetch origin founder/ear-0025-d11-evidence
    if ((git rev-parse origin/founder/ear-0025-d11-evidence) -ne $FEv) { throw 'STOP: founder branch moved from the D2 commit.' }
    if (git branch --list founder/ear-0025-d11-evidence) { git switch founder/ear-0025-d11-evidence; git merge --ff-only origin/founder/ear-0025-d11-evidence }
    else { git switch -c founder/ear-0025-d11-evidence --track origin/founder/ear-0025-d11-evidence }
    if ($LASTEXITCODE -ne 0 -or (git rev-parse HEAD) -ne $FEv) { throw 'STOP: local founder branch is not at the D2 commit.' }
    if (Test-Path (Join-Path $Ev 'D15_VERIFICATION_RETURN.json')) { throw 'STOP: a D15 return already exists.' }
    Copy-Item $Ret, (Join-Path $script:D15VOut 'SHA256SUMS_D15.txt') -Destination $Ev
    git add -- "$Ev\D15_VERIFICATION_RETURN.json" "$Ev\SHA256SUMS_D15.txt"
    if ((git diff --cached --name-only).Count -ne 2) { throw 'STOP: unexpected staged files.' }
    git commit -m "SL-PT-001 OFC-006B: founder D15 offline evidence verification return (sanitized; outcomes only). Activation: NONE"
    git push origin founder/ear-0025-d11-evidence
    if ($LASTEXITCODE -ne 0) { throw 'STOP: push failed.' }
    $Pub = git rev-parse HEAD
    if ((git ls-remote origin refs/heads/founder/ear-0025-d11-evidence).Split()[0] -ne $Pub) { throw 'STOP: remote does not show the commit.' }
    git switch --detach $Impl
    "PUBLISHED D15 VERIFICATION founder/ear-0025-d11-evidence $Pub  (send to Codex and Claude)"
}
```

**Return:** the `PUBLISHED D15 VERIFICATION … <sha>` line.

**Then:**
1. Codex reviews the verifier and your return, and publishes its final D15 disposition.
2. If Codex accepts, Claude publishes `D15_CLOSURE_RECORD.md` and the final D13 handoff.

## 4. Block F · Refreshed read-only venue feasibility check: READ-ONLY, REQUIRES ITS OWN WRITTEN RELEASE

Codex requires a separately scoped feasibility check **before** the D13 release. That is this block.

**The second check is preserved.** The D13 block (OFC-006 §5) still runs the same probe again, immediately before `START`. The BUY checklist still requires the actual proposal limit to be ≥ 59,691.73. Each EXIT must use the displayed eligible quantity and current terms.

**Suggested release:**

> "Feasibility check released: one read-only run of ofc005_venue_minimum_probe.py against the $3,000 paper account. No orders. D13 not authorized."

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Set-Location -LiteralPath 'C:\Users\gosur\Sentinel_EAR'
    $Impl = '1f157ece60dc231979ee00f596b97c7dc17f2cc7'; $Tree = '283626bfb2f04bbd3648a37afb39dcaf36adf388'
    $Digest = 'e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b'
    $ProbeSha = 'f49c42bd86fab5f92722eadc146ebddb05a724ced515a19348ec77efc193ab12'
    if ([DateTime]::UtcNow -ge [DateTime]::Parse('2026-12-02T23:00:00Z').ToUniversalTime()) { throw 'STOP: past the 23:00Z cut-off.' }
    if ((git rev-parse HEAD) -ne $Impl -or (git rev-parse 'HEAD^{tree}') -ne $Tree -or (git status --porcelain)) { throw 'STOP: clean pinned checkout required.' }
    git fetch origin claude/ear-0025-bounded-closure; if ($LASTEXITCODE -ne 0) { throw 'STOP: fetch failed.' }
    $Probe = Join-Path ([IO.Path]::GetTempPath()) ('ofc005probe-' + [guid]::NewGuid().ToString('N') + '.py')
    cmd /c "git show origin/claude/ear-0025-bounded-closure:experiments/sl-pt-001/state_collector/EAR-0025/ofc005_venue_minimum_probe.py > `"$Probe`""
    if ((Get-FileHash $Probe -Algorithm SHA256).Hash.ToLower() -ne $ProbeSha) { throw 'STOP: probe bytes differ.' }
    if (-not $ReportPath -or -not (Test-Path -LiteralPath $ReportPath)) { $script:ReportPath = (Read-Host 'Path of the ACCEPTED private preflight_report.json').Trim('"') }
    Set-Location -LiteralPath '.\harness'
    try {
        foreach ($Item in @(@{ N = 'APCA_API_KEY_ID'; P = 'Alpaca PAPER key ID (3000 USD account)' },
                            @{ N = 'APCA_API_SECRET_KEY'; P = 'Alpaca PAPER secret' })) {
            $Sec = Read-Host $Item.P -AsSecureString; $B = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($Sec)
            try { [Environment]::SetEnvironmentVariable($Item.N, [Runtime.InteropServices.Marshal]::PtrToStringBSTR($B), 'Process') }
            finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($B); $Sec.Dispose() }
        }
        & py -3.12 -I -B $Probe --preflight-report (Resolve-Path -LiteralPath $ReportPath).Path --adopt-policy-digest $Digest
        $Exit = $LASTEXITCODE
    } finally { Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue; Set-Location -LiteralPath '..' }
    if ($Exit -ne 0) { throw "STOP: feasibility exit $Exit. Do not release D13 on this result." }
    "FEASIBILITY PASS at $([DateTime]::UtcNow.ToString('s'))Z (return the probe lines above; D13 still requires its own release and the second check before START)"
}
```

**Return:** all probe lines. They hold only asset metadata, the quote and computed values.

**What the probe checks:**
- **STOP rules:**
  - the asset is active and tradable;
  - the venue minimum is unchanged at 0.00001676, and the increments are unchanged;
  - the modeled post-fee quantity is sellable (zero headroom, as Codex notes);
  - q × L ≥ $1.003;
  - the time is before 23:00Z.
- **INFO only:** the cadence line.

**If the result is STOP on price,** waiting and re-running is allowed under the same release. **If the result is STOP on the minimum or the increments,** repeat D11.

## 5. Status

| Gate | Status |
|---|---|
| D2 | ADOPTED (`cc71b5d`) |
| D15 execution | PASS (founder-reported) |
| D15 evidence acceptance | **HOLD** until block V, block P, Codex review and Codex acceptance |
| D15 closure record | Not written; written only after Codex accepts |
| Feasibility (block F) | Prepared; needs its own written release |
| D13 | **NOT AUTHORIZED.** Must start before 2026-12-02T23:00Z. |
