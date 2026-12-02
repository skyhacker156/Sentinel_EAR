# EAR-0024 · Founder PowerShell Package (Claude; adopts Codex's credential helper and stricter export defaults)

**Activation: NONE.** The current waypoint is **A and B**. Stages C–G each need their own release.

**Rules:**
- Run one stage at a time, in one PowerShell window.
- Raw reports, journals, state roots and the account number never enter Git.
- **G is the only order-capable stage. Never script it together with any other stage.**

**Pins:**
- Corrected implementation `5b36b845f95f4130dc9e0bcea7f4fa007982326d`, tree `adaf53992bbe8339be6e1b3056a007c983f3bd59`, branch `claude/ear-0024-closure`.
- Do not run C or later until Codex has published its closure review of this pin.

---

## A. Synchronize and verify

| | |
|---|---|
| Directory | Your `Sentinel_EAR` checkout |
| Preconditions | Clean tree |
| Network | GitHub only |
| Credentials | None |
| Broker can change | No |
| Produces | Nothing |

```powershell
Set-Location -LiteralPath 'C:\Users\gosur\Sentinel_EAR' -ErrorAction Stop
$Repo = (Get-Location).Path
$Impl = '5b36b845f95f4130dc9e0bcea7f4fa007982326d'
if (git status --porcelain) { throw 'Use a clean checkout.' }
git fetch --no-tags origin refs/heads/claude/ear-0024-closure
if ($LASTEXITCODE -ne 0) { throw 'Fetch failed.' }
git switch --detach $Impl
if ((git rev-parse HEAD) -ne $Impl) { throw 'Checkout pin mismatch.' }
if ((git rev-parse 'HEAD^{tree}') -ne 'adaf53992bbe8339be6e1b3056a007c983f3bd59') { throw 'Tree pin mismatch.' }
"Implementation $Impl OK"
```

**Stop if:** any `throw`.

## B. Offline tests

| | |
|---|---|
| Directory | `harness` |
| Preconditions | A passed; Python 3.12 |
| Network | None |
| Credentials | None |
| Broker can change | No |
| Produces | Console output only |

```powershell
Set-Location -LiteralPath (Join-Path $Repo 'harness') -ErrorAction Stop
py -3.12 -B -I -m unittest discover -s tests_i     # expect: Ran 328 tests ... OK
if ($LASTEXITCODE -ne 0) { throw 'Intraday suite failed.' }
py -3.12 -B -I -m unittest discover -s tests       # expect: Ran 214 tests ... OK
if ($LASTEXITCODE -ne 0) { throw 'Frozen suite failed.' }
```

**Stop if:** any failure, or a different count.

## B2. Only if you adopt R20 option (b), $15 ceiling, and only before C

| | |
|---|---|
| Directory | Repository root |
| Network | None |
| Credentials | None |
| Broker can change | No |
| Produces | A local uncommitted change. Keep it, or commit it to your own branch. Codex must review the resulting tree. |

```powershell
Set-Location -LiteralPath $Repo
$P = 'origin/claude/ear-0024-closure:experiments/sl-pt-001/state_collector/EAR-0024/R20_OPTION_B_min15.patch'
cmd /c "git show $P | git apply --check"           # cmd pipes bytes unchanged (PowerShell 5.1 would re-encode)
if ($LASTEXITCODE -ne 0) { throw 'Patch does not apply.' }
cmd /c "git show $P | git apply"
Set-Location harness
py -3.12 -B -I -m unittest discover -s tests_i     # expect: Ran 329 tests ... OK
```

## Credential helper (Codex's, adopted unchanged)

Defining it contacts nothing. It clears the keys on exit.

```powershell
function Invoke-EarPaperCommand ([string[]]$ChildArguments) {
    try {
        foreach ($Item in @(
            @{ Name = 'APCA_API_KEY_ID'; Prompt = 'Authorized Alpaca PAPER key ID' },
            @{ Name = 'APCA_API_SECRET_KEY'; Prompt = 'Authorized Alpaca PAPER secret' }
        )) {
            $Secure = Read-Host $Item.Prompt -AsSecureString
            $Ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($Secure)
            try {
                [Environment]::SetEnvironmentVariable($Item.Name,
                    [Runtime.InteropServices.Marshal]::PtrToStringBSTR($Ptr), 'Process')
            } finally {
                [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($Ptr)
                $Secure.Dispose()
            }
        }
        & py -3.12 @ChildArguments
        if ($LASTEXITCODE -ne 0) { throw "EAR command exited $LASTEXITCODE. Preserve its artifacts." }
    } finally {
        Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue
    }
}
```

## C. D11 read-only pre-flight (separate release)

| | |
|---|---|
| Directory | `harness` |
| Preconditions | A and B passed (and B2 if chosen); R20 decided; Codex closure published; $3,000 paper account keys |
| Network | GET to `paper-api.alpaca.markets` and `data.alpaca.markets` only |
| Credentials | Paper keys via the helper. The account number is typed at the Python prompt and compared in memory. |
| Broker can change | **No** |
| Produces | A private `check_*\preflight_report.json` and `SHA256SUMS.txt` under a new folder outside the repository |

```powershell
Set-Location -LiteralPath (Join-Path $Repo 'harness') -ErrorAction Stop
$D11Root = Join-Path $HOME ('EAR-D11-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $D11Root -ErrorAction Stop | Out-Null
Invoke-EarPaperCommand @('-B','-m','sl_pt_001i.preflight','check','--live-read-only','--out',$D11Root)
$D11 = @(Get-ChildItem -LiteralPath $D11Root -Directory -Filter 'check_*')
if ($D11.Count -ne 1) { throw 'Missing or ambiguous D11 evidence directory.' }
$ReportPath = Join-Path $D11[0].FullName 'preflight_report.json'
$Report = Get-Content -LiteralPath $ReportPath -Raw | ConvertFrom-Json -ErrorAction Stop
if ($Report.verdict -ne 'PREFLIGHT_PASS' -or $Report.source -ne 'LIVE_READ_ONLY_PAPER' -or $Report.failed) { throw 'D11 failed: preserve and stop.' }
if ($Report.data.execution_readiness.operator_account_attested -ne $true) { throw 'Attestation missing.' }
"D11 PASS"
```

**Expected:** `PREFLIGHT_PASS`. All 15 checks pass (14 + attestation), including `operator account attestation matches the broker account`.

**Freshness-only failure:** the only failures are `quote age <= 15 s` and the readiness check missing `fresh_quote`. Wait 60 s or more and repeat, in a **new** `$D11Root`. Make at most 3 attempts and keep them all.

**Stop on any other failure.**

## D. Evidence verification and whitelisted export

| | |
|---|---|
| Directory | Repository root |
| Preconditions | C PASS |
| Network | GitHub push only |
| Credentials | Git only. The account number is typed for a local check and never saved. |
| Broker can change | No |
| Produces | `experiments\sl-pt-001\state_collector\EAR-0024\founder_evidence\D11_EXPORT.json` and `D11_SHA256SUMS.txt`, on branch `founder/ear-0024-d11-evidence` |

**What is exported:**
- **Tier 1, always:** pins, verdict, source, check names and results, and that the manifest was verified.
- **Tier 2, only if you type `PUBLISH-POLICY-FIELDS`:** the policy digest, the policy fields and the asset metadata. Codex needs these to recompute the digest independently. They reveal the simulated paper equity.
- **Never:** cash, positions, raw hashes, order or venue ids, or any identifier.

```powershell
Set-Location -LiteralPath $Repo
$Dir = Split-Path $ReportPath
$Entry = @(Get-Content -LiteralPath (Join-Path $Dir 'SHA256SUMS.txt') | Where-Object { $_ -match '^[0-9a-f]{64}\s+preflight_report\.json$' })
if ($Entry.Count -ne 1) { throw 'Missing or ambiguous manifest entry.' }
if ((Get-FileHash -LiteralPath $ReportPath -Algorithm SHA256).Hash.ToLower() -ne ($Entry[0] -split '\s+')[0]) { throw 'Report manifest mismatch.' }
$Out = [ordered]@{
    dispatch = 'EAR-0024'; stage = 'D11'; implementation = $Impl; observed_utc = $Report.observed_utc
    verdict = $Report.verdict; source = $Report.source; report_manifest_verified = $true
    checks = @($Report.checks | ForEach-Object { [ordered]@{ check = $_.check; result = $_.result } })
}
if ((Read-Host 'Type PUBLISH-POLICY-FIELDS to include Tier 2, or press Enter') -ceq 'PUBLISH-POLICY-FIELDS') {
    $Out.tier = 2
    $Out.policy = [ordered]@{ digest = $Report.proposed_policy.digest; fields = $Report.proposed_policy.fields
                              mode_a_q_btc = $Report.proposed_policy.mode_a_q_btc }
    $Out.asset = $Report.data.asset
} else { $Out.tier = 1 }
$Ev = 'experiments\sl-pt-001\state_collector\EAR-0024\founder_evidence'
New-Item -ItemType Directory -Force -Path $Ev | Out-Null
$File = Join-Path (Resolve-Path $Ev).Path 'D11_EXPORT.json'
[IO.File]::WriteAllText($File, ($Out | ConvertTo-Json -Depth 8), (New-Object Text.UTF8Encoding $false))
$Acct = Read-Host 'Paper account number (local check only)'
if (Select-String -LiteralPath $File -SimpleMatch -Pattern $Acct) { Remove-Variable Acct; Remove-Item $File; throw 'STOP: identifier found.' }
Remove-Variable Acct
if (Select-String -LiteralPath $File -Pattern 'APCA|secret|account_number|"cash"|"btc_qty"|"id"\s*:') { Remove-Item $File; throw 'STOP: non-whitelisted field.' }
if ($Out.tier -eq 2) {
    py -3.12 -I -c "import json,hashlib,sys; p=json.load(open(sys.argv[1],encoding='utf-8'))['policy']; f={k:str(v) for k,v in p['fields'].items()}; print('digest recomputed:', hashlib.sha256(json.dumps(f,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==p['digest'])" $File
}
Get-Content $File                                   # review before publishing
"{0}  D11_EXPORT.json" -f (Get-FileHash -Algorithm SHA256 $File).Hash.ToLower() | Set-Content -Encoding ascii (Join-Path $Ev 'D11_SHA256SUMS.txt')
git switch -c founder/ear-0024-d11-evidence
git add $Ev
git commit -m "SL-PT-001 EAR-0024: Founder D11 whitelisted export (tier $($Out.tier)); no identifiers. Activation: NONE"
git push -u origin founder/ear-0024-d11-evidence
git log -1 --format=%H
```

**Expected:** at Tier 2, `digest recomputed: True`; then a pushed branch.

**Stop if:** any `STOP`. Nothing is pushed in that case.

## E. D2 adoption record (draft; adoption is your explicit act)

| | |
|---|---|
| Directory | Any |
| Preconditions | D published; R20 decided; **Codex's** independent digest recompute published |
| Network | None |
| Credentials | None |
| Broker can change | No |
| Produces | A private draft, `$D11Root\D2_PRIVATE_DRAFT.txt` |

```powershell
$Digest = py -3.12 -I -c "import hashlib,json,sys; p=json.load(open(sys.argv[1],encoding='utf-8'))['proposed_policy']; f={k:str(v) for k,v in p['fields'].items()}; print(hashlib.sha256(json.dumps(f,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest())" $ReportPath
if ($Digest -ne $Report.proposed_policy.digest) { throw 'Policy digest mismatch.' }
$F = $Report.proposed_policy.fields
@"
SL-PT-001 D2 DRAFT - not adopted until signed
Implementation $Impl   Policy digest $Digest
R7 $($F.max_buy_reservation)  R8 $($F.max_btc_notional)  R12 $($F.equity_buy_gate)  R20 $($F.daily_loss_stop)
Asset min $($F.min_order_size)  qty step $($F.qty_increment)  price step $($F.price_increment)  Mode A size $($Report.proposed_policy.mode_a_q_btc)
R20 option: <(a) 3% of equity | (b) min(USD 15, 3%)>   Codex recompute: <commit>   Amendment A (HMAC binding): <not adopted | adopted>
Also adopted: D16, D18 (D8 strict flat). F03 option A. No order is authorized. D15 and D13 separate. Activation: NONE.
Founder: <SIGN>  Date: <DATE>
"@ | Set-Content -LiteralPath (Join-Path $D11Root 'D2_PRIVATE_DRAFT.txt') -Encoding UTF8
```

## F. D15 read-only smoke (separate release)

| | |
|---|---|
| Directory | `harness` |
| Preconditions | D2 signed; same day as C; D15 authorization |
| Network | Paper GETs and keyless data |
| Credentials | Paper keys via the helper; account number typed at the prompt |
| Broker can change | **No**. The process has a GET-only broker view, and the proposal is declined whatever is typed. |
| Produces | The registered state root `$HOME\sentinel_paper_3000` (first use registers it), with `sl_pt_001i_state_paper\journal.jsonl`, and a `mode_a_smoke_*` folder |

```powershell
Set-Location -LiteralPath (Join-Path $Repo 'harness') -ErrorAction Stop
$StateRoot = Join-Path $HOME 'sentinel_paper_3000'
$Adopted = Read-Host 'Exact adopted D2 digest'
if ($Adopted -ne $Report.proposed_policy.digest) { throw 'D2 mismatch.' }
Invoke-EarPaperCommand @('-B','-m','sl_pt_001i.mode_a','smoke','--preflight-report',$ReportPath,'--adopt-policy-digest',$Adopted,'--journal-dir',$StateRoot,'--live')
```

**Expected:**
- a screen showing `SIGNAL: NONE — OPERATIONAL TEST`, your digest, and the R7 and R8 caps;
- a last line `SMOKE_DECLINED`;
- `orders_sent: 0`.

**Stop if:** any `refused:`, any Alpaca order activity, or a registry message naming another root.

## G. D13 attended execution: documented, NOT AUTHORIZED

| | |
|---|---|
| Directory | `harness` |
| Preconditions | Codex closure accepted; D15 reviewed; **separate written D13 release** |
| Network | Paper API (POSTs possible) and keyless data |
| Credentials | Paper keys via the helper; account number typed |
| Broker can change | **YES**: one BUY and EXIT attempts, each only after your typed `APPROVE <12 hex>` |
| Produces | The same state root, plus a `mode_a_run_*` folder |

```powershell
# ORDER-CAPABLE. Not authorized by EAR-0024. Run alone, after a written D13 release.
Invoke-EarPaperCommand @('-B','-m','sl_pt_001i.mode_a','run','--preflight-report',$ReportPath,'--adopt-policy-digest',$Adopted,'--journal-dir',$StateRoot,'--live','--paper-orders-authorized')
```

**During the run:**
- Approve within the same clock minute.
- Only the newest token is valid. A decline is final, and a refusal leads to a new proposal.
- Each EXIT is approved separately.
- If interrupted, re-run the same command: it recovers by querying the order by COID and **never resends**, or it refuses.
- An unresolved order is recorded with `record_incident_disposition` only. Its reservation stays held. There is no `release_absent`.

**Stop and report if:** HALT, AMBIGUOUS, `FILLS_UNVERIFIED`, `ROUND_TRIP_EXECUTED_UNRECONCILED`, `ROUND_TRIP_INCOMPLETE` or `ENTRY_UNRESOLVED`.
