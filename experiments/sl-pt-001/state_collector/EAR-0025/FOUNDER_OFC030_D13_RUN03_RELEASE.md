# FOUNDER RELEASE — OFC-030 / D13 RUN 03

I authorize one attended, individually approved BTC/USD Alpaca Paper round-trip attempt.

Implementation: f0dd74c6d1404c7d9e1f70a7e3cc1c810c1b2263

Adopted policy digest: e7eb4458530098207099b610b392b08a0df2e630c0b6a2dfebf8ffea53cc5fab

Step F evidence: d879d83a5bfd7a63dd400f6cf02406fe8d88ccf2

Retain conditional Path B assumptions and accepted residual incident handling.

Constraints:

- Alpaca Paper only.
- BTC/USD only.
- Limit IOC orders only.
- Separate manual BUY and EXIT tokens.
- One attended round-trip attempt.
- No automatic top-up.
- No subsequent entry.
- No automatic recovery.
- No false exact-flat closure.

Codex shall publish this release and prepare the separate immediate pre-START read-only feasibility authorization.

Provide exact PowerShell commands and explicit operator confirmation instructions.

Do not commence the order-capable run until the immediate pre-START feasibility check passes and all release conditions are satisfied.

Stop after the first round trip or an unresolved incident.

Center of gravity: RUN 03.

---

## Separate immediate pre-START release — draft, pending

“I authorize one immediate pre-START Alpaca Paper read-only feasibility refresh for OFC-030 Run 03, BTC/USD only, at the accepted implementation and adopted digest above. Preserve the original D11R report and state root. No orders or recovery authority from this read-only release.”

## Founder execution block — keep on HOLD until the separate release is recorded

Paste this whole block in the same PowerShell 5.1 session after the separate pre-START release. Existing reviewed helper `Assert-Run03Pin` and variables are required. Credential entry occurs once before the read-only probe. The checker must also pass after START on the same evidence, so the operator confirmation cannot silently carry expired feasibility forward. A failed refresh or stale START requires stopping. Any repeat connectivity or attempt requires its applicable new written release.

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
    if (($Prior -join ',') -cne 'mode_a_run_2026-12-02T045215Z_7d753a,mode_a_run_2026-12-02T045837Z_bae419') {
        throw 'STOP: unexpected order-capable run history. Preserve and review.'
    }
    if ((Read-Host 'Confirm separate pre-START written release by typing PRE-START RELEASED') -cne 'PRE-START RELEASED') {
        throw 'ABORTED: separate pre-START release not confirmed.'
    }
    $FreshOut = Join-Path $HOME ('EAR-RUN03-START-' + [guid]::NewGuid().ToString('N'))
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

## Operator inputs

- `PRE-START RELEASED` means the separate release is already recorded. `START` begins the one attended attempt after feasibility. Neither text approves a leg.
- At `approve BUY? >`, locate the current proposal's `[CONTROLS]` line. Verify side, instrument, quantity, limit, digest and expiry. If choosing to approve, type or paste `APPROVE` followed by a space and exactly the 12 hexadecimal characters shown there, without quotes, then press Enter once. Never type BUY or SELL alone.
- At `approve EXIT? >`, use the new EXIT proposal's own `APPROVE <12 hex>`; never reuse the BUY token. Confirm actual quantity and limit. The 90-second window is an upper bound. A superseded decision bar or stale send-time quote can defeat approval earlier. If uncertain, press Enter on a blank line to decline.
- On refusal, uncertainty, residual exposure, or an unexpected prompt, withhold further approvals and preserve evidence. Do not interrupt an in-flight order to try again. No rerun, resend, top-up, or recovery. Stop after the first round trip or unresolved incident.

This block was reviewed statically. Codex made no broker call and submitted no order.
