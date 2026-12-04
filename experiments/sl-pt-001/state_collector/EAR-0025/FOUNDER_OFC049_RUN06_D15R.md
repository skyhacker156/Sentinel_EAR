# OFC-049 — Run 06 D15R: deliberate-decline smoke rehearsal (prepared; requires D2R first)

**Prerequisites, in order:**
1. Founder D2R signed ([OFC-048](FOUNDER_OFC048_RUN06_D2R_CONDITIONAL.md)).
2. `RUN06 D2R DIGEST BOUND` printed in the same window.
3. The D15R release below signed separately.

Same UTC day: 2026-12-04, before 23:00 UTC (18:00 US Eastern).

The smoke rehearsal uses the **read-only** broker client. It renders one real-data proposal, then **declines it whatever you type**. It sends no order and constructs no order-capable client. It still appends to the account-bound journal, and that smoke snapshot becomes the D15R prefix that the [Run 06 closure verifier](OFC-041_RUN06_RENEWAL_PATHWAY.md) requires.

## 1. D15R release — sign separately

> **FOUNDER RELEASE — OFC-049 / Run 06 D15R**
> I authorize one Run 06 read-only deliberate-decline smoke rehearsal (`mode_a smoke --live`) at implementation `feed27281feeb524b082d7e1fba2af626c9a34d3` and adopted digest `6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b`, using the Run 06 D11R report (SHA-256 `8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842`) and the existing account-bound root. Scope: one proposal, deliberate decline, zero SEND_INTENT, zero orders, reconciliation and lock release. No order, recovery, Step F, D13 or pre-START authority. Activation NONE.
> Signed: __________ UTC: __________

## 2. PowerShell 5.1: same window, after the release

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Assert-Run06Pin
    if ($Run06Digest -cne '6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b') { throw 'STOP: D2R digest not bound; run the OFC-048 binding first.' }
    if ((Get-FileHash -LiteralPath $Run06Report -Algorithm SHA256).Hash.ToLowerInvariant() -cne
        '8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842') { throw 'STOP: not the D11R report.' }
    if ([DateTime]::UtcNow.Date -ne [DateTime]'2026-12-04' -or [DateTime]::UtcNow.Hour -ge 23) { throw 'STOP: outside the D11R UTC day window.' }
    $Live = Join-Path $Run06Root 'sl_pt_001i_state_paper\journal.jsonl'
    $Pre = [IO.File]::ReadAllBytes($Live)
    $PreSmokes = @(Get-ChildItem -LiteralPath $Run06Root -Directory -Filter 'mode_a_smoke_*' | ForEach-Object Name)
    Invoke-Run06Paper @('-m','sl_pt_001i.mode_a','smoke','--preflight-report',$Run06Report,
        '--adopt-policy-digest',$Run06Digest,'--journal-dir',$Run06Root,'--live')
    $New = @(Get-ChildItem -LiteralPath $Run06Root -Directory -Filter 'mode_a_smoke_*' | Where-Object { $PreSmokes -notcontains $_.Name })
    if ($New.Count -ne 1) { throw 'STOP: expected exactly one new smoke folder.' }
    $D = $New[0].FullName
    foreach ($Line in @(Get-Content -LiteralPath (Join-Path $D 'SHA256SUMS.txt'))) {
        $H, $N = $Line -split '  ', 2
        if ((Get-FileHash -LiteralPath (Join-Path $D $N) -Algorithm SHA256).Hash.ToLowerInvariant() -cne $H) { throw "STOP: manifest mismatch $N" }
    }
    $R = Get-Content -Raw -LiteralPath (Join-Path $D 'smoke_result.json') | ConvertFrom-Json
    if ($R.policy_digest -cne $Run06Digest -or $R.preflight_report_sha256 -cne '8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842' -or
        $R.declined -ne $true -or $R.orders_sent -ne 0 -or $R.journal_verified -ne $true -or
        $R.closure.exposure_state -cne 'FLAT' -or $R.closure.operationally_closed -cne 'yes' -or
        @($R.closure.ambiguous).Count -ne 0 -or @($R.closure.reconciliation_failures).Count -ne 0) {
        throw 'STOP: smoke result not a clean decline.'
    }
    $Snap = [IO.File]::ReadAllBytes((Join-Path $D 'journal_snapshot.jsonl'))
    $Now = [IO.File]::ReadAllBytes($Live)
    if ($Snap.Length -lt $Pre.Length -or [Convert]::ToBase64String($Snap, 0, $Pre.Length) -cne [Convert]::ToBase64String($Pre) -or
        [Convert]::ToBase64String($Snap) -cne [Convert]::ToBase64String($Now)) { throw 'STOP: journal continuity (prefix or live) mismatch.' }
    $Delta = [Text.Encoding]::UTF8.GetString($Snap, $Pre.Length, $Snap.Length - $Pre.Length) -split "`n" | Where-Object { $_.Trim() } |
        ForEach-Object { $_ | ConvertFrom-Json }
    $Types = @($Delta | ForEach-Object type)
    $Bad = @($Types | Where-Object { $_ -in @('SEND_INTENT','ORDER_ACK','TERMINAL','AMBIGUOUS','AUTHORIZATION','REJECTED','NOT_SENT') })
    if ($Bad.Count -ne 0) { throw "STOP: order-path records in smoke delta: $($Bad -join ',')" }
    if (@($Types | Where-Object { $_ -ceq 'PROPOSAL' }).Count -ne 1 -or @($Types | Where-Object { $_ -ceq 'DECLINED' }).Count -ne 1) {
        throw 'STOP: expected exactly one PROPOSAL and one DECLINED.'
    }
    if (@($Delta | Where-Object { $_.type -ceq 'ACCOUNT_BINDING_CHECK' } | ForEach-Object { $_.body.outcome }) -join ',' -cne 'PASS') {
        throw 'STOP: account binding not exactly one PASS.'
    }
    Push-Location -LiteralPath (Join-Path $Run06Repo 'harness')
    try {
        $Status = @(& py -3.12 -B -m sl_pt_001i.binding status)
        if ($LASTEXITCODE -ne 0 -or -not ($Status -match 'authority held: no') -or
            -not ($Status -match ('registered root: ' + [regex]::Escape($Run06Root) + ';'))) { throw 'STOP: lock release or bound root unverified.' }
    } finally { Pop-Location }
    'RUN06 D15R SUMMARY (sanitized)'
    "smoke folder:      $($New[0].Name)"
    "manifest:          $(@(Get-Content -LiteralPath (Join-Path $D 'SHA256SUMS.txt')) -join ' | ')"
    "delta types:       $($Types -join ',')"
    "digest / report:   match / match"
    "closure:           FLAT, operationally closed, 0 ambiguous, 0 reconciliation failures"
    'RUN06 D15R PASS - authority lock released; keep this window open'
}
```

## 3. At the prompts

- Two masked credential prompts: the Paper key and secret.
- The terminal renders the proposal. **Check** `SIGNAL: NONE — OPERATIONAL TEST`, the `[HEADROOM] 20 bp; minimum send bid …` line (D-1), a reservation near $10.2, and `[POLICY] digest 6e7a6204…`. If the headroom line is missing, the wrong code is running: the decline is still automatic, so return STOP.
- At `smoke test: this proposal will be DECLINED whatever you type >`, press **Enter on a blank line**. Do not paste any token.
- Expect `SMOKE_DECLINED  folder=…`, three manifest lines, then the sanitized summary ending `RUN06 D15R PASS`.

## 4. Stop conditions

Any STOP thrown above; any order-path record type in the delta; anything except exactly one new smoke folder; a missing headroom line; or an unexpected prompt. Preserve everything, do not rerun under the same release, and return the first STOP line.

## 5. Return

The signed D15R release with its UTC time, the sanitized `RUN06 D15R SUMMARY` block through `RUN06 D15R PASS`, and confirmation that the headroom line appeared. GPT then closes D15R on that sanitized return before the Step F release.
