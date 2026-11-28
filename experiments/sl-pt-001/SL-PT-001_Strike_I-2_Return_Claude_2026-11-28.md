# SL-PT-001 Strike I-2: return package

**Dispatch:** Intraday Strike I-2 (Founder via GPT review) | **Author:** Claude | **Date:** 2026-11-28
**Scope used:** local implementation and offline testing only. No credentials, connectivity, orders, push or expenditure.
Labels: [OBS] observed · [COMP] computed and reproducible · [DER] derived · [UNV] unverified · [PROP] needs Founder adoption.

## 0. Series and preservation

Patch series on `28d1cea` (origin/main), applied in order:

| Patch | Commit | Content |
|---|---|---|
| EAR-0001 | M1 disposition record | **FAILED**, seq 16 V1/V2 nonconformance (D1). **Placed first**, before any supersession |
| EAR-0002 | Supersession plan | Unchanged from the earlier patch, re-based |
| EAR-0003 | Strike I-1 | Unchanged, re-based |
| EAR-0004 | Strike I-2 | This return |

Frozen campaign: `sha256sum -c harness/HARNESS_LISTING_run-stage-a-1.txt` passes. Nothing under `harness/sl_pt_001/`, `harness/tests/`, `chain/`, `runs/` or `audit-scopes/` is modified.

## 1. Implementation diff (minimal)

- **Modified:** `broker.py`, `ledger.py`, `lifecycle.py`, `operational.py`, `opportunity.py`, `radar.py` in `harness/sl_pt_001i/` (I-1 package only): 504 insertions, 179 deletions.
- **New:** `acquisition.py` (G11), `terminal.py` (console), `tests_i/test_terminal.py`, new G-class falsifier tests, mutation and regression logs, samples, `SHA256SUMS_strikeI2.txt`.
- Package total: about 1,500 lines.

## 2. Finding-by-finding closure

| Finding | Correction | Direct falsifier (all pass) | Mutation check [COMP] |
|---|---|---|---|
| **I1-G01** no release on one 404 | NOT_FOUND only with ≥ 3 consecutive 404s spanning ≥ 60 s, **and** the COID absent from the full order listing, **and** broker cash/position unchanged against the ledger. Otherwise PENDING (reserved, blocking) | single 404 then FOUND; count requirement independent of span; listing contradiction stays PENDING | count = 1, count = 2, span = 0: all **DETECTED** |
| **I1-G02** venue fills > local | `require_cumulative`: venue cumulative ≠ reconstructed Q_f in **either** direction → HALT, no release, all orders refused | over-report halts with the reservation unreleased; decrease halts | **DETECTED** |
| **I1-G03** dust is not flat | `position_state`: FLAT iff held = 0; DUST if 0 < held < minimum; EXPOSED otherwise. Closure `operationally_closed` only when FLAT; dust amount reported | BTC-denominated buy fee leaves DUST, closure "no"; dust blocks entry until an exact, evidence-cited acknowledgement | **DETECTED** |
| **I1-G04** recorded authorization only | `Authorization` objects are created only by `approve()` and held in a registry; one per recorded proposal; KILLED and CONSUMED are terminal | fabricated authorization refused (no venue call); killed one cannot be retried with a fresh quote; consumed one not reusable; unrecorded proposal refused | registry skipped, killed reusable: both **DETECTED** |
| **I1-G05** restart needs reconciliation | Engine starts **SUSPENDED**. `resume_authority()` requires no AMBIGUOUS, no open broker order and no reservation, then restores the ledger **from broker values** (journalled) | new engine refuses to send; restart with an unresolved intent refuses authority; an external broker change is adopted, not stale local state | **DETECTED** |
| **I1-G06** flat-before-entry, exact reservation, all limits | BUY requires FLAT or acknowledged DUST; R recomputed from the **request body** must equal the proposal R; R6, R7, R8, R12, R17, R19 (session/day), R20 enforced at pre-send | EXPOSED blocks entry; tampered R killed; session cap, daily loss stop, entry cutoff; stale, band, superseded bar, broker-mismatch and equity gate | **DETECTED** |
| **I1-G07** rejection vs uncertainty | `classify_submit`: 200 + id + status → ACCEPTED; 400/403/422 + message → REJECTED (definitive, released), **except** a duplicate-COID 422, which means the order exists → UNCERTAIN; 5xx, 429, malformed → UNCERTAIN (AMBIGUOUS); failure before any byte → NOT_SENT | 422 releases; 500 and malformed are AMBIGUOUS and later FOUND as filled; connection refused → NOT_SENT; duplicate-COID → AMBIGUOUS | **DETECTED** |
| Blocking-call ordering | Broker reads first, then a **freshly fetched** quote, then the clock; final expiry, freshness and δ_send gate immediately before submit | expiry crossed during a slow broker read → killed, no submit; call order broker → quote verified | — |
| **I1-G08** cutoff in scanner | `clean_observations`: only bars completed by the cutoff and quotes stamped ≤ cutoff; later ones rejected and counted; invalid values, ordering and duplicates → NO_VALID_DATA; cutoff > now refused | future bars and quotes rejected; the in-progress bar is never used; four invalid shapes | **DETECTED** |
| **I1-G09** time-indexed replay quotes | Quotes are a per-minute series stamped 5 s after each bar close, keeping per-symbol conditions. The feed returns the latest quote ≤ cursor | no quote after the cursor; the first quote is invisible before it exists | — |
| **I1-G10** complete population | Every listed asset carries a status (INELIGIBLE, NO_VALID_DATA, EXCLUDED, RANKED), reasons and computed metrics. `ranked` is complete; `shortlist` is the top 5 for display | population = asset list; > 5 ranked with 5 displayed; contiguous ranks | — |
| **I1-G11** acquisition design | `acquisition.py`: explicit [start, end) intervals, batched requests, `next_page_token` pagination with a page cap (INCOMPLETE, not truncated), cross-page dedup, per-symbol completeness (COMPLETE / PARTIAL / EMPTY with gaps, duplicates, off-grid) | plan intervals; 2-page merge with 1 duplicate; page cap; completeness statuses | — |
| Coverage vs opportunity | `result` ∈ OPPORTUNITIES / NO_QUALIFYING_OPPORTUNITY / **INSUFFICIENT_COVERAGE** (no BTC reference or valid coverage < 50% [PROP]) | each outcome constructed; the terminal labels it | — |
| D1 V1/V2 correction | Preserved unchanged, with its regression tests | 4 tests | correction disabled: **DETECTED** |

**Also closed (found during G03/G06):** with BTC-denominated buy fees, buying exactly the venue minimum (0.0001) leaves 0.00009975 BTC, which **cannot be sold**. Mode A now sizes the entry to the smallest **exitable** quantity, `ceil((min / (1 − f)), increment)` = 0.0002 BTC (about $10 at $50k).

## 3. Executed targeted regression

`tests_i/results/mutation_strikeI2.txt`: **12 of 12** re-injected defects detected by their targeted falsifiers (G01×3, G02, G03, G04×2, G05, G06, G07, G08, V1/V2).
**My own test gap, disclosed:** the first mutation run found that the G01 count rule had no independent test; the span rule was masking it. A dedicated test was added and the mutation re-run.

## 4. Full regression [COMP]

| Suite | Python 3.12 | Python 3.13 |
|---|---|---|
| `harness/tests_i` (new) | **68/68 OK** | **68/68 OK** |
| `harness/tests` (frozen Stage A) | **214/214 OK** | **214/214 OK** |

Run with `-B -I`; ResourceWarnings treated as errors. Logs: `tests_i/results/sandbox_strikeI2_*`.

## 5. Representative offline terminal output

`tests_i/results/sample_terminal_mode_a_STUB.txt` is a scripted, attended Mode A on the stub. Excerpt:

```
 SENTINEL INTRADAY TERMINAL  |  OPERATIONAL_TEST  |  PAPER (STUB, OFFLINE)
 2026-11-30 00:53:30Z  |  order authority: ACTIVE
[UNIVERSE] eligible 11  valid 9 (82%)  future obs rejected 0  result: OPPORTUNITIES
  1  UNI/USD       MOMENTUM             3.55      52.0    0.53        2.0
[SELECTED] execution instrument: BTC/USD  |  radar top observation: UNI/USD (no execution 
           authority)
[POSITION] FLAT  held 0 BTC  cash $3000  reserved $0 / 0 BTC
[PROPOSAL] BUY 0.0002 BTC/USD @ limit 50010  IOC  reason E0_ENTRY
           notional $10.00  est. taker fee $0.0250  half-spread $0.0010  reservation $10.03
[CONTROLS] type 'APPROVE a9db5c2e909a' to approve; anything else declines
[CLOSURE] operational: yes (FLAT)  accounting final: no (fee posting (end of day) and L-2 fee check)
[SITF] observer not connected (no authority)
```

Journal: ENGINE_START, AUTHORITY_ACTIVE, PROPOSAL, AUTHORIZATION, SEND_INTENT, ORDER_ACK, FILL, TERMINAL (×2), RECONCILE, CLOSURE. The chain verifies.

## 6. Complete scanner-population record

- **Files:** `sample_scan_population_SYNTHETIC.json`, and its forward-observation child `sample_scan_population_outcomes_SYNTHETIC.json` (`parent_record_id` link; the original is not edited).
- **Source:** time-indexed replay of a synthetic fixture.
- **All 15 listed assets:**

| Status | Assets |
|---|---|
| RANKED | AVAX/USD #1, SOL/USD #2 |
| EXCLUDED | BTC/USD (cost burden 1.47), ETH/USD (1.16), WIDE/USD (spread), THIN/USD (liquidity), DOGE, LINK, UNI (no setup) |
| NO_VALID_DATA | GAPPY/USD (grid gap), STALE/USD (stale quote) |
| INELIGIBLE | AAPL, BTC/USDT, NOTRADE/USD, OLD/USD |

- **Outcomes:** 5/15/30-minute outcomes are recorded for **every member with a reference price, rejected ones included**. They are labelled HYPOTHETICAL, gross and net of estimated cost; ineligible members are NOT_APPLICABLE.
- `threshold_status: EXPLORATORY`; horizons `PROPOSED - NOT FROZEN`. **These observations must not be used both to tune thresholds and to claim effectiveness.**

## 7. Exact requirements for the read-only paper pre-flight

**Build (Claude, next strike):**
- **P1:** a stdlib `http.client` transport with the guard first, no redirects or proxies, timeouts that map to TransportNotSent / TransportUncertain, and secrets redacted in artifacts.
- **P2:** a pre-flight **read-only mode** that refuses POST and DELETE structurally.
- **P3:** the pre-flight script.

**Calls, each response stored with its hash:**
1. `GET /v2/account`: status, crypto_status, trading_blocked, account_blocked, multiplier, shorting_enabled, **cash**, equity.
2. `GET /v2/assets/BTC%2FUSD`: status, tradable, **min_order_size, min_trade_increment, price_increment**.
3. `GET /v2/positions`, expected empty. If not, record it, and authority stays SUSPENDED.
4. `GET /v2/orders?status=open`, expected `[]`.
5. `GET /v2/orders?status=all`, recorded as the L-3 baseline.
6. `GET /v2/orders:by_client_order_id` for a never-used COID, expected 404.
7. `GET /v2/account/activities/FILL`: response shape and fee field names (closes the UNV in limitation L2).
8. Keyless `data.alpaca.markets` BTC/USD bars and latest quote.

**Pass criteria:**
- crypto ACTIVE, not blocked, multiplier 1, shorting off;
- metadata written into P-1.0 and frozen;
- no positions and no open orders;
- the never-used COID returns 404;
- `resume_authority()` succeeds from the recorded values.

**Bounded smoke test** (replaces the two-hour dry session): pre-flight, one terminal render from live keyless data, and one proposal that is declined. No order.

## 8. Reconciled Founder decision record

| ID | Item | Status |
|---|---|---|
| D1 | V1/V2 correction = run-1 seq 16 nonconformance | **CONFIRMED** (Strike I-2 §2); recorded in EAR-0001 |
| M1 | M1 FAILED disposition recorded before supersession | **RECORDED**, EAR-0001 (Founder to confirm the transcription) |
| **D2** | **Capital and equity-gate discrepancy** (below) | **OPEN, blocking** |
| D3 | Mode A: smallest exitable size (0.0002 BTC), 120 s hold, 15 min target, manual approval of every exit attempt, ≤ 10 exit attempts then report unresolved exposure | PROPOSED |
| D4 | Accept IOC taker cost (≈ $0.05 round trip at Mode A size) | PROPOSED |
| D5 | Typed single-use token `APPROVE <12 hex>` | PROPOSED |
| D6 | Radar v0.1 thresholds and weights, exploratory; coverage minimum 50%; horizons 5/15/30 to freeze before prospective outcomes | PROPOSED |
| D7 | Authorise the pre-flight strike (§7), then Mode A on paper | OPEN |
| **D8** | **Dust policy:** acknowledged dust permits entry, or require FLAT strictly. Under BTC-fee buys, strict FLAT allows exactly one round trip | **OPEN** |
| **D9** | **FD v5 conflict:** "GPT is not to be shown harness code" still stands, yet GPT reviewed the `sl_pt_001i` code (I1-G findings). Record an explicit supersession limited to `sl_pt_001i`, or restate the restriction | **OPEN** |
| D10 | Push authorisation for EAR-0001..0004 | OPEN |

**D2, capital discrepancy:**
- The policy uses reference capital **$3,000**, with R7 $150, R8 $300 and an equity buy gate (R12) of **$2,700**.
- The paper account you created holds **$500** (SL-PT-001 record).
- L-2 requires the ledger to equal the broker **exactly**, so the ledger opens from the account's real cash, and R12 would **reject every BUY**.

**Options:**
- **(a)** Reset or fund the paper account to $3,000, if Alpaca paper permits it [UNV]; check at pre-flight. Keeps the dispatch's $3,000 premise.
- **(b)** Keep $500 and restore the P-0.2 values ($150 / $300 / $450). Mode A is unaffected (about $10).
- **(c)** A sub-allocated ledger inside a larger account. **Not supported:** it breaks exact L-2.

**Recommendation:** (a) if pre-flight confirms the balance can be set; otherwise (b).

## 9. Exact remaining blockers to the first paper round trip

1. **D2**, **D8** and **D9** decided; the M1 record confirmed; EAR-0001..0004 pushed (D10).
2. Windows run on the Founder machine: `py -3.12 -B -I -m unittest discover -s harness\tests_i` (68) and `-s harness\tests` (214).
3. Pre-flight strike built (§7 P1–P3) and **authorised** (D7). Paper keys set as environment variables on the operating machine.
4. Pre-flight passes; P-1.0 increments and minimum frozen from it.
5. **Live wiring:** Stage A `market.py` bars and quote → corrected V1/V2 + Q1–Q5 → `Quote` and decision bar in the terminal.
6. Bounded smoke test passes.
7. **Separate authorisation for paper orders**, then attended Mode A: one entry, manual exit approvals, reconcile, closure.

## 10. Limitations kept visible

- The stub models IOC partial fills as terminal `canceled`; paper behaviour [UNV].
- Fees post end of day, so accounting finality stays open after operational closure.
- Approver authentication [UNV]: anyone at the console can type the token.
- Radar uses floats and exploratory thresholds on synthetic data only.
- The A/B/C comparative design is retained as a hypothesis, not implemented, and not a dependency.
- The observed 52 bps taker round-trip cost against 30-minute volatility remains the main economic risk for Mode B.
