# EAR-0023 · Founder PowerShell Package (prepared by Claude)

**Activation: NONE.**

**Rules for every stage:**
- Use one PowerShell window, so variables carry from stage to stage.
- Credentials are typed, never echoed, never saved, and removed after each use.
- **Stages A–F never send an order.** Stage G is the only order-capable stage. It is documented here and **not authorized**.
- Never paste stage G into the same script as any other stage.
- Never commit the full pre-flight report, any key, or the account number. Only the stage D excerpt is published.

Expected commits:
- EAR-0022 implementation `9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65`, tree `63931f9554fba5b333abe5e2243255cb4a932b26`
- EAR-0021 `707f17f98abd2147011f9724cc56f81324f8e97f`
- baseline `49b9715fde2775fcf2ef51d81892c44a04d0056a`

---

## A. Repository synchronization and verification

| Item | Value |
|---|---|
| Directory | `C:\Users\gosur\Sentinel_EAR` |
| Preconditions | Clean working tree |
| Network | Yes, GitHub only |
| Credentials | None (Alpaca); your usual git login |
| Broker state can change | **No** |
| Files produced | None |

```powershell
Set-Location C:\Users\gosur\Sentinel_EAR
git status --short                                         # expect: no output
git fetch origin
git switch --detach origin/claude/ear-0023-state-collector
git log --format="%H %s" -5                                # expect, top down: EAR-0023 state collector, EAR-0022 return (8b737dc0...),
                                                           #   9b2b5a4f... EAR-0022, 707f17f9... EAR-0021, 49b9715f... EAR-0020
git rev-parse "9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65^{tree}"   # expect: 63931f9554fba5b333abe5e2243255cb4a932b26
git diff --stat 9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65 HEAD -- harness   # expect: no output (no code after EAR-0022)
foreach ($s in 'harness\SHA256SUMS_EAR0022.txt', 'experiments\sl-pt-001\state_collector\EAR-0023\SHA256SUMS.txt') {
    $base = if ($s -like 'experiments*') { Split-Path $s } else { '.' }
    Get-Content $s | ForEach-Object {
        $h, $f = $_ -split '\s+', 2; $p = Join-Path $base $f.Trim()
        if ((Get-FileHash -Algorithm SHA256 $p).Hash.ToLower() -eq $h) { "OK    $p" } else { "FAIL  $p" }
    }
}                                                          # expect: every line OK
```

**Stop if** any of these happens:
- the working tree is not clean;
- a commit id or the tree differs;
- `git diff` on `harness` shows output;
- any `FAIL` line.

---

## B. Local test execution

| Item | Value |
|---|---|
| Directory | `C:\Users\gosur\Sentinel_EAR\harness` |
| Preconditions | Stage A passed; Python 3.12 (`py -3.12`) |
| Network | **No** |
| Credentials | None |
| Broker state can change | **No** |
| Files produced | None (optional mutation run writes to the console only) |

```powershell
Set-Location C:\Users\gosur\Sentinel_EAR\harness
py -3.12 -B -I -m unittest discover -s tests_i             # expect last lines: "Ran 307 tests" ... "OK"
py -3.12 -B -I -m unittest discover -s tests               # expect: "Ran 214 tests" ... "OK"
# optional, about 25 min:
# py -3.12 -B tests_i\mutate_i5.py (Get-Location).Path     # expect: "SUMMARY   125/126 detected ..."; only MISSED = "I8R window filter removed"
```

**Stop if:** any FAIL or ERROR, or a different test count.

---

## C. Read-only D11 pre-flight

**Before this stage:** make the R20 decision ($90 or $15). The digest embeds R20. If you choose $15, wait for EAR-0023, then return to stage A.

| Item | Value |
|---|---|
| Directory | `C:\Users\gosur\Sentinel_EAR\harness` |
| Preconditions | Stages A and B passed; keys for the **$3,000 paper** account |
| Network | **Yes**: GET requests to `paper-api.alpaca.markets` and `data.alpaca.markets` only (the live host is refused in code) |
| Credentials | **Yes**: paper key and secret, typed |
| Broker state can change | **No** (GET only; no order, cancel or account change is possible from this process) |
| Files produced | `$HOME\sentinel_preflight\check_<UTC>_<id>\preflight_report.json` and `SHA256SUMS.txt`, **outside** the repository |

```powershell
Set-Location C:\Users\gosur\Sentinel_EAR\harness
$out = "$HOME\sentinel_preflight"; New-Item -ItemType Directory -Force -Path $out | Out-Null
$env:APCA_API_KEY_ID = Read-Host 'Alpaca PAPER key id (the 3000 USD account)'
$s = Read-Host 'Alpaca PAPER secret' -AsSecureString
$b = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($s)
$env:APCA_API_SECRET_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($b)
[Runtime.InteropServices.Marshal]::ZeroFreeBSTR($b)
try {
    py -3.12 -B -m sl_pt_001i.preflight check --live-read-only --out $out
} finally {
    Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue
    Remove-Variable s, b -ErrorAction SilentlyContinue
}
$dir = (Get-ChildItem $out -Directory -Filter 'check_*' | Sort-Object Name | Select-Object -Last 1).FullName
$r = Get-Content "$dir\preflight_report.json" -Raw | ConvertFrom-Json
$r.verdict; $r.source; $r.failed; $r.data.account.equity; $r.proposed_policy.digest
```

**Expected:** a first line `PREFLIGHT_PASS  source=LIVE_READ_ONLY_PAPER  folder=...`, then 14 `PASS` lines, and equity about 3000.

**Retry rule (freshness only).** If the only failures are `quote age <= 15 s` and `execution-readiness evidence present` with `missing: ["fresh_quote"]`:
- wait 60 s or more;
- repeat the block;
- make at most 3 attempts in total;
- report **every** attempt.

**Stop if:** any other failure, or `source` is not `LIVE_READ_ONLY_PAPER`. Send the console output.

---

## D. Evidence collection and sanitization (publish to the repository)

The full report stays on your machine. A **sanitized excerpt** is published. It contains:
- the verdict and the names and results of the checks;
- account eligibility flags, cash and equity (simulated paper values);
- the asset metadata and BTC position;
- the open-order **count**;
- the readiness evidence;
- the proposed policy (digest and fields);
- clock skew;
- the SHA-256 of the full report.

**It excludes:** the request and response logs (URLs, request ids, body hashes), order rows, client order ids and the probe id. It never contains an account identifier.

| Item | Value |
|---|---|
| Directory | `C:\Users\gosur\Sentinel_EAR` |
| Preconditions | Stage C PASS; `$dir`, `$r` set (same window) |
| Network | Yes, GitHub push only |
| Credentials | Git login only. The account number is typed for a **local** check and never saved. |
| Broker state can change | **No** |
| Files produced | `experiments\sl-pt-001\state_collector\EAR-0023\founder_evidence\D11_preflight_excerpt.json` and `D11_SHA256SUMS.txt`, on branch `founder/ear-0023-d11-evidence` |

```powershell
Set-Location C:\Users\gosur\Sentinel_EAR
$want = ((Get-Content "$dir\SHA256SUMS.txt" | Select-String 'preflight_report.json').ToString() -split '\s+')[0]
$have = (Get-FileHash -Algorithm SHA256 "$dir\preflight_report.json").Hash.ToLower()
if ($want -ne $have) { throw 'STOP: pre-flight artifact hash mismatch' }
$a = $r.data.account
$x = [ordered]@{
    kind = 'SANITIZED_D11_PREFLIGHT_EXCERPT'; source_report_sha256 = $have; folder = (Split-Path $dir -Leaf)
    observed_utc = $r.observed_utc; verdict = $r.verdict; source = $r.source; failed = @($r.failed)
    checks = @($r.checks | ForEach-Object { [ordered]@{ check = $_.check; result = $_.result } })
    account = [ordered]@{ status = $a.status; crypto_status = $a.crypto_status; currency = $a.currency
        trading_blocked = $a.trading_blocked; account_blocked = $a.account_blocked; multiplier = $a.multiplier
        shorting_enabled = $a.shorting_enabled; cash = $a.cash; equity = $a.equity }
    asset = $r.data.asset; positions = $r.data.positions; open_orders_count = @($r.data.open_orders).Count
    execution_readiness = $r.data.execution_readiness; proposed_policy = $r.proposed_policy; clock_skew = $r.clock_skew
}
$ev = 'experiments\sl-pt-001\state_collector\EAR-0023\founder_evidence'
New-Item -ItemType Directory -Force -Path $ev | Out-Null
[IO.File]::WriteAllText((Resolve-Path $ev).Path + '\D11_preflight_excerpt.json', ($x | ConvertTo-Json -Depth 8), (New-Object Text.UTF8Encoding $false))
# sanitization checks: typed here, compared locally, never saved
$acct = Read-Host 'Paper account number as shown on the Alpaca dashboard'
if (Select-String -Path "$ev\D11_preflight_excerpt.json" -SimpleMatch -Pattern $acct) { Remove-Variable acct; throw 'STOP: identifier found' }
Remove-Variable acct
if (Select-String -Path "$ev\D11_preflight_excerpt.json" -Pattern 'APCA|secret|account_number|"id"') { throw 'STOP: forbidden field' }
# independent digest recompute (no Sentinel code)
py -3.12 -I -c "import json,hashlib,sys; p=json.load(open(sys.argv[1],encoding='utf-8'))['proposed_policy']; f={k:str(v) for k,v in p['fields'].items()}; print('digest recomputed:', hashlib.sha256(json.dumps(f,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==p['digest'])" "$ev\D11_preflight_excerpt.json"
"{0}  {1}" -f (Get-FileHash -Algorithm SHA256 "$ev\D11_preflight_excerpt.json").Hash.ToLower(), 'D11_preflight_excerpt.json' |
    Set-Content -Encoding ascii "$ev\D11_SHA256SUMS.txt"
git switch -c founder/ear-0023-d11-evidence
git add $ev
git commit -m "SL-PT-001 EAR-0023: Founder D11 read-only pre-flight, sanitized excerpt (no identifiers). Activation: NONE"
git push -u origin founder/ear-0023-d11-evidence
git log -1 --format=%H                                     # send this SHA to GPT and Codex
```

**Expected:** `digest recomputed: True`, then a pushed branch.

**Stop if** any `STOP` is thrown, or `True` is not printed. Do not push in either case.

---

## E. D2 policy preparation (draft only; adoption is a separate, explicit act)

| Item | Value |
|---|---|
| Directory | any |
| Preconditions | Stage D published; R20 decided; **Codex's** digest recompute received |
| Network | **No** |
| Credentials | None |
| Broker state can change | **No** |
| Files produced | `$HOME\sentinel_preflight\SL-PT-001_Founder_Decision_D2_DRAFT.txt`, outside the repository until you sign and commit it |

```powershell
$f = $r.proposed_policy.fields
$txt = @"
SL-PT-001 FOUNDER DECISION D2 (DRAFT - not adopted until signed)
Pre-flight folder: $(Split-Path $dir -Leaf)   report SHA-256: $have   verdict: $($r.verdict)   source: $($r.source)
Policy digest: $($r.proposed_policy.digest)
Digest recomputed without Sentinel code (Founder): <True from stage D>   by Codex: <PENDING>
Equity $($r.data.account.equity); R7 $($f.max_buy_reservation); R8 $($f.max_btc_notional); R12 $($f.equity_buy_gate); R20 $($f.daily_loss_stop)
Asset: min_order_size $($f.min_order_size); qty_increment $($f.qty_increment); price_increment $($f.price_increment)
Mode A size $($r.proposed_policy.mode_a_q_btc) BTC; reservation at ask USD $($r.proposed_policy.mode_a_reservation_usd_at_ask)
R20 decision: <(a) 3% of equity | (b) USD 15 via EAR-0023>
Also adopted: D16 (marketable limits); D18 (I4-G01..G03; D8 = strict flat). F03 = option A. F01 = EAR-0022 continuity.
No order is authorized by this record. D15 and D13 require separate authorization. Activation: NONE.
Founder: <SIGN>   Date: <DATE>
"@
[IO.File]::WriteAllText("$HOME\sentinel_preflight\SL-PT-001_Founder_Decision_D2_DRAFT.txt", $txt, (New-Object Text.UTF8Encoding $false))
Get-Content "$HOME\sentinel_preflight\SL-PT-001_Founder_Decision_D2_DRAFT.txt"
```

**Stop if:** the digest differs from the stage D excerpt, or Codex's recompute disagrees.

---

## F. D15 bounded smoke test (subject to prerequisites and SEPARATE authorization)

**Prerequisites:**
- D2 signed;
- Codex verification of EAR-0021 and EAR-0022 published with no open P0 or P1;
- your explicit D15 authorization;
- the same day as stage C.

| Item | Value |
|---|---|
| Directory | `C:\Users\gosur\Sentinel_EAR\harness` |
| Network | Yes: paper **reads** (GET) and keyless data |
| Credentials | Yes, paper keys |
| Broker state can change | **No**. The process holds only a read-only broker view: any non-GET is refused before I/O (`NOT_SENT`), and the proposal is declined whatever you type. |
| Files produced | `$HOME\sentinel_paper_3000\sl_pt_001i_state_paper\journal.jsonl` (account journal, reused later) and `$HOME\sentinel_paper_3000\mode_a_smoke_<UTC>_<id>\` (`smoke_result.json`, `smoke_terminal.txt`, `journal_snapshot.jsonl`, `SHA256SUMS.txt`) |

```powershell
Set-Location C:\Users\gosur\Sentinel_EAR\harness
$rep = "$dir\preflight_report.json"
$adopt = Read-Host 'Type the ADOPTED policy digest (D2)'
$env:APCA_API_KEY_ID = Read-Host 'Alpaca PAPER key id (the 3000 USD account)'
$s = Read-Host 'Alpaca PAPER secret' -AsSecureString
$b = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($s)
$env:APCA_API_SECRET_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($b)
[Runtime.InteropServices.Marshal]::ZeroFreeBSTR($b)
try {
    py -3.12 -B -m sl_pt_001i.mode_a smoke --preflight-report $rep --adopt-policy-digest $adopt --journal-dir "$HOME\sentinel_paper_3000" --live
} finally {
    Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue
    Remove-Variable s, b -ErrorAction SilentlyContinue
}
```

**Expected:**
- one real-data screen;
- a proposal showing `SIGNAL: NONE — OPERATIONAL TEST`, your adopted digest, and the R7 and R8 caps;
- a last line `SMOKE_DECLINED  folder=...`;
- `orders_sent: 0` in `smoke_result.json`.

**Stop if** any of these happens: a `refused:` line, a digest mismatch, any order activity in the Alpaca dashboard, or a lock message.

**Publish:** `smoke_result.json` and `smoke_terminal.txt` contain no account identifier. Check them with the stage D account-number step before committing them under `founder_evidence\`.

---

## G. D13 attended execution: DOCUMENTED, NOT AUTHORIZED

**Do not run** without a separate, explicit, written D13 authorization after D15 is reviewed. This is the only stage that can submit a paper order. Keep it a separate command; never script it together with A–F.

| Item | Value |
|---|---|
| Directory | `C:\Users\gosur\Sentinel_EAR\harness` |
| Preconditions | D15 `SMOKE_DECLINED` reviewed; D13 authorized in writing; same day as stage C |
| Network | Yes, paper trading API and keyless data |
| Credentials | Yes, paper keys |
| Broker state can change | **YES**: paper orders, one BUY and EXIT attempts, each only after your typed `APPROVE <12 hex>` |
| Files produced | The same account journal; `$HOME\sentinel_paper_3000\mode_a_run_<UTC>_<id>\` (`run_result.json`, `run_terminal.txt`, `journal_snapshot.jsonl`, `SHA256SUMS.txt`) |

```powershell
# ORDER-CAPABLE. Not authorized by EAR-0023. Key entry as in stage F, then:
py -3.12 -B -m sl_pt_001i.mode_a run --preflight-report $rep --adopt-policy-digest $adopt --journal-dir "$HOME\sentinel_paper_3000" --live --paper-orders-authorized
# then remove the keys as in stage F
```

**Before typing APPROVE, check:**
- side BUY;
- quantity equals the pre-flight `mode_a_q_btc`;
- limit near the ask;
- reservation at most R7;
- POLICY equals the adopted digest;
- `SIGNAL: NONE — OPERATIONAL TEST`;
- RECONCILE shows authority ACTIVE, 0 AMBIGUOUS, not halted.

**During the run:**
- Type within the same clock minute.
- After a refusal, use only the **new** token.
- Approve each EXIT individually after the hold.
- Never close the window while exposure is SELLABLE or UNRESOLVED. If interrupted, re-run the same command: it recovers or refuses.
- No Alpaca web-UI activity on this account during the run.

**Expected:** a milestone of `ROUND_TRIP_COMPLETED`, `ROUND_TRIP_EXECUTED_RESIDUAL_DUST`, `ROUND_TRIP_INCOMPLETE`, `NO_ENTRY` or `ENTRY_UNRESOLVED`.

**Stop and report:** any HALT, AMBIGUOUS, `ENTRY_UNRESOLVED` or `ROUND_TRIP_INCOMPLETE`.
