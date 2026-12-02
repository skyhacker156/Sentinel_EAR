# EAR-0025 · Founder PowerShell Package (Claude, prepared for Codex verification)

**Activation: NONE.** Use only after Codex publishes **READY FOR FOUNDER PREFLIGHT** for the pin below. Until then, only **A** and **B** are runnable.

**Pin:** implementation `1f157ece60dc231979ee00f596b97c7dc17f2cc7`, tree `283626bfb2f04bbd3648a37afb39dcaf36adf388`, branch `claude/ear-0025-bounded-closure`.

**Rules:**
- One PowerShell window, one stage at a time.
- Raw reports, journals and the private domain (`%LOCALAPPDATA%\SentinelEAR`) never enter Git.
- **G is the only order-capable stage.** It is documented here and **not authorized**. Never script it together with any other stage.

| Stage | Kind | Prior authorization |
|---|---|---|
| A, B | offline | none |
| C0 | offline (local ACL) | none |
| C | **read-only broker** | D11 release, after Codex READY |
| D | offline + GitHub | none beyond C |
| E | offline | D2 is your explicit adoption |
| F | **read-only broker** | D15 release |
| G | **ORDER-CAPABLE** | D13 release (separate, written) |
| H | offline + GitHub | none beyond G |

## A. Fetch and verify the exact candidate (offline after fetch; GitHub only)

```powershell
Set-Location -LiteralPath 'C:\Users\gosur\Sentinel_EAR' -ErrorAction Stop
$Repo = (Get-Location).Path; $Impl = '1f157ece60dc231979ee00f596b97c7dc17f2cc7'
if (git status --porcelain) { throw 'STOP: use a clean checkout.' }
git fetch --no-tags origin refs/heads/claude/ear-0025-bounded-closure
if ($LASTEXITCODE -ne 0) { throw 'STOP: fetch failed.' }
git switch --detach $Impl
if ((git rev-parse HEAD) -ne $Impl) { throw 'STOP: commit pin mismatch.' }
if ((git rev-parse 'HEAD^{tree}') -ne '283626bfb2f04bbd3648a37afb39dcaf36adf388') { throw 'STOP: tree pin mismatch.' }
"A OK $Impl"
```

**Expected:** `A OK 1f157ece…`. **Stop on** any `STOP`.

## B. Offline regression and targeted closure validation

```powershell
Set-Location -LiteralPath (Join-Path $Repo 'harness') -ErrorAction Stop
py -3.12 -B -I -m unittest discover -s tests_i      # expect: Ran 354 tests ... OK
if ($LASTEXITCODE -ne 0) { throw 'STOP: intraday suite failed.' }
py -3.12 -B -I -m unittest discover -s tests        # expect: Ran 214 tests ... OK
if ($LASTEXITCODE -ne 0) { throw 'STOP: frozen suite failed.' }
$T = (py -3.12 -B -I -m unittest discover -s tests_i -p "test_ear0025*" 2>&1 | Out-String)
if ($T -notmatch 'Ran 25 tests' -or $T -match 'FAILED \(') { $T; throw 'STOP: targeted EAR-0025 tests did not report Ran 25 without FAILED.' }   # PS 5.1 may decorate stderr lines; these two tests survive that
'targeted EAR-0025: 25/25'
```

**Expected:** `Ran 354 … OK`, `Ran 214 … OK`, `targeted EAR-0025: 25/25`.

**Correction (EAR-0025-FR):**
- The earlier line counted `... ok` lines and stated **24**. The file has **25** tests (`CX01` 4, `CX02` 10, `CX03` 4, `CX05` 5, `R20` 2).
- One test's `ok` is printed after a `ResourceWarning` from its own fixture, so a line count misses it.
- The check now reads unittest's own summary: `Ran 25 tests` and no `FAILED (`.

**Nonfatal `ResourceWarning`s** come from unclosed files in test fixtures; they are not product behaviour (P2 test hygiene, unchanged to keep the pin).

**Stop on** any FAIL, ERROR or a different count.

**Founder record (2026-12-01, Windows PowerShell 5.1 / Python 3.12):** A PASS; 354/354; 214/214; targeted 25/25; B PASS. This is author-written tests run by the Founder. It is **not** independent adversarial closure (see `FOUNDER_EXECUTION_RECORD.md`).

## C0. One-time protection of the private domain (offline)

> **Superseded (OFC-003):** use Codex's corrected C0 (`FOUNDER_C0_VERIFIED.md` @ `0b67cfef`), which also pre-creates `key\` and `registry\`. The Founder reported `OFC-002 operational C0 PASS`. For D11, use the self-contained block in `OFC-003_D11_FOUNDER_COMMANDS.md`.

```powershell
$Dom = Join-Path $env:LOCALAPPDATA 'SentinelEAR'
New-Item -ItemType Directory -Force -Path $Dom | Out-Null
icacls $Dom /inheritance:r /grant:r "${env:USERDOMAIN}\${env:USERNAME}:(OI)(CI)F"
if ($LASTEXITCODE -ne 0) { throw 'STOP: icacls failed.' }
icacls $Dom                                          # expect: only your user, (OI)(CI)(F)
```

**Expected:** `processed file: C:\Users\<you>\AppData\Local\SentinelEAR`, then `Successfully processed 1 files; Failed processing 0 files`. The listing shows one line, `<DOMAIN>\<you>:(OI)(CI)(F)`.

**Prerequisites:**
- Your Windows user, the same one that will run C to H.
- No other tool needs access to that folder.
- Run it before the first C, because C creates the key inside it, and the `(OI)(CI)` entry is inherited by the `key\` and `registry\` folders created later.

**Effect:** removes inherited SYSTEM and Administrators entries; only your user keeps access. The key is still **not encrypted at rest** (see `FOUNDER_DECISIONS_ADOPTED.md`).

**Stop if:** any other principal is listed.

## Credential helper (Codex's, unchanged)

Defining it contacts nothing. It clears the keys on exit.

```powershell
function Invoke-EarPaperCommand ([string[]]$ChildArguments) {
    try {
        foreach ($Item in @(@{ Name = 'APCA_API_KEY_ID'; Prompt = 'Authorized Alpaca PAPER key ID' },
                            @{ Name = 'APCA_API_SECRET_KEY'; Prompt = 'Authorized Alpaca PAPER secret' })) {
            $Secure = Read-Host $Item.Prompt -AsSecureString
            $Ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($Secure)
            try { [Environment]::SetEnvironmentVariable($Item.Name, [Runtime.InteropServices.Marshal]::PtrToStringBSTR($Ptr), 'Process') }
            finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($Ptr); $Secure.Dispose() }
        }
        & py -3.12 @ChildArguments
        if ($LASTEXITCODE -ne 0) { throw "EAR command exited $LASTEXITCODE. Preserve its artifacts." }
    } finally { Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue }
}
```

## C. D11 read-only paper pre-flight (READ-ONLY; D11 release)

**Prerequisites, all required:**
1. Codex has published READY FOR FOUNDER PREFLIGHT for `1f157ec`.
2. A and B passed on this pin.
3. C0 is done.
4. Your D11 release.
5. The **$3,000 paper account's** keys only. The first smoke binds the root to the account of the report it uses; a report from another account can never be used with that root.
6. This same Windows user and machine for C through H, because the receipt and key live only in this machine's `%LOCALAPPDATA%\SentinelEAR`.
7. No Sentinel process running.
8. The account flat, with no open orders. Open orders fail the pre-flight. A BTC position passes it but blocks the Mode A entry.
9. Clock synchronised (Windows time service). Quote age and the 24 h report limit use it.

**The 24 h window:** `mode_a` refuses a report older than 24 h, so F and G must complete within 24 h of the accepted C.

```powershell
Set-Location -LiteralPath (Join-Path $Repo 'harness') -ErrorAction Stop
$D11Root = Join-Path $HOME ('EAR-D11-' + [guid]::NewGuid()); New-Item -ItemType Directory -Path $D11Root | Out-Null
Invoke-EarPaperCommand @('-B','-m','sl_pt_001i.preflight','check','--live-read-only','--out',$D11Root)
$ReportPath = Join-Path (@(Get-ChildItem -LiteralPath $D11Root -Directory -Filter 'check_*'))[0].FullName 'preflight_report.json'
$Report = Get-Content -LiteralPath $ReportPath -Raw | ConvertFrom-Json
if ($Report.verdict -ne 'PREFLIGHT_PASS' -or $Report.source -ne 'LIVE_READ_ONLY_PAPER' -or $Report.failed) { throw 'STOP: D11 failed; preserve it.' }
if ($Report.proposed_policy.fields.daily_loss_stop -ne '15') { "R20 is $($Report.proposed_policy.fields.daily_loss_stop): check equity before D2" }
py -3.12 -B -m sl_pt_001i.binding status            # expect: key present: yes; d11 receipts: >= 1; registered root: none
```

**Expected console, in this order:**

```
PREFLIGHT_PASS  source=LIVE_READ_ONLY_PAPER  folder=...\EAR-D11-...\check_<UTC>_<id>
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
```

**What else to check:**
- No prompt appears: the account number is no longer typed.
- `binding status` then shows `key present: yes; registered root: none; d11 receipts: 1` (more after retries).
- If the receipt is refused, the process exits with code 3 **before** printing the check lines, and the helper throws. The report stays in the folder for review.

**Freshness-only failure:** if only `quote age <= 15 s` and the readiness check (`fresh_quote`) fail, wait 60 s or more and repeat in a **new** `$D11Root`. Make at most 3 attempts and keep all of them.

**Stop on:** any other failure, or `receipt: REFUSED` (exit code 3).

## D. Private preservation and approved sanitized export (offline + GitHub)

The full report stays in `$D11Root`. The export uses the whitelist from EAR-0024 stage D:
- **Tier 1 by default:** pins, verdict, source, and check results.
- **Tier 2 only after you type `PUBLISH-POLICY-FIELDS`:** the policy digest and fields, and the asset metadata, for Codex's digest recompute.
- **Never:** identifiers, the binding values, cash or positions.

```powershell
Set-Location -LiteralPath $Repo
$Dir = Split-Path $ReportPath
$Entry = @(Get-Content -LiteralPath (Join-Path $Dir 'SHA256SUMS.txt') | Where-Object { $_ -match '^[0-9a-f]{64}\s+preflight_report\.json$' })
if ($Entry.Count -ne 1 -or (Get-FileHash -LiteralPath $ReportPath -Algorithm SHA256).Hash.ToLower() -ne ($Entry[0] -split '\s+')[0]) { throw 'STOP: manifest mismatch.' }
$Out = [ordered]@{ dispatch='EAR-0025'; stage='D11'; implementation=$Impl; observed_utc=$Report.observed_utc; verdict=$Report.verdict
    source=$Report.source; report_manifest_verified=$true; account_binding_receipt='RECORDED'
    checks=@($Report.checks | ForEach-Object { [ordered]@{ check=$_.check; result=$_.result } }) }
if ((Read-Host 'Type PUBLISH-POLICY-FIELDS for Tier 2, or press Enter') -ceq 'PUBLISH-POLICY-FIELDS') {
    $Out.tier = 2; $Out.policy = [ordered]@{ digest=$Report.proposed_policy.digest; fields=$Report.proposed_policy.fields; mode_a_q_btc=$Report.proposed_policy.mode_a_q_btc }
    $Out.asset = $Report.data.asset } else { $Out.tier = 1 }
$Ev = 'experiments\sl-pt-001\state_collector\EAR-0025\founder_evidence'; New-Item -ItemType Directory -Force -Path $Ev | Out-Null
$File = Join-Path (Resolve-Path $Ev).Path 'D11_EXPORT.json'
[IO.File]::WriteAllText($File, ($Out | ConvertTo-Json -Depth 8), (New-Object Text.UTF8Encoding $false))
if (Select-String -LiteralPath $File -Pattern 'APCA|secret|account_number|commitment|"cash"|"btc_qty"|"id"\s*:') { Remove-Item $File; throw 'STOP: non-whitelisted field.' }
$Acct = Read-Host 'Paper account number (local check only)'
if (Select-String -LiteralPath $File -SimpleMatch -Pattern $Acct) { Remove-Variable Acct; Remove-Item $File; throw 'STOP: identifier found.' }
Remove-Variable Acct
Get-Content $File                                    # review before publishing
"{0}  D11_EXPORT.json" -f (Get-FileHash -Algorithm SHA256 $File).Hash.ToLower() | Set-Content -Encoding ascii (Join-Path $Ev 'D11_SHA256SUMS.txt')
git switch -c founder/ear-0025-d11-evidence; git add $Ev
git commit -m "SL-PT-001 EAR-0025: Founder D11 whitelisted export (tier $($Out.tier)). Activation: NONE"
git push -u origin founder/ear-0025-d11-evidence; git log -1 --format=%H
git switch --detach $Impl
```

**Stop on:** any `STOP`. Nothing is pushed in that case.

## E. Independent digest verification and D2 adoption (offline)

**Requires:** Codex's published recompute of the Tier 2 export.

```powershell
$Digest = py -3.12 -I -c "import hashlib,json,sys; p=json.load(open(sys.argv[1],encoding='utf-8'))['proposed_policy']; f={k:str(v) for k,v in p['fields'].items()}; print(hashlib.sha256(json.dumps(f,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest())" $ReportPath
if ($Digest -ne $Report.proposed_policy.digest) { throw 'STOP: digest mismatch.' }
"D2 candidate digest $Digest   R20 $($Report.proposed_policy.fields.daily_loss_stop) (Option B)   compare with Codex's recompute, then sign your D2 record"
```

**Stop if:** the digest differs from Codex's, or R20 is not `min(15, 3% of equity)` for the reported equity.

**D2 is your written act** (template: EAR-0024 stage E). This stage adopts nothing.

## F. D15 read-only smoke (READ-ONLY; D15 release; same day as C)

```powershell
Set-Location -LiteralPath (Join-Path $Repo 'harness') -ErrorAction Stop
$StateRoot = Join-Path $HOME 'sentinel_paper_3000'
$Adopted = Read-Host 'Exact adopted D2 digest'
if ($Adopted -ne $Report.proposed_policy.digest) { throw 'STOP: D2 mismatch.' }
Invoke-EarPaperCommand @('-B','-m','sl_pt_001i.mode_a','smoke','--preflight-report',$ReportPath,'--adopt-policy-digest',$Adopted,'--journal-dir',$StateRoot,'--live')
py -3.12 -B -m sl_pt_001i.binding status            # expect: registered root: ...\sentinel_paper_3000; authority held: no
```

**Expected:**
- `SIGNAL: NONE — OPERATIONAL TEST`, your digest, and the R7 and R8 caps on screen;
- `SMOKE_DECLINED`;
- `orders_sent: 0`.

**The first use registers the root.**

The smoke prompts `smoke test: this proposal will be DECLINED whatever you type >`. Press Enter: any text is declined.

Use the **same `$ReportPath`** in F and G. The receipt belongs to that exact report file.

**Stop on:** any `refused:`, any Alpaca order activity, or "another paper state root is registered".

## G. D13 attended paper round trip: ORDER-CAPABLE, DOCUMENTED, NOT AUTHORIZED

**Requires:** a separate written D13 release after F is reviewed and after Codex READY.

```powershell
# ORDER-CAPABLE. NOT AUTHORIZED BY EAR-0025. Run alone, after a written D13 release, same day as C.
Invoke-EarPaperCommand @('-B','-m','sl_pt_001i.mode_a','run','--preflight-report',$ReportPath,'--adopt-policy-digest',$Adopted,'--journal-dir',$StateRoot,'--live','--paper-orders-authorized')
```

**During the run:**
- Each leg prompts `approve BUY? >` or `approve EXIT? >`. Type exactly the `APPROVE <12 hex>` shown in `[CONTROLS]`.
- Approve the BUY, then **each** EXIT separately, within the same clock minute as its proposal.
- A decline is final.
- If interrupted, re-run the same command: it recovers by COID **without resending**, or it refuses.

**Expected milestone:** `ROUND_TRIP_COMPLETED`.

**Stop and report on:** HALT, AMBIGUOUS, `FILLS_UNVERIFIED`, `ROUND_TRIP_EXECUTED_UNRECONCILED`, `ROUND_TRIP_INCOMPLETE` or `ENTRY_UNRESOLVED`.

**After this round trip there is no further entry authority.**

## H. Final reconciliation and independent evidence reconstruction (offline + GitHub)

```powershell
Set-Location -LiteralPath $Repo
$Run = @(Get-ChildItem -LiteralPath $StateRoot -Directory -Filter 'mode_a_run_*' | Sort-Object Name)[-1].FullName
$Res = Get-Content (Join-Path $Run 'run_result.json') -Raw | ConvertFrom-Json
"milestone $($Res.milestone)   reconciliation failures: $(@($Res.closure.reconciliation_failures).Count)   operationally closed: $($Res.closure.operationally_closed)"
$Tool = Join-Path ([IO.Path]::GetTempPath()) 'export_round_trip_evidence.py'
cmd /c "git show origin/claude/ear-0025-bounded-closure:experiments/sl-pt-001/state_collector/EAR-0025/export_round_trip_evidence.py > `"$Tool`""
$Ev = 'experiments\sl-pt-001\state_collector\EAR-0025\founder_evidence'; New-Item -ItemType Directory -Force -Path $Ev | Out-Null
py -3.12 -I $Tool (Join-Path $Run 'journal_snapshot.jsonl') (Join-Path $Run 'run_result.json') (Join-Path $Ev 'D13_ROUND_TRIP_EXPORT.json')   # add --tier2 only if you approve balances
$Acct = Read-Host 'Paper account number (local check only)'
if (Select-String -LiteralPath (Join-Path $Ev 'D13_ROUND_TRIP_EXPORT.json') -SimpleMatch -Pattern $Acct) { Remove-Variable Acct; throw 'STOP: identifier found.' }
Remove-Variable Acct
```

**Then:** commit and push to `founder/ear-0025-d13-evidence`, as in D.

**Codex reconstructs** the round trip from that export:
- the event sequence;
- one POST per approved leg;
- fills against orders;
- coverage at L-3;
- the milestone.

**Expected:** `milestone ROUND_TRIP_COMPLETED`, `reconciliation failures: 0`, `operationally closed: yes`. The exporter refuses a journal whose hash chain is broken.
