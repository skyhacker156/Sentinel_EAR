# SL-PT-001 EAR-0021 Return: Operation First Governed Trade

**From:** Claude, Implementation Lead  **To:** Founder  **CC:** GPT (review), Codex (technical verification), Gemini (challenge)
**Baseline:** `49b9715fde2775fcf2ef51d81892c44a04d0056a` (EAR-0020)  **Patch:** EAR-0021 (local, unpushed)
**Activation: NONE.** No credentials, no network to Alpaca, no orders, no push, no policy adoption.

Evidence labels: **OBSERVED** (seen in an artifact or a run in this session) · **COMPUTED** (calculated here from recorded values) · **VERIFIED** (checked against code or data by a method that does not rely on the author's claim) · **DOCUMENTED** (stated in a committed record, not re-checked) · **INFERRED** · **UNVERIFIED**.

Every check in this return was made by the harness author. None of it is independent verification. Codex review is still required for that.

---

## 1. Current repository commit

| Item | Value | Label |
|---|---|---|
| Remote `main` | `49b9715` (EAR-0020), 102 commits, single branch | OBSERVED (fresh clone, 2026-12-01) |
| Offline regression at baseline | tests_i 280/280, frozen 214/214, Python 3.13.18 | OBSERVED (author re-run) |
| After EAR-0021 | tests_i **285/285**, frozen **214/214**, on Python **3.12.3 and 3.13.18** | OBSERVED (author re-run) |
| Founder Windows run after EAR-0020 | not reported | UNVERIFIED |
| Adopted execution policy digest | **None exists.** The only pinned digest is Stage A P-0.2 `41a0e099…` (superseded mission). The intraday policy digest is created by a live pre-flight, and none has been run. | OBSERVED |

## 2. Reconciliation (dispatch §II)

**Founder decisions, as recorded in the repository:**

| | Decisions |
|---|---|
| Adopted, with a record | FD-5 v2, FD-6, the R4.2i Stage A freeze, live shadow runs 1 and 2, D1 (M1 FAILED, `4b18865`) |
| Executed | D12, the first genuine read-only scan (finding record, 2026-11-29) |
| Adopted by dispatch | The intraday supersession (plan `d911ad9`) and the SL-PT-001 execution constraints, which EAR-0021 §V calls "adopted" |
| PROPOSED, no adoption record in the repo | D2, D3 (Mode A parameters), D4, D5, D6, D8, D9 (FD-v5), D14, D16, D18, I8-G04 |
| Open | D11, D15, D13 |

Any adoption made in chat but not committed is UNVERIFIED.

**Stage A.** Run 1 (N=36) and run 2 (N=35) are committed. M1 custody is complete: scope fixed, seed revealed and matched to its commitment (DOCUMENTED in `28d1cea`; not recomputed here). **M1 is FAILED** and final. Stage A is not on the execution path.

**Stage B.** The R5-B0..B3b drafts were never frozen (OBSERVED: no freeze record). They were superseded by the intraday package `sl_pt_001i`, Strikes I-1 to I-9. That package contains an order-capable paper path (I-4 Part 2). It is **capability only: no order authorization exists.**

**D11, D2, D15, D13:** all open; see §3.

**The single undetected I-9 mutant** ("I8R window filter removed") is **VERIFIED equivalent by code inspection.**
- In `retro_volatility`, `AQ.completeness` counts every bar that is outside `[start, end)` or off the minute grid as `off` and returns `INVALID`.
- The I9-G05 refusal then returns before the filter.
- So every bar that reaches the filter is already in the window. The filter cannot change any output.
- The path is descriptive only, with no execution authority. **Classified P2.** The miss stays on record.

**Execution evidence versus everything else:**

| Kind | Status | Label |
|---|---|---|
| Actual execution evidence | **None.** No paper order has ever been submitted by Sentinel. No journal, ORDER_ACK or fill exists in the repo, and none has been reported. | OBSERVED / founder machine UNVERIFIED |
| Live read-only evidence | The D12 scan, the ten-minute observation and the outcome follow-ups. These show credentialed paper GETs and keyless data reads work from the Founder's machine. | DOCUMENTED |
| Implementation capability | Engine, journal, ledger, reconciliation, order transport. Exercised **only** against the stub broker and the fake-Alpaca HTTP venue. | OBSERVED (tests) |
| Reported tests and mutations | 280 tests, 114/115 mutants detected. Author-produced. | DOCUMENTED |
| Model agreement | GPT's acceptance of analyses | Not verification |

## 3. Gate-by-gate readiness matrix

| Gate | Content | State | Evidence |
|---|---|---|---|
| G0 | Repository baseline | **CLOSED** | `49b9715` = EAR-0020 (OBSERVED) |
| G1 | Offline regression | **CLOSED** (author) | 285/214 on 3.12.3 and 3.13.18 (OBSERVED). Windows UNVERIFIED. |
| G2 | Paper-only, GET-only pre-flight boundary | **CLOSED** (author) | AST test (GET is the only method), host allowlist, live host refused before I/O, credentials only to the paper host (tests in `test_transport_preflight`, OBSERVED passing) |
| G3 | **D11** live read-only pre-flight | **OPEN** | No live `check` report exists (OBSERVED absence). §5. |
| G4 | **D2** policy adoption | **OPEN**, blocked by G3 | §6 |
| G5 | **First-order doctrine** (F03) | **OPEN**, Founder decision | §4 |
| G6 | Corrections D16, D18 (D8 conservative) | PROPOSED, code present | Strike I-5 B1 (DOCUMENTED); falsifiers pass (OBSERVED) |
| G7 | **F01** hashed account id in the state journal | **OPEN P1** | §4 |
| G8 | **F02** approval-screen completeness, transfer falsifier | **CLOSED in EAR-0021** | §7. Needs apply, push and Codex review. |
| G9 | **D15** bounded smoke (read-only, declines) | OPEN | Needs G3, G4, G7 and G8 |
| G10 | **D13** paper-order authorization | OPEN | Separate authorization; not requested here |
| G11 | First governed order, L-1..L-3 reconciled | Not started | — |
| G12 | Round trip to flat, L-4 reconstruction (FD-I9 open) | Not started | — |

## 4. Exact remaining blockers

| ID | Class | Finding | Smallest correction |
|---|---|---|---|
| **F03** | **P0** (authorization) | **Doctrine conflict.** See below. | Founder decision |
| **F01** | **P1**, execution-critical | **A hashed account identifier is recorded** in the account-bound journal and the state folder name. See below. | Founder decision |
| D11, D2, D15, D13 | P0 (gates) | Not yet run or adopted | §5, §6, §8 |
| F04 | P1, operational | The effective approval window can be **shorter than 90 s** (INFERRED from `_rule_failures`). R21 voids an authorization when a newer completed 1-minute bar exists at send time. Approve within the same clock minute as the proposal. | No code change. Now shown on screen (EXPIRY line) and in the D13 procedure. |
| F05 | P1 → **closed in EAR-0021** | The pre-flight recorded the SHA-256 of the raw `/v2/account` body, which contains the id and account number. | Omitted; falsifier added |
| F02 | P1 → **closed in EAR-0021** | The approval screen lacked the policy digest, exposure caps, signal line, absolute expiry, full identity and reconciliation line. There was no direct test that an authorization cannot move to a changed proposal. | Display lines and 4 falsifiers |
| F06 | P2 | No maximum age for the pre-flight report used by `mode_a` | Procedure: run D11, D15 and D13 the same day; re-run D11 if more than 24 h have passed |
| F07 | P2 | The I-9 return says "all 15 checks"; the pre-flight has **14** (OBSERVED) | Record correction |
| F08 | P2 (becomes P1 under doctrine option B) | The pre-flight checks 15 one-minute BTC bars, **not** 5-minute candle integrity for SMA-50 | Only needed for option B |
| F09 | P2 | Deferred: I9-G06, I9-G07, I8-G04, TRUMP decomposition, second observation, D9, D14, the I-9 equivalent mutant | Research backlog |
| F10 | known, fail-closed | Live paper behaviour is UNVERIFIED until first contact: FILL activity fields and lag, IOC terminal statuses, fee posting, whether paper charges fees | Each produces a refusal or a HALT, never a silent error. This is what D13 discovers. |

### F03: the first order's trigger (P0, Founder decision)

- **The original specification** (Stage A design v0.1, the 5-minute amendment v0.2, supersession plan §6 step 7) enters on an **SMA-20/50 crossover on completed 5-minute BTC/USD candles.** DOCUMENTED.
- **What is built** is Mode A, `OPERATIONAL_TEST` (OBSERVED in `operational.py`):
  - no crossover;
  - BUY at the smallest exitable size whenever the gates allow;
  - reason `E0_ENTRY`;
  - after a 120 s hold, EXIT with `OPERATIONAL_EXIT`.
- `MODES` includes `STRATEGY`, but **no SMA-driven runner exists in `sl_pt_001i`.** The I-1 return described it as "available, not yet wired". The radar's `SMA20_50_CROSS_UP` is a scanner setup with no execution authority.
- D3 (the Mode A parameters) has no adoption record.
- Mode A substitutes **no** signal: not the scanner, ERG or Ripeness. It has none. But it does replace the SMA crossover as the trigger for the first order.

**Option A, recommended as the shortest path.** The first governed order is the Mode A operational test.
- The proposal screen shows `SIGNAL: NONE - operational test (no strategy signal)`.
- The claim is limited to execution governance. SMA-20/50 stays the strategy for later STRATEGY orders.
- No new code beyond F01.
- It is consistent with keeping economic validation (CSL-001) separate from execution-governance validation.
- Every §V constraint is met: paper, BTC/USD, long only, limit (IOC), no leverage, typed approval per order, no automatic submission, no repricing (a killed authorization is never re-priced; a new proposal needs a new token).

**Option B.** The first order must be an SMA-20/50 crossover entry.
- This needs a STRATEGY runner wired to the frozen `decide.py` indicators, plus 5-minute completed-candle integrity in the pre-flight and live market (F08), plus tests and review.
- Then an **unbounded attended wait** for a crossover.
- It is materially longer.

### F01: hashed account id in the account-bound state (P1, execution-critical)

**What happens.** I4-G02 binds the reused journal to the broker account through `sha256(account id)[:16]`. EAR-0020 removed that hash from the pre-flight only.

**Where it is recorded.** An offline smoke run here (OBSERVED) shows `account_tag 6d2e0e1aa6a4a0d0`, which equals `sha256(fixture account id)[:16]` (COMPUTED), in three places:
- `journal_snapshot.jsonl` (the ACCOUNT_BOUND record);
- `smoke_result.json` (`state_journal`);
- the state folder name.

So **D15 and D13 would both record it.** This conflicts with the standing rule restated in EAR-0021 §III.

**Options:**

| | Option | Effect |
|---|---|---|
| **B (recommended)** | Bind by venue-order continuity | No account-derived value is stored. The journal records the venue order ids it created, as it already does (`ORDER_ACK`). On resume, every recorded id must appear in the broker's order history, and a truncated listing is already refused. A different account fails closed after the first order. Before the first order there is nothing to protect except counters, which carry over conservatively. The state folder gets a fixed name plus a source label, so offline-fixture state never shares a folder with live state. About 30 lines plus a rewrite of the I4-G02 binding test, as EAR-0022. |
| A | A time-boxed Founder exception | Keep the 16-hex tag, in the local state folder only, and drop it from `*_result.json`. No code wait, but it contradicts the rule as written. |
| C | Drop account binding | Rely on the orphan-order and reconciliation checks alone. Weakest. |

## 5. Founder-operated pre-flight (D11): Windows PowerShell

**What it establishes** (14 required checks; a PASS needs all 14):

| Dispatch §III item | Pre-flight evidence |
|---|---|
| Paper endpoint and environment | Transport refuses everything except GET to `paper-api.alpaca.markets` and `data.alpaca.markets`; live host refused before I/O |
| Trading eligibility | `status`, `crypto_status` ACTIVE; `trading_blocked`, `account_blocked` false; USD |
| Buying power and exposure | cash, equity, buying_power recorded; multiplier 1, shorting off |
| Positions and open orders | BTC quantity and other instruments; no open orders; order history readable and not truncated |
| BTC/USD eligibility and precision | Active, tradable, crypto; positive `min_order_size`, `min_trade_increment`, `price_increment`; Mode A size fits R7 and R8 |
| Completed-candle integrity | 15 complete, valid 1-minute bars; the forming bar set aside. 5-minute candles are **not** checked (F08). |
| Quote freshness | Latest quote age at most 15 s (required) |
| Execution readiness | Account state, account binding available, policy digest, minimum exitable size, fresh quote, bars complete |
| No unresolved reconciliation discrepancy | No open orders; a never-used COID returns NOT_FOUND; FILL activities readable. The journal-level check (unresolved intents, orphans) runs in `resume_authority` at D15 and D13, and fails closed. |

**Not recorded:** keys; the account id and number, raw or hashed; and (with EAR-0021) the account body's hash.

**Commands.** Use the **$3,000 paper account's** keys. Run from a fresh PowerShell window.

```powershell
# 0. Baseline (after applying EAR-0021, HEAD is the EAR-0021 commit; before it, 49b9715...)
Set-Location C:\Users\gosur\Sentinel_EAR
git status --short                       # expect: no output
git log -1 --format=%H
Set-Location harness
py -3.12 -B -I -m unittest discover -s tests_i    # expect: Ran 285 ... OK (280 before EAR-0021)
py -3.12 -B -I -m unittest discover -s tests      # expect: Ran 214 ... OK

# 1. Output folder OUTSIDE the repository
$out = "$HOME\sentinel_preflight"
New-Item -ItemType Directory -Force -Path $out | Out-Null

# 2. Keys: typed, not echoed, not saved to history; this process only
$env:APCA_API_KEY_ID = Read-Host 'Alpaca PAPER key id (the 3000 USD account)'
$s = Read-Host 'Alpaca PAPER secret' -AsSecureString
$b = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($s)
$env:APCA_API_SECRET_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($b)
[Runtime.InteropServices.Marshal]::ZeroFreeBSTR($b)

# 3. Pre-flight: GET only. Keys are removed even if it fails.
try {
    py -3.12 -B -m sl_pt_001i.preflight check --live-read-only --out $out
} finally {
    Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue
    Remove-Variable s, b -ErrorAction SilentlyContinue
}

# 4. Read the result (no keys needed)
$dir = (Get-ChildItem $out -Directory -Filter 'check_*' | Sort-Object Name | Select-Object -Last 1).FullName
$r = Get-Content "$dir\preflight_report.json" -Raw | ConvertFrom-Json
$r.verdict; $r.source; $r.failed
$r.data.account | Format-List
$r.data.asset | Format-List
$r.data.positions; "open orders: $($r.data.open_orders.Count)"
$r.data.execution_readiness | Format-List
$r.proposed_policy.digest
$r.proposed_policy.fields | Format-List
$r.proposed_policy.mode_a_q_btc; $r.proposed_policy.mode_a_reservation_usd_at_ask
$r.clock_skew

# 5. Identifier self-check: typed here, compared locally, never saved
$acct = Read-Host 'Paper account number as shown on the Alpaca dashboard'
if (Select-String -Path "$dir\*" -SimpleMatch -Pattern $acct) { 'IDENTIFIER FOUND - do not send' } else { 'clean' }
Remove-Variable acct
```

**Expected:** `PREFLIGHT_PASS source=LIVE_READ_ONLY_PAPER`, and equity about 3000.

**If it fails only on freshness.** If the only failures are `quote age <= 15 s` and `execution-readiness evidence present` with `missing: ["fresh_quote"]`:
- wait at least 60 s and repeat step 2 onward;
- make **at most 3 attempts in total**;
- report every attempt.

This is a readiness re-check, not a threshold change. **Any other failure: stop and send it.**

**Send back:**
- the console lines;
- `preflight_report.json` and `SHA256SUMS.txt` from each attempt's folder;
- the self-check line.

## 6. D2 adoption package: **not yet adoptable**

**Blocking condition.** The digest is a function of the **live** equity and the live BTC/USD asset metadata. No live pre-flight exists, so any digest given now would be invented. **Smallest correction: run D11.**

**What D2 adopts.** The policy is built by `freeze_policy_from_account`. Values at equity $3,000 (COMPUTED):

| Field | Value | Note |
|---|---|---|
| R7, maximum BUY reservation | **$150** (min of $150 and 5% of equity) | |
| R8, maximum BTC notional | **$300** (min of $300 and 10%) | |
| R12, equity buy gate | **$2,700** (90%) | |
| R20, daily loss stop | **$90** (3%) | Disclosure: earlier P-1.0 default and FD-I5 said $15. Immaterial at Mode A size. |
| Quote freshness R4 / band R5 | 15 s / 1% | |
| Approval window R13 / send limit S7 | 90 s / 10 s | |
| Entry caps R19 | 6 per day, 3 per session | |
| Entry cutoff R17 | 1800 s | Inert in Mode A: no session end is set |
| Fee reservation | 0.25% | Assumes the tier-1 taker fee; paper fee UNVERIFIED |
| NOT_FOUND queries / fill re-reads | 3 queries within 60 s / 6 | |
| Increments and minimum | From the live asset metadata | |
| Reference capital | $3,000 (research only) | |

**Reference digest.** If and only if the live report shows cash = equity = 3000 and asset metadata 0.0001 / 0.0001 / 0.01, the digest is `cdc1e5142cc4c219892d5ca1318850c33ec67fb5f1135797b90ac10444740394`, with Mode A size 0.0002 BTC (COMPUTED). Any other input gives a different digest. **It is not adoptable;** it is a cross-check.

**Verification before adoption.** Two independent paths:

1. `mode_a` itself rebuilds the policy from the recorded account and asset and refuses on any mismatch.
2. A recompute that uses **no Sentinel code** (OBSERVED matching on the offline fixture):

```powershell
py -3.12 -I -c "import json,hashlib,sys; p=json.load(open(sys.argv[1]))['proposed_policy']; f={k:str(v) for k,v in p['fields'].items()}; print(hashlib.sha256(json.dumps(f,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==p['digest'])" "$dir\preflight_report.json"
```

Codex should repeat check 2 and confirm that each field follows the formula from `data.account` and `data.asset`.

**Not covered by the digest; adopt in the same record:**
- D16: marketable limit, BUY at ceil(ask) and EXIT at floor(bid);
- D18: no release without a positive venue report; one account-bound journal; entry only from exact flat (this settles D8 conservatively);
- the F03 option;
- the F01 option.

**Remaining risks after adoption:**
- Live paper fill and fee behaviour (F10). Fail-closed.
- Quote staleness: BTC median quote age was 6–22 s in the observation session (DOCUMENTED). Expect some R4 kills and new proposals.
- R21 shortens the effective approval window (F04).

**Record template:** `SL-PT-001_Founder_Decision_D2_<date>.txt`

```
D2 ADOPTED. Policy digest: <64 hex from preflight_report.json>
Pre-flight report SHA-256: <from SHA256SUMS.txt>; verdict PREFLIGHT_PASS; source LIVE_READ_ONLY_PAPER
Digest independently recomputed: <True> (Founder) / <Codex result>
Also adopted: D16, D18 (D8 = strict flat). F03 option: <A|B>. F01 option: <A|B|C>.
No order is authorized by this record (D13 separate). Activation: NONE.
```

## 7. D15 and D13: prepared, not activated

**EAR-0021 approval screen** (OBSERVED, offline smoke):

```
[PROPOSAL] BUY 0.0002 BTC/USD @ limit 90190.8  IOC  reason E0_ENTRY
           notional $18.04  est. taker fee $0.0451  half-spread $0.0018  reservation $18.09
[EXPOSURE] BTC notional after fill <= $18.04 (R8 cap $50)  reservation $18.09 (R7 cap $25) ...
[SIGNAL]   NONE - operational test (no strategy signal)  reason E0_ENTRY  decision bar ...
[EXPIRY]   approval expires 2026-11-30 05:55:10Z; void earlier if the decision bar is superseded (R21) ...
[IDENTITY] proposal 325f26e4b020a64c...(64 hex)
           order id assigned at approval: SL1I-<authorization id, 32 hex>; single use
[POLICY]   digest 96dde518...(64 hex)
[RECONCILE] authority ACTIVE  AMBIGUOUS 0  open reservations 0  halted: no  last reconciliation: ...
[CONTROLS] type 'APPROVE 325f26e4b020' to approve; anything else declines
```

The fixture is the $500 account, so the caps shown are $50 and $25.

**Approval cannot be reused, transferred or extended.** VERIFIED against the code and falsifiers.

| Property | Mechanism | Falsifier |
|---|---|---|
| Token bound to content | The token is the proposal id, which hashes side, q, L, R, reason, decision bar, created time, quote and policy digest | existing tests |
| Proposal must be recorded | Approval refuses an unrecorded proposal | existing |
| Token must match | Approval refuses a wrong token | existing |
| No late approval | Approval refuses after the deadline | existing |
| Policy must match | Approval refuses a different policy digest | existing |
| One authorization per proposal | A second authorization is refused, even after a kill | existing |
| Single use | An authorization is ACTIVE until it becomes CONSUMED (at durable SEND_INTENT) or KILLED (on any failure) | existing |
| Must be recorded and unaltered | `_recorded` | existing |
| Re-checked at send | Expiry re-checked at pre-send and at the final gate | existing |
| **Not transferable** | An authorization used with a changed proposal is killed with nothing sent, and the old token does not approve the change | **new in EAR-0021** |
| **Not extendable** | There is no extension path; re-dating creates a new proposal with a new token | **new in EAR-0021** |

Mutation checks here: removing the transfer guard, the digest line or the R8 cap line each fails a new test (OBSERVED).

### D15, bounded smoke

- **Preconditions:** G3, G4, G7, G8, all on the same day as D11.
- Reads the paper account and keyless data only. The broker view is GET-only, so a submit is `NOT_SENT` by construction.
- It **submits no order**, and declines whatever is typed.
- Use a **new** journal folder for the live account. Do not use `sentinel_preflight`, which holds the I-4 offline-fixture state.

```powershell
Set-Location C:\Users\gosur\Sentinel_EAR\harness
# $dir = the PASS folder from section 5 (re-run the $dir line of step 4 in a new window)
$rep = "$dir\preflight_report.json"
$adopt = Read-Host 'Type the adopted policy digest (D2)'
# keys: step 2 of section 5, then:
try { py -3.12 -B -m sl_pt_001i.mode_a smoke --preflight-report $rep --adopt-policy-digest $adopt --journal-dir "$HOME\sentinel_paper_3000" --live }
finally { Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY -ErrorAction SilentlyContinue; Remove-Variable s, b -ErrorAction SilentlyContinue }
```

- **Expect:** `SMOKE_DECLINED`, one real-data screen, `orders_sent: 0`.
- **Send:** `smoke_result.json`, `smoke_terminal.txt`, `SHA256SUMS.txt`.

### D13, attended Mode A

**Separate explicit authorization required; HOLD.** It is prepared only.

Command: as for D15, with `run` in place of `smoke`, and `--live --paper-orders-authorized` in place of `--live`.

**Before typing APPROVE, check:**
- side BUY;
- quantity equals the pre-flight `mode_a_q_btc`;
- limit near the ask;
- reservation at most R7;
- POLICY digest equals the adopted one;
- SIGNAL matches the F03 option;
- RECONCILE shows authority ACTIVE, 0 AMBIGUOUS, not halted.

**During the run:**
- Type the token **within the same clock minute** (F04).
- After a refusal, a new proposal appears with a new token. Never retype an old token.
- After the 120 s hold, every EXIT proposal needs its own approval. Exposure is never abandoned.
- Do not close the window while exposure is SELLABLE or UNRESOLVED. If interrupted, run the same command again: the journal recovers or refuses, fail-closed.
- Do not use the Alpaca web UI on this account during the run.

**Outcome.** The milestone is one of: `ROUND_TRIP_COMPLETED`, `ROUND_TRIP_EXECUTED_RESIDUAL_DUST`, `ROUND_TRIP_INCOMPLETE`, `NO_ENTRY` or `ENTRY_UNRESOLVED`.

**Send:** `run_result.json`, `run_terminal.txt`, `journal_snapshot.jsonl`, `SHA256SUMS.txt`.

**Retained claim language:** a paper order was submitted through the Sentinel workflow under recorded approval and reconciled against Alpaca paper records. This does not demonstrate that external actions on the account can occur only through Sentinel.

## 8. Minimum remaining actions before the first governed paper order

| # | Action | Owner | Disposition |
|---|---|---|---|
| 1 | Apply and push EAR-0021; Windows regression 285/214 | Founder | **GO** |
| 2 | Codex: review the EAR-0021 diff | Codex | **GO** (needed before D15, not before D11) |
| 3 | D11 live read-only pre-flight (§5) | Founder | **GO** (ready; runs on your authorization) |
| 4 | Resolve F03 (A recommended) | Founder | **CONDITIONAL GO** |
| 5 | Resolve F01 (B recommended); Claude then delivers EAR-0022 | Founder, then Claude | **CONDITIONAL GO** on 4 |
| 6 | D2 adoption record, with D16, D18, F03 and F01; Codex recomputes the digest | Founder, Codex | **CONDITIONAL GO** on 3 (PASS) and 5 |
| 7 | D15 bounded smoke | Founder | **CONDITIONAL GO** on 1, 2, 5 and 6 |
| 8 | D13 authorization and attended Mode A | Founder | **HOLD** (separate authorization after 7) |
| 9 | FD-I9: who performs the L-4 reconstruction | Founder | **HOLD** (needed after the first trade, not before) |

Under option A, the critical path is 1 → 3 → 4/5 → 6 → 7 → 8. One small code patch (EAR-0022) stands between it and the first governed order.

## 9. EAR-0021 changes

| File | Change |
|---|---|
| `sl_pt_001i/terminal.py` | +19 lines: EXPOSURE, SIGNAL, EXPIRY, IDENTITY, POLICY and RECONCILE lines on every proposal. Display only; no gate reads them. |
| `sl_pt_001i/preflight.py` | The `/v2/account` response hash is omitted (F05); the docstring is corrected |
| `tests_i/test_ear0021_display_and_transfer.py` | 5 new tests: BUY screen fields, EXIT screen, no transfer, no extension, account hash omitted |
| `tests_i/test_transport_preflight.py` | One assertion excludes the account response from the "every body hashed" rule (F05) |

No threshold, weight, gate or frozen path is changed. Frozen suite 214/214.
