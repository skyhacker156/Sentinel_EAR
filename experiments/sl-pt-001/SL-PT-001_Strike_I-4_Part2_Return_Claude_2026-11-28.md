# SL-PT-001 Strike I-4 Part 2 Return: Order-Capable Path, Mode A and Smoke Test (offline)

**Date:** 2026-11-28 · **Author:** Claude · **Baseline:** `12bc584` · **Patch:** EAR-0008 (not pushed)
**Boundary:** Offline only. There was no network access, no credentials, no orders and no push. Every order-path test runs against an offline HTTP-level fake of the Alpaca paper API, with real sockets disabled. All results here are author-reported and are **not** independent verification.
**Scanner:** Not reopened. Market observation (D12, D12a) does not depend on anything in this patch.

## 1. Minimal implementation diff

**New modules:**

| File | Lines | Purpose |
|---|---|---|
| `sl_pt_001i/order_transport.py` | 169 | The **only** order-capable module. `PaperOrderTransport` allows **GET and POST only**; DELETE is refused, so it cannot cancel. Every request passes `broker.guard()` before a connection exists (paper host, allowlisted paths). A failure to connect maps to `TransportNotSent`; a failure after sending began maps to `TransportUncertain`; an unparseable body is marked `_malformed`. `AlpacaPaperBroker` adapts Alpaca responses to the engine contract; reads that fail raise `BrokerReadError`. FILL activities are attributed to a COID **only through `order_id`**, using orders seen this session; unmapped fills are never attributed. A by-COID read must return the same COID and BTC/USD. `paper_broker()` is the only way to construct it |
| `sl_pt_001i/live_market.py` | 74 | Fresh, uncached BTC/USD data from the keyless host. `quote()` must pass the frozen quote-V1 check and **Q1–Q5**. `bar_t()` returns the latest *completed* 1-minute bar from a response passing **V1 and the corrected independent V2**. Any failure raises `MarketDataInvalid` |
| `sl_pt_001i/mode_a.py` | 156 | `smoke` and `run` (§4). Both refuse to start unless the pre-flight was `PREFLIGHT_PASS` from a **live** read-only run, the typed `--adopt-policy-digest` equals the report's digest, and the policy rebuilt from the recorded account and asset matches it. `run` also needs `--live --paper-orders-authorized` (D13). `smoke` uses a GET-only broker view: a submit there is `NOT_SENT` by construction |

**Engine changes (`lifecycle.py`, +130/−39):**
- **Absence never releases by itself (§3).** `resolve_ambiguous` now ends in `ABSENCE_EVIDENCED`: 3 consecutive 404s spanning at least 60 s, absence from a complete listing, and unchanged broker state. The reservation stays held and exposure shows `UNRESOLVED`.
  - Release requires `release_absent(coid, founder_ack)`, which **re-verifies** at release time: a fresh 404, a fresh listing and broker state.
  - If the order has appeared by then, it is settled instead.
- **Positive fill verification.** If the venue's `filled_qty` exceeds the fills reconstructed so far, the order goes to `SETTLING` (journaled `FILLS_PENDING`), with the reservation held. Fills are re-read up to `fill_verify_attempts` (6) times.
  - After that, the exact-match rule halts as before.
  - A decrease still halts at once.
- **Fail-closed reads.** A broker read failure, an invalid fresh quote (Q1–Q5) or an invalid decision bar (V1/V2) now **kills the authorization before any reservation or send**, where it previously crashed.
- **L-3 baseline.** At authority, the existing order history is recorded. Reconciliation excludes those orders and flags any new unmediated order.
- **Restart (closure review).** An order that was `FOUND` but not `TERMINAL` now restores as AMBIGUOUS instead of being silently closed.
- **Execution-blocking defect found and fixed: `marketable_limit`.** The frozen Stage A `round_limit` rounds a BUY limit **down** from the ask and an EXIT limit **up** from the bid. Whenever the quote is off the price grid, the IOC limit therefore sits beyond the touch and **can never fill**.
  - Mode A now uses BUY = ceil(ask) and EXIT = floor(bid) on the price increment.
  - The R5 band and the request-derived reservation still bound the order.
  - The frozen function is unchanged.

**Other changes:**
- `operational.py` (+33):
  - re-reads `SETTLING` orders;
  - reports absence evidence without acting on it;
  - retries entry up to 3 times only after an engine refusal such as R21 (a decline ends the entry phase);
  - if market data fails, proposes nothing and retries; exposure is never abandoned.
- `broker.py` (+10): adds `BrokerReadError`, plus an optional marketability check in the stub.
- `transport.py` (+14): keeps the raw body and headers for the frozen V1/Q validators. These are never recorded.
- `terminal.py`: the header shows the venue label.

## 2. Targeted regression results

| | |
|---|---|
| New suite `tests_i` | **170/170** on Python 3.12.3 and 3.13.18 (Part 1: 140). New: `test_i4_execution.py` (30 tests) and `fake_alpaca.py` |
| Frozen suite `tests` | **214/214** on both; frozen listing verifies |
| Mutations | **44/44 detected** (`results/mutation_strikeI4.txt`); 12 new for Part 2 |

What the 12 new mutations cover:

| Area | Mutation the tests catch |
|---|---|
| Absence | auto-release on absence; release without re-verification |
| Fills | fill verification skipped; misattributed fills |
| Restart | a restart that closes a FOUND order |
| Limits | non-marketable limits |
| Transport and identity | a transport able to cancel; no instrument identity check on by-COID reads |
| Market data | Q1–Q5 not enforced; V2 not enforced |
| Broker reads | a swallowed read failure |
| Policy | the policy-digest gate removed |

**What the suite demonstrates:**
- **Full Mode A round trip over the fake venue** with Alpaca response shapes: COIDs `SL1I-…`, IOC; result `ROUND_TRIP_COMPLETED`, ending `FLAT`, and **ledger cash and BTC exactly equal to the venue**.
- **Off-grid touch:** the round trip still completes. With the old rounding it would never fill.
- **Fill-activity lag** is verified rather than halted; over-reporting halts after the verification window.
- **Lost response:** contained as AMBIGUOUS, then `FOUND` and settled.
- **Rejections:** a recognised 403 releases the reservation; an unrecognised 403 is contained.
- **Broker read failure:** kill with no POST.
- **Failed fresh quote or failed decision bar:** kill with no order.
- **Smoke test:** declines regardless of what is typed; no order-capable transport is ever constructed (checked at runtime); journal verifies.
- **AST checks:** read-only modules never import `order_transport`, and order-capable construction appears only in `mode_a.py`.

**Samples (synthetic values):**
- `sample_mode_a_FAKE_ALPACA.json` and its `.txt`: a full attended run, including a `FILLS_PENDING` → verified step and the HTTP request list.
- The offline smoke output.

## 3. Remaining execution blockers

**Unverified until live paper contact:** each item below is either confirmed by the pre-flight or smoke test, or shows up as a refusal or halt, never as a silent error.

| Item | Risk if wrong | How it is contained |
|---|---|---|
| FILL activity fields (`order_id`, `qty`, `price`) and lag | fills not attributed, so the order stays SETTLING | verification window, then halt; never released |
| IOC terminal status on paper (`filled` / `canceled`) | settlement shape | a non-terminal status stays OPEN and reserved |
| Crypto fee posting (end of day, BTC on buys) | an L-2 cash or BTC difference **after** posting | detected by reconciliation; accounting finality stays open |
| Paper rejection codes 40310000 / 42210000 | misclassification | unrecognised codes are contained as AMBIGUOUS |
| Positions symbol `BTCUSD` | identity | anything else is refused (`btc_position`) |
| BTC/USD `price_increment` and `min_order_size` | size and limit grid | read and frozen from the live pre-flight |
| Clock skew on the Founder machine vs venue quote time | R4 kills (stale or future quote) | pre-flight reports quote age; smoke test shows it |

**Governance blockers:** D2, D8, D9, D11, D13 and D15, in §5 below.

**Known limits, not blockers:**
- **R21 supersession:** the decision bar changes every minute, so an approval that crosses a minute boundary is killed and re-proposed, up to 3 times. A typed approval takes seconds.
- **Approver authentication** is still unverified [UNV]: anyone at the console can type the token.

## 4. Exact commands (Windows PowerShell)

**A. Offline (authorised now): apply, regress, dry-run the smoke test.** Save `EAR-0008_strikeI4_part2_order_path.patch` to Downloads first.

```powershell
cd $HOME\Sentinel_EAR
git status --short
git log --oneline -1
git am "$HOME\Downloads\EAR-0008_strikeI4_part2_order_path.patch"
git rev-parse "HEAD^{tree}"
cd harness
py -3.12 -B -I -m unittest discover -s tests_i
py -3.12 -B -I -m unittest discover -s tests
$fx = "tests_i\results\sample_preflight_report_FIXTURE.json"
$d = (Get-Content $fx -Raw | ConvertFrom-Json).proposed_policy.digest
"x" | py -3.12 -B -m sl_pt_001i.mode_a smoke --preflight-report $fx --adopt-policy-digest $d --journal-dir "$HOME\sentinel_preflight" --offline-fixture tests_i\fixtures\preflight_offline.json
```

What to expect:
- `git status --short` prints nothing, and `git log` shows `12bc584`.
- The tree check prints the tree hash given in Claude's message.
- The two suites end `Ran 170 tests ... OK` and `Ran 214 tests ... OK`.
- The smoke dry-run ends `SMOKE_DECLINED`.

**B. Live read-only pre-flight (D11).** This is unchanged from EAR-0005 and needs paper keys.

```powershell
cd $HOME\Sentinel_EAR\harness
$env:APCA_API_KEY_ID = Read-Host "Alpaca PAPER key id"
$s = Read-Host "Alpaca PAPER secret" -AsSecureString
$env:APCA_API_SECRET_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s))
py -3.12 -B -m sl_pt_001i.preflight check --live-read-only --out "$HOME\sentinel_preflight"
```

**C. Bounded smoke test (D15, separately authorised).** Run it in the same window as B, with the keys still set. It makes paper **reads** and keyless data reads, gives one real-data render and one proposal, and declines whatever is typed. No order can be sent.

```powershell
$rep = Get-ChildItem "$HOME\sentinel_preflight\check_*\preflight_report.json" | Sort-Object LastWriteTime | Select-Object -Last 1
(Get-Content $rep.FullName -Raw | ConvertFrom-Json) | Select-Object verdict, source
(Get-Content $rep.FullName -Raw | ConvertFrom-Json).proposed_policy | Format-List status, digest, mode_a_q_btc, mode_a_reservation_usd_at_ask
$adopt = Read-Host "Paste the policy digest you ADOPT (D2)"
py -3.12 -B -m sl_pt_001i.mode_a smoke --preflight-report $rep.FullName --adopt-policy-digest $adopt --journal-dir "$HOME\sentinel_preflight" --live
Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY; Remove-Variable s
```

If `$rep` points at an offline-fixture report, `--live` refuses it; only a live `PREFLIGHT_PASS` report is accepted. **Send back** the new `mode_a_smoke_*` folder's `smoke_result.json`, `smoke_terminal.txt` and `SHA256SUMS.txt`.

**D. Attended Mode A, the first paper round trip (D13; do not run before it is authorised).** Same key setup, then:

```powershell
py -3.12 -B -m sl_pt_001i.mode_a run --preflight-report $rep.FullName --adopt-policy-digest $adopt --journal-dir "$HOME\sentinel_preflight" --live --paper-orders-authorized
```

How the run goes:
1. Each proposal is rendered with its size, limit, estimated fee, reservation and a 90-second window.
2. Type exactly `APPROVE <12 hex>` to submit; anything else declines.
3. After the entry fills, the run holds for 120 seconds, then proposes the exit. Every exit attempt needs its own approval.
4. Unresolved exposure is never abandoned: exits keep being offered, up to 10 attempts. Anything AMBIGUOUS stays reserved until you record `release_absent`.

**Send back** `run_result.json`, `run_terminal.txt`, `journal.jsonl` and `SHA256SUMS.txt`.

## 5. Required Founder decisions

| ID | Decision | Needed for |
|---|---|---|
| D11 | Network authorisation for the live read-only pre-flight (B) | everything below |
| D2 | Adopt the policy derived from the account (typed digest; R7 = min($150, 5% of equity), etc.) | C, D |
| D15 | Authorise the bounded smoke test (C) | before D |
| D8 | Dust: does acknowledged dust permit a new entry, or is strict FLAT required? The engine currently permits it after `DUST_ACK` | D (the second round onward) |
| D9 | FD v5 source-access supersession for `sl_pt_001i` (PROPOSED record filed) | review provenance |
| D16 | Accept the `marketable_limit` correction: BUY ceil(ask), EXIT floor(bid) | D |
| D17 | Accept the absence rule: reservations held until Founder `release_absent` | D |
| D13 | Paper-order authorisation for attended Mode A | D |
| D10 | Push EAR-0008 | review |

Separate, and **not** on this path: D12, D12a and D14 (scan, follow-up and horizons).

## 6. Shortest path to the first completed paper round trip

1. **A** on Windows: two `Ran … OK` lines plus `SMOKE_DECLINED`.
2. **D11, then B:** must return `PREFLIGHT_PASS`. Any FAIL is reported as recorded, with no workaround.
3. **D2, D15, D16, D17, then C:** a live render and a declined proposal. Check the quote age, decision-bar time, size and reservation.
4. **D13, then D:** one entry at the smallest exitable size, a 120-second hold, one exit. The target is about 15 minutes.
   - The expected milestone is `ROUND_TRIP_COMPLETED`, with exposure `FLAT` or `DUST`.
   - Otherwise `ROUND_TRIP_INCOMPLETE`, with the unresolved state reported.
   - No strategy-performance claim either way.
5. Claude reviews the returned journal against the venue: L-1 to L-3, fills, fee posting the next day, and the closure record.

No new code is required for steps 1–4. The D12 scan can run at any point and is independent of this path.
