# OFC-055 — Run 06: D13 execution release, pre-START release, execution block, operator guide

**READY FOR FOUNDER D13 RELEASE.** Activation NONE until both releases are signed. This document grants nothing.

**Evidence chain, all recorded:**

| Stage | Evidence |
| --- | --- |
| Pin | `feed272` / `4a9ce748`; GPT `e1bb341`; founder Windows 584/584 |
| Selection | 20 bp (OFC-045) |
| D11R | `8824b5cb…`, 01:04:33Z |
| Stage D | `e07c242`; Codex and GPT `f0055da` |
| D2R | `6e7a6204…` (OFC-050); bound |
| D15R | PASS, smoke `mode_a_smoke_2026-12-04T012800Z_ef3f32`; GPT closure founder-attested |
| Step F | PASS, `405c1ba2…`, 01:37:48Z |

**Deadline:** the START feasibility check before **23:00 UTC 2026-12-04 (18:00 US Eastern)**. Practical advice: run it soon, while the evidence and the window are fresh.

## 1. D13 release — sign separately

> **FOUNDER RELEASE — OFC-055 / Run 06 D13**
> After Run 06 Step F PASS (2026-12-04T01:37:48Z) and subject to a separately authorized immediate pre-START read-only feasibility PASS, I authorize **one attended BTC/USD Alpaca Paper long-only limit IOC round-trip attempt** at implementation `feed27281feeb524b082d7e1fba2af626c9a34d3`, adopted digest `6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b`, using the Run 06 D11R report (SHA-256 `8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842`) and the existing account-bound root. It requires individual manual BUY and EXIT approvals, each with its own current token. No top-up, subsequent entry, automatic order or recovery. Stop after one round trip, a refusal or an unresolved incident. Exact flat requires no residual. The release is consumed on proceeding past START, or by any STOP. Activation for this attempt only.
> Signed: __________ UTC: __________

## 2. Pre-START release — sign separately

> **FOUNDER RELEASE — OFC-055 / Run 06 pre-START**
> I authorize one immediate pre-START authenticated read-only Alpaca Paper feasibility refresh for Run 06, BTC/USD only, at implementation `feed27281feeb524b082d7e1fba2af626c9a34d3`, profile OFC-014-B, 20 bp, checked against adopted digest `6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b`. GET only. This release grants no order or recovery authority.
> Signed: __________ UTC: __________

## 3. Execution block: PowerShell 5.1, the same restored window

There is **one** credential entry for both pre-START and the run, cleared in `finally`.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run06Pin
    $Digest = '6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b'
    if ($Run06Digest -cne $Digest) { throw 'STOP: adopted digest not bound in this window.' }
    if ((Get-FileHash -LiteralPath $Run06Report -Algorithm SHA256).Hash.ToLowerInvariant() -cne
        '8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842') { throw 'STOP: D11R report binding differs.' }
    $D11 = Get-Content -Raw -LiteralPath $Run06Report | ConvertFrom-Json
    if ($D11.proposed_policy.digest -cne $Digest -or
        ([DateTimeOffset]::Parse($D11.observed_utc)).UtcDateTime.Date -ne [DateTime]::UtcNow.Date) { throw 'STOP: D11R report ineligible (same UTC day).' }
    if ([DateTime]::UtcNow.Hour -ge 23) { throw 'STOP: past 23:00 UTC feasibility cutoff.' }
    $Prior = @(Get-ChildItem -LiteralPath $Run06Root -Directory -Filter 'mode_a_run_*' | ForEach-Object { $_.Name } | Sort-Object)
    if (($Prior -join ',') -cne 'mode_a_run_2026-12-02T045215Z_7d753a,mode_a_run_2026-12-02T045837Z_bae419,mode_a_run_2026-12-03T033652Z_477526,mode_a_run_2026-12-03T034954Z_b5ef43,mode_a_run_2026-12-03T040008Z_9d8c1d') {
        throw 'STOP: unexpected order-capable run history. Preserve and review.'
    }
    $Newest = @(Get-ChildItem -LiteralPath $Run06Root -Directory -Filter 'mode_a_*' | Sort-Object { $_.Name.Substring($_.Name.IndexOf('_2026') + 1) } | Select-Object -Last 1)
    if ($Newest[0].Name -cne 'mode_a_smoke_2026-12-04T012800Z_ef3f32') { throw 'STOP: newest mode_a folder is not the D15R smoke.' }
    if ((Read-Host 'Confirm recorded Run 06 D13 release and Step F PASS by typing RUN06 RELEASED') -cne 'RUN06 RELEASED') {
        throw 'ABORTED: Run 06 release and Step F not confirmed.'
    }
    if ((Read-Host 'Confirm separate pre-START written release by typing PRE-START RELEASED') -cne 'PRE-START RELEASED') {
        throw 'ABORTED: separate pre-START release not confirmed.'
    }
    $FreshOut = Join-Path $HOME ('EAR-RUN06-PRESTART-' + [guid]::NewGuid().ToString('N'))
    Push-Location -LiteralPath (Join-Path $Run06Repo 'harness')
    try {
        foreach ($Name in @('APCA_API_KEY_ID','APCA_API_SECRET_KEY')) {
            $Secret = Read-Host "$Name for the intended Alpaca PAPER account" -AsSecureString
            $Ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($Secret)
            try {
                [Environment]::SetEnvironmentVariable($Name, [Runtime.InteropServices.Marshal]::PtrToStringBSTR($Ptr), 'Process')
            } finally {
                [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($Ptr)
                $Secret.Dispose()
            }
        }
        $Lines = @(& py -3.12 -B -m sl_pt_001i.preflight check --live-read-only --minimum-profile OFC-014-B --proposal-bid-headroom-bps 20 --out $FreshOut)
        $Lines | Out-Host
        if ($LASTEXITCODE -ne 0 -or -not ($Lines -match '^PREFLIGHT_PASS\s+source=LIVE_READ_ONLY_PAPER') -or
            -not ($Lines -match '^\s*account binding receipt: RECORDED')) { throw 'STOP: pre-START preflight or receipt failed.' }
        $Folder = @(Get-ChildItem -LiteralPath $FreshOut -Directory -Filter 'check_*')
        if ($Folder.Count -ne 1) { throw 'STOP: expected exactly one fresh report.' }
        $Fresh = Join-Path $Folder[0].FullName 'preflight_report.json'
        & py -3.12 -I -B $Run06Tool $Fresh --adopted-digest $Digest
        if ($LASTEXITCODE -ne 0) { throw 'STOP: pre-START feasibility failed.' }
        if ((Read-Host 'Feasibility passed. Type START to begin the one attended attempt') -cne 'START') {
            throw 'ABORTED: no START confirmation.'
        }
        & py -3.12 -I -B $Run06Tool $Fresh --adopted-digest $Digest
        if ($LASTEXITCODE -ne 0) { throw 'STOP: feasibility not fresh at START.' }
        & py -3.12 -B -m sl_pt_001i.mode_a run --preflight-report $Run06Report --adopt-policy-digest $Digest --journal-dir $Run06Root --live --paper-orders-authorized
        if ($LASTEXITCODE -ne 0) { throw 'STOP: preserve all evidence and do not rerun.' }
    } finally {
        Remove-Item Env:APCA_API_KEY_ID,Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue
        Pop-Location
    }
}
```

**Timing constraint built into the pinned checker:** each feasibility check requires the fresh report to be **at most 15 s old**. After the pre-START preflight prints, you have about 15 s in total to read `RUN03 FEASIBILITY PASS`, type `START` and press Enter. **Have `START` ready to type.** If the second check says `STOP: feasibility not fresh at START`, that is a clean NO-START. There was no order authority yet, but the D13 release is consumed. Do not rerun.

## 4. Operator guide: read it before pasting

**Before you paste:**
- Synchronize the Windows clock.
- Keep a UTC seconds display visible.
- Do any waiting *before* the block.

The goal is for the run's BUY proposal to land **early in a fresh UTC minute**, within the first ~20 s after a minute boundary. Since the pre-START plus START takes about 20–30 s, start entering credentials at roughly **:35–:45 seconds** of the preceding minute. Never wait at the START prompt for a rollover; that breaks the 15 s rule.

**BUY prompt.** Verify every item. If any is wrong, press Enter on a blank line.
- `ALPACA PAPER ORDERS` in the header, and `SIGNAL: NONE — OPERATIONAL TEST`.
- The `decision bar` is the **newest completed minute**: start time = current minute − 1. If you are within ~15 s of the next minute boundary, decline (R21 risk).
- `BUY ~0.00019 BTC/USD @ limit …`, reservation about **$10.2**, R7 $150 and R8 $300 caps shown.
- **`[HEADROOM] 20 bp; minimum send bid X`.** This is your void line: if the bid falls below X before send, the engine refuses. **If this line is missing, decline.**
- `[POLICY] digest 6e7a62045e18…`.
- To approve: **copy the text between the quotes** on the `[CONTROLS]` line (`APPROVE` + 12 hex), paste it, and press Enter **once**. Do it promptly. R4 refuses a send-time quote older than 15 s, and the approval window is 90 s. Never type a token by hand and never reuse one.

**After the BUY:**
- If the BUY is **refused** (headroom, modeled EXIT floor, R21 or R4), the run ends at NO_ENTRY. With D-2 the refusal record now holds the refreshed quote and thresholds. **Stop. No rerun.**
- If the BUY fills (fully or partially), the engine **holds about 120 s**, then proposes the EXIT. Do nothing during the hold.

**EXIT prompt:**
- It sells the full sellable holding at floor(bid). Check `EXIT`, the quantity (about 0.000191 BTC after the BTC fee), the limit near the current bid, and the digest.
- Copy the **new** EXIT token from the current `[CONTROLS]` line. Do not reuse the BUY token.
- If the EXIT value would fall below the $10.03 floor (a bid drop of more than about the 1% modeled EXIT stress), the engine records `RESIDUAL_BELOW_COST_FLOOR` and stops: an **incident**.
- Declining the EXIT also leaves an open position: an incident.
- There is only one EXIT attempt in first-contact mode.

**Stop conditions:** any `STOP:` or `ABORTED:`, a refusal, a partial or ambiguous outcome, unexpected output, or after the one round trip. Preserve everything. **No rerun, resend, top-up or recovery** without a separate written release.

## 5. Immediately after: offline closure (no broker)

Run the [OFC-041 §H closure block](OFC-041_RUN06_RENEWAL_PATHWAY.md) in the same window. Expected outcomes:
- `RUN06 VERIFIED` (NO_ENTRY or ROUND_TRIP_COMPLETED), exit 0;
- `RUN06 INCIDENT CLASSIFIED`, exit 2;
- `STOP`, exit 1.

Then `RUN06 OFFLINE: correct bound root; authority lock released`.

## 6. Return

1. Both signed releases with their UTC times.
2. The pre-START 14 PASS lines, the receipt line, both `RUN03 FEASIBILITY PASS` lines and the digest.
3. The final `mode_a` line (`<MILESTONE>  folder=…`) with the path redacted, and its three manifest lines.
4. The §5 output: the `RUN06 hashes`, `RUN06 evidence`, `RUN06 INTEGRITY VERIFIED` and `RUN06 VERIFIED` or `INCIDENT` lines, plus the lock line.
5. Or the first STOP or ABORTED line.

Review the evidence line for private identifiers before relaying it. The verifier omits coids and venue order IDs by design.
