# OFC-003 · D11 Authenticated Read-Only Paper Pre-flight: Founder Commands (Claude)

**Verdict: READY FOR FOUNDER D11 RELEASE.** **Activation: NONE.** **This document is not the release.**

D11 runs only after your separate, explicit D11 authorization. D2, D15 and D13 remain unauthorized.

## 1. Founder C0 return (recorded)

| Item | Value |
|---|---|
| Return | **`OFC-002 operational C0 PASS`** (Founder-reported, 2026-12-01) |
| Procedure | Codex's corrected C0, `FOUNDER_C0_VERIFIED.md` on `codex/ear-0025-independent-closure` @ `0b67cfef`. It supersedes the C0 in Claude's `FOUNDER_COMMANDS.md`. |
| What C0 did | Single-user SID ACL on `%LOCALAPPDATA%\SentinelEAR`; pre-created `key\` and `registry\`, each verified to inherit exactly that one rule |
| Preceding evidence | `OFC-002 Windows precreated-directory probe PASS`: same-user re-open, competing-process lock refusal, ACLs on the directories and files. The earlier failed scratch probe stays on record (Codex). |

## 2. Evidence supporting READY

| Requirement | Evidence | Who |
|---|---|---|
| Accepted implementation pin | `1f157ece60dc231979ee00f596b97c7dc17f2cc7`, tree `283626bfb2f04bbd3648a37afb39dcaf36adf388` | Codex verified |
| Independent closure | `CODEX_CLOSURE_STATE.json` disposition **READY FOR FOUNDER PREFLIGHT** (`0b67cfef`); `CODEX_OFC_001_RETURN.md`: CX-01, CX-03, CX-05 and the CX-02 Linux checks passed; native Windows custody closed by the probe plus C0 | Codex (independent) |
| Windows regression | A PASS, 354/354, 214/214, 25/25, B PASS | Founder-executed author tests |
| Operational domain protected | `OFC-002 operational C0 PASS` | Founder |
| Read-only boundary of D11 | `preflight.py` builds only `ReadOnlyTransport`, which can emit only GET, to `paper-api.alpaca.markets` and `data.alpaca.markets` on allowlisted paths. The live host is refused before a connection exists. `preflight.py` never imports the order transport (AST tests). Each report records `post_or_delete_capability: none (GET-only transport)` and every request with its method; the block below verifies both. | Code and tests; Codex confirms independently under OFC-003 |
| No order authority | D11 cannot reach `mode_a run` or `paper_broker`. The only local write besides the report is the private D11 receipt (FD-2). | Code |

**Remaining risk (UNVERIFIED until this run):**
- live Alpaca paper responses and field semantics, e.g. whether `account_number`/`id` are present and the asset increments;
- quote freshness on the day.

Each produces a FAIL or a refusal, never a silent pass.

## 3. Prerequisites, all required, checked before you type any key

1. Your **D11 release** (written).
2. Windows PowerShell 5.1, the **same Windows user** that ran C0, on the same machine that will run D2–H.
3. Clean checkout at the pin. The block verifies it offline.
4. The **$3,000 paper account's** key ID and secret, at hand. **No other account.**
5. No Sentinel process running.
6. The paper account has **no open orders**. It should be **flat**: a BTC position passes D11 but blocks the later Mode A entry.
7. Windows clock synchronised (Settings → Time → Sync now).
8. A plan to finish D2, D15 and D13 **within 24 h** of the accepted report. `mode_a` refuses older reports. Otherwise D11 is simply repeated later.

## 4. The D11 block (READ-ONLY; one PowerShell window; run only after your release)

```powershell
& {
    $ErrorActionPreference = 'Stop'
    Set-Location -LiteralPath 'C:\Users\gosur\Sentinel_EAR'
    $Impl = '1f157ece60dc231979ee00f596b97c7dc17f2cc7'; $Tree = '283626bfb2f04bbd3648a37afb39dcaf36adf388'
    if ((git rev-parse HEAD) -ne $Impl -or (git rev-parse 'HEAD^{tree}') -ne $Tree -or (git status --porcelain)) { throw 'STOP: clean pinned checkout required.' }
    $Dom = Join-Path $env:LOCALAPPDATA 'SentinelEAR'
    foreach ($p in @($Dom, (Join-Path $Dom 'key'), (Join-Path $Dom 'registry'))) { if (-not (Test-Path -LiteralPath $p -PathType Container)) { throw "STOP: C0 domain missing: $p" } }
    Set-Location -LiteralPath '.\harness'
    $script:D11Root = Join-Path $HOME ('EAR-D11-' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $script:D11Root | Out-Null

    # credentials: typed, not echoed, process-only, cleared in finally
    try {
        foreach ($Item in @(@{ N = 'APCA_API_KEY_ID'; P = 'Alpaca PAPER key ID (3000 USD account)' },
                            @{ N = 'APCA_API_SECRET_KEY'; P = 'Alpaca PAPER secret' })) {
            $S = Read-Host $Item.P -AsSecureString; $B = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($S)
            try { [Environment]::SetEnvironmentVariable($Item.N, [Runtime.InteropServices.Marshal]::PtrToStringBSTR($B), 'Process') }
            finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($B); $S.Dispose() }
        }
        & py -3.12 -B -m sl_pt_001i.preflight check --live-read-only --out $script:D11Root
        $Exit = $LASTEXITCODE
    } finally { Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue }
    if ($Exit -eq 3) { throw 'STOP: account binding receipt REFUSED (exit 3). Preserve the folder; report the outcome.' }
    if ($Exit -ne 0) { throw "STOP: pre-flight exited $Exit. Preserve the folder." }

    $Dirs = @(Get-ChildItem -LiteralPath $script:D11Root -Directory -Filter 'check_*')
    if ($Dirs.Count -ne 1) { throw 'STOP: missing or ambiguous D11 folder.' }
    $script:ReportPath = Join-Path $Dirs[0].FullName 'preflight_report.json'
    $Entry = @(Get-Content -LiteralPath (Join-Path $Dirs[0].FullName 'SHA256SUMS.txt') | Where-Object { $_ -match '^[0-9a-f]{64}\s+preflight_report\.json$' })
    if ($Entry.Count -ne 1 -or (Get-FileHash -LiteralPath $script:ReportPath -Algorithm SHA256).Hash.ToLower() -ne ($Entry[0] -split '\s+')[0]) { throw 'STOP: report manifest mismatch.' }
    $script:Report = Get-Content -LiteralPath $script:ReportPath -Raw | ConvertFrom-Json
    $R = $script:Report
    if ($R.verdict -ne 'PREFLIGHT_PASS' -or $R.source -ne 'LIVE_READ_ONLY_PAPER' -or @($R.failed).Count -ne 0) { throw "STOP: verdict $($R.verdict), failed: $(@($R.failed) -join ', ')" }
    if (@($R.checks).Count -ne 14 -or @($R.checks | Where-Object { $_.result -ne 'PASS' }).Count -ne 0) { throw 'STOP: expected exactly 14 PASS checks.' }
    if ($R.post_or_delete_capability -ne 'none (GET-only transport)' -or @($R.requests | Where-Object { $_.method -ne 'GET' }).Count -ne 0) { throw 'STOP: non-GET request recorded.' }
    $Eq = [decimal]$R.data.account.equity
    if ($Eq -lt 2900 -or $Eq -gt 3100) { throw "STOP: equity $Eq is not the 3000 USD paper account." }
    $Want = [math]::Min([decimal]15, $Eq * [decimal]0.03)
    if ([decimal]$R.proposed_policy.fields.daily_loss_stop -ne $Want) { throw 'STOP: R20 is not Option B for this equity.' }
    if (@($R.data.open_orders).Count -ne 0) { throw 'STOP: open orders present.' }
    if ([decimal]$R.data.positions.btc_qty -ne 0) { 'WARNING: BTC position present - D11 passes but Mode A entry will be blocked until flat.' }
    $St = (& py -3.12 -B -m sl_pt_001i.binding status | Out-String)
    if ($St -notmatch 'key present: yes' -or $St -notmatch 'd11 receipts: [1-9]') { throw 'STOP: private receipt not recorded.' }
    "D11 ACCEPTED: digest $($R.proposed_policy.digest)  R20 $($R.proposed_policy.fields.daily_loss_stop)  Mode A size $($R.proposed_policy.mode_a_q_btc) BTC"
    "Private report: $script:ReportPath"
}
```

**`$ReportPath` and `$Report`** stay set in this window for stage D (export) and later.

## 5. Expected output

```
Alpaca PAPER key ID (3000 USD account): ********
Alpaca PAPER secret: ********
PREFLIGHT_PASS  source=LIVE_READ_ONLY_PAPER  folder=C:\Users\...\EAR-D11-<guid>\check_<UTC>_<id>
  account binding receipt: RECORDED (private domain; outcome only)
  PASS account
  PASS account multiplier 1 and shorting off
  PASS asset BTC/USD metadata
  PASS positions identity
  PASS no open orders
  PASS order history listing
  PASS never-used COID returns NOT_FOUND
  PASS FILL activities readable
  PASS keyless BTC/USD latest quote
  PASS quote age <= 15 s
  PASS keyless BTC/USD 1-min bars, pagination explicit
  PASS BTC/USD 1-min bars complete and valid
  PASS Mode A size fits proposed R7/R8
  PASS execution-readiness evidence present
  <64 hex>  preflight_report.json
D11 ACCEPTED: digest <64 hex>  R20 15  Mode A size <q> BTC
Private report: C:\Users\...\preflight_report.json
```

**No other prompt appears.** If you are asked for an account number, you are not on the pin: stop.

## 6. Mandatory stop conditions

Any `STOP` thrown by the block. In words:

- The pin, the tree or a clean tree fails, or the C0 domain is missing.
- The exit code is non-zero. Exit 3 means the receipt was refused: the account differs from a root already bound, or the domain is unreadable.
- The verdict is not `PREFLIGHT_PASS`, the source is not `LIVE_READ_ONLY_PAPER`, or there are not exactly 14 PASS checks.
- A non-GET request was recorded, or `post_or_delete_capability` is not GET-only.
- Equity is outside 2,900–3,100 (the wrong account), R20 is not `min(15, 3% of equity)`, or there are open orders.
- `binding status` does not show a key and at least one receipt.
- **Freshness-only exception:** if the only failures are `quote age <= 15 s` and `execution-readiness evidence present` (missing `fresh_quote`), wait 60 s or more and run the whole block again. It makes a new folder. Make at most **3** attempts. Keep and report every one.

## 7. Private evidence custody

| Item | Custody |
|---|---|
| `EAR-D11-<guid>\check_*\preflight_report.json` and `SHA256SUMS.txt` | **Private.** Never commit, upload or paste them. Keep **all** attempts, including failures. **Do not edit the report.** The private receipt is bound to its exact bytes; any change makes D15 and D13 refuse it. You may move the folder, but then use the new path as `$ReportPath`. |
| `%LOCALAPPDATA%\SentinelEAR\` (key, registry, authority lock) | **Private, never copied, backed up to a shared place, or shown.** `binding status` prints outcomes and the root path only. |
| Keys | Typed at the prompts only. Never in files, scripts, history or screenshots. |
| What may be shared now | The console outcome lines: verdict, receipt **RECORDED/REFUSED**, check names and results, and the `D11 ACCEPTED` line. Publish the digest only through stage D's whitelisted Tier 2 export, if you approve it. |
| Never shared | Account number or id, cash or positions detail, request ids, the binding key or commitment, the raw report. |

## 8. After D11 (each its own gate; none authorized here)

| Stage | Action |
|---|---|
| D | Whitelisted export (Tier 2 if you approve publishing policy fields), for Codex's independent digest reconstruction (`FOUNDER_COMMANDS.md` stage D) |
| E | Your D2 adoption, only after Codex's recompute matches |
| F | D15 read-only smoke, same `$ReportPath`, within 24 h |
| G | D13 attended round trip, separate written release, within 24 h |
