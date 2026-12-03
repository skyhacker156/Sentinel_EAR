# OFC-032 Run 04 renewal

**READY FOR SEPARATE FOUNDER RELEASES. Activation NONE. D13 HOLD.** Run 03 offline closure `40d006fe60c93d6a414286bd07fd3da5ee12a308`. Candidate stays `f0dd74c6d1404c7d9e1f70a7e3cc1c810c1b2263` at tree `3f42399f5a4c89e6b871d669f3a98141f54fead8`. Adopted digest stays `e7eb4458530098207099b610b392b08a0df2e630c0b6a2dfebf8ffea53cc5fab`.

## Gates that carry forward

Independent candidate acceptance, C0, conditional Path B and residual decision, D11R, Stage D, D2R and D15R carry forward for this unchanged pin, account-bound root and eligible original D11R report. Run 03 was verified flat with a deliberate decline and no order records or intents. Do not replay D15R when those inputs still hold. If the original report is outside its UTC day or age limit, renew D11R. A changed digest requires independent Stage D reconstruction, new D2R and D15R. Prior Step F evidence is historical; renew Step F for this attempt. Prior D13 and pre-START releases do not carry forward.

## Three distinct drafts — all unsigned

**1. Step F read-only**

> I authorize one Run 04 Step F authenticated read-only feasibility refresh for BTC/USD on Alpaca Paper at implementation f0dd74c6d1404c7d9e1f70a7e3cc1c810c1b2263 and adopted digest e7eb4458530098207099b610b392b08a0df2e630c0b6a2dfebf8ffea53cc5fab. Preserve the original D11R report and existing account-bound journal. No orders, recovery, D13 or immediate pre-START refresh authorized. Activation NONE.

**2. Run 04 D13, after Step F PASS**

> I authorize one attended BTC/USD Alpaca Paper long-only limit IOC round-trip attempt at the OFC-032 pin and adopted digest, after Run 04 Step F PASS and a separately authorized immediate pre-START feasibility PASS. Preserve the original eligible D11R report and same account-bound root. Require individual manual BUY and EXIT approvals. Retain the conditional Path B model and residual incident handling. No top-up, subsequent entry, automatic order or recovery. Stop after one round trip or an unresolved incident. Exact-flat requires no residual.

**3. Immediate pre-START read-only**

> I authorize one immediate pre-START Alpaca Paper read-only feasibility refresh for Run 04, BTC/USD only, at the OFC-032 implementation and adopted digest. Preserve the original D11R report and account-bound journal. This read-only release grants no order or recovery authority.

## Step F commands — only after release 1

Use the same PowerShell session with the [reviewed setup](https://github.com/skyhacker156/Sentinel_EAR/blob/879878b522c9ea38b37bc1abf2bc9e59694c44b5/experiments/sl-pt-001/state_collector/EAR-0025/FOUNDER_OFC030_D13_RUN03_RELEASE.md) and the OFC-019 helper definitions already loaded. Verify the original report before consuming the read-only release. The fresh report stays separate.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run03Pin
    $Digest = 'e7eb4458530098207099b610b392b08a0df2e630c0b6a2dfebf8ffea53cc5fab'
    $OriginalHash = '44e0efbecdf5b602ccbfba471566130a24286255938e6c14fdfbd7116e989974'
    if ((Get-FileHash -LiteralPath $Run03Report -Algorithm SHA256).Hash.ToLowerInvariant() -cne $OriginalHash) {
        throw 'STOP: original D11R report changed.'
    }
    $Original = Get-Content -Raw -LiteralPath $Run03Report | ConvertFrom-Json
    if ($Original.proposed_policy.digest -cne $Digest -or
        ([DateTimeOffset]::Parse($Original.observed_utc)).UtcDateTime.Date -ne [DateTime]::UtcNow.Date) {
        throw 'STOP: original D11R report or digest ineligible.'
    }
    $Fresh = Get-Run03Report
    & py -3.12 -I -B $Run03Tool $Fresh --adopted-digest $Digest
    if ($LASTEXITCODE -ne 0) { throw 'STOP: Run 04 Step F feasibility failed.' }
}
```

Return RUN03 FEASIBILITY PASS and the digest, or the first STOP. The checker retains its pinned output label. Keep the raw report private. Do not begin the next block absent a verified Step F result and releases 2 and 3.

## Run 04 PowerShell — only after all releases and Step F PASS

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run03Pin
    $Digest = 'e7eb4458530098207099b610b392b08a0df2e630c0b6a2dfebf8ffea53cc5fab'
    $OriginalHash = '44e0efbecdf5b602ccbfba471566130a24286255938e6c14fdfbd7116e989974'
    if ((Get-FileHash -LiteralPath $Run03Report -Algorithm SHA256).Hash.ToLowerInvariant() -cne $OriginalHash) {
        throw 'STOP: original D11R report hash changed.'
    }
    $Original = Get-Content -LiteralPath $Run03Report -Raw | ConvertFrom-Json
    if ($Original.proposed_policy.digest -cne $Digest -or
        ([DateTimeOffset]::Parse($Original.observed_utc)).UtcDateTime.Date -ne [DateTime]::UtcNow.Date) {
        throw 'STOP: original report or adopted digest is ineligible.'
    }
    $Prior = @(Get-ChildItem -LiteralPath $Run03Root -Directory -Filter 'mode_a_run_*' | ForEach-Object { $_.Name } | Sort-Object)
    if (($Prior -join ',') -cne 'mode_a_run_2026-12-02T045215Z_7d753a,mode_a_run_2026-12-02T045837Z_bae419,mode_a_run_2026-12-03T033652Z_477526') {
        throw 'STOP: unexpected order-capable run history. Preserve and review.'
    }
    if ((Read-Host 'Confirm recorded Run 04 D13 release and Step F PASS by typing RUN04 RELEASED') -cne 'RUN04 RELEASED') {
        throw 'ABORTED: Run 04 release and Step F not confirmed.'
    }
    if ((Read-Host 'Confirm separate pre-START written release by typing PRE-START RELEASED') -cne 'PRE-START RELEASED') {
        throw 'ABORTED: separate pre-START release not confirmed.'
    }
    $FreshOut = Join-Path $HOME ('EAR-RUN04-START-' + [guid]::NewGuid().ToString('N'))
    Push-Location -LiteralPath (Join-Path $Run03Repo 'harness')
    try {
        foreach ($Name in @('APCA_API_KEY_ID','APCA_API_SECRET_KEY')) {
            $Secret = Read-Host "$Name for the intended Alpaca PAPER account" -AsSecureString
            $Ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($Secret)
            try {
                [Environment]::SetEnvironmentVariable($Name,
                    [Runtime.InteropServices.Marshal]::PtrToStringBSTR($Ptr),'Process')
            } finally {
                [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($Ptr)
                $Secret.Dispose()
            }
        }
        $Lines = @(& py -3.12 -B -m sl_pt_001i.preflight check --live-read-only --minimum-profile OFC-014-B --out $FreshOut)
        if ($LASTEXITCODE -ne 0 -or -not ($Lines -match '^PREFLIGHT_PASS\s+source=LIVE_READ_ONLY_PAPER') -or
            -not ($Lines -match '^\s*account binding receipt: RECORDED')) {
            throw 'STOP: pre-START preflight or receipt failed.'
        }
        $Folder = @(Get-ChildItem -LiteralPath $FreshOut -Directory -Filter 'check_*')
        if ($Folder.Count -ne 1) { throw 'STOP: expected exactly one fresh report.' }
        $Fresh = Join-Path $Folder[0].FullName 'preflight_report.json'
        & py -3.12 -I -B $Run03Tool $Fresh --adopted-digest $Digest
        if ($LASTEXITCODE -ne 0) { throw 'STOP: pre-START feasibility failed.' }
        if ((Read-Host 'Feasibility passed. Type START to begin the one attended attempt') -cne 'START') {
            throw 'ABORTED: no START confirmation.'
        }
        & py -3.12 -I -B $Run03Tool $Fresh --adopted-digest $Digest
        if ($LASTEXITCODE -ne 0) { throw 'STOP: feasibility not fresh at START.' }
        & py -3.12 -B -m sl_pt_001i.mode_a run --preflight-report $Run03Report --adopt-policy-digest $Digest --journal-dir $Run03Root --live --paper-orders-authorized
        if ($LASTEXITCODE -ne 0) { throw 'STOP: preserve all evidence and do not rerun.' }
    } finally {
        Remove-Item Env:APCA_API_KEY_ID,Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue
        Pop-Location
    }
}
```

The three exact historical folders are the two December 2 attempts and verified Run 03. Any additional order-capable run folder stops startup. The block performs a separate fresh GET-only check and reuses that same evidence for the freshness check after START, then consumes the one-attempt D13 release upon proceeding. If it stops or a leg is refused, do not reuse the release, reconnect or rerun without review.

## Operator inputs

- Type RUN04 RELEASED only after the written D13 release and Step F PASS are on record. Type PRE-START RELEASED only after its separate read-only release. After the fresh check passes, START initiates only the gated attended attempt.
- At the matching BUY or EXIT prompt, verify the displayed terms and expiry. If you choose to approve, **copy the actual approval text between the quotes on the current PowerShell CONTROLS line**, paste it without quotes and press Enter once. The approval text begins with the word APPROVE, a space and the current proposal's 12 hexadecimal characters. Do not type a side name alone. At EXIT copy again from the EXIT proposal. Do not reuse a token.
- Press Enter on a blank line to decline. A superseded decision bar or stale quote may defeat approval before the displayed 90-second window ends. Stop on refusal, partial or unresolved execution, unexpected output, or after the first completed round trip. Withhold further approval and preserve evidence. No rerun, resend, top-up or recovery.

No implementation change. The PowerShell was reviewed statically against the prior pinned block. No broker contact, release or order under OFC-032.
