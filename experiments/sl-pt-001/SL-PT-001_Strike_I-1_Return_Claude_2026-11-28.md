# SL-PT-001 Strike I-1: return package

**Dispatch:** Sentinel Intraday Strike I-1 (Founder → Claude; CC GPT, independent reviewer) | **Author:** Claude | **Date:** 2026-11-28
**Authorised scope used:** local implementation and offline testing only. No credentials, broker connectivity, live market data, paper orders, push or expenditure.
Labels: [OBS] observed · [COMP] computed and reproducible · [DER] derived · [UNV] unverified · [PROP] needs Founder adoption.

## 1. Baseline

- **Repository:** `skyhacker156/Sentinel_EAR`, **base `28d1cea`** (origin/main, M1 seed reveal).
- Strike I-1 sits on top of the unpushed supersession-plan commit (patch `EAR-0001`), as patch `EAR-0002`.
- **Frozen campaign untouched [COMP]:** `sha256sum -c harness/HARNESS_LISTING_run-stage-a-1.txt` passes for every file. No file under `harness/sl_pt_001/`, `harness/tests/` or `experiments/sl-pt-001/chain/` is modified.

## 2. Files created (nothing modified)

| Path | Purpose |
|---|---|
| `harness/sl_pt_001i/broker.py` | Paper-only endpoint guard; Alpaca paper request builder (default transport refuses all I/O); offline `StubBroker` |
| `harness/sl_pt_001i/ledger.py` | Typed exposure and position ledger (R4.2i §8.2–8.6) |
| `harness/sl_pt_001i/journal.py` | Append-only, hash-chained, fsynced journal (durable pre-send intent) |
| `harness/sl_pt_001i/lifecycle.py` | Policy P-1.0 draft; entry and exit proposals; single-use approval; pre-send checks; submit; outcomes; reconciliation; closure |
| `harness/sl_pt_001i/operational.py` | Mode A OPERATIONAL_TEST runner |
| `harness/sl_pt_001i/v1v2.py` | V1/V2 correction (wrapper over the frozen function) |
| `harness/sl_pt_001i/radar.py` | Sentinel Crypto Radar v0.1 cross-sectional scanner |
| `harness/sl_pt_001i/opportunity.py` | Structured opportunity record; no-future replay feed |
| `harness/tests_i/*` | 38 tests, sample generator, results |
| `harness/SHA256SUMS_strikeI1.txt` | Hashes of all new code and tests |

## 3. Reused versus new

- **Reused unchanged** (imported from frozen `sl_pt_001`):
  - exact arithmetic and rounding (`floor_to`, `ceil_cent`, `round_limit`, `to_decimal_string`);
  - RFC 8785 canonical JSON and SHA-256 (`jcs_bytes`, `sha256_hex`);
  - strict JSON parsing and the bars-response check (`parse_json_tokens`, `check_bars_response`, which is wrapped).
- **Available, not yet wired:** the SMA-20/50 indicators and crossover in `decide.py` (the radar computes its own 5-minute SMA flag for ranking), and `market.py` (needed for live wiring, §9 B4).
- **New:** everything in §2. The fast path is fully deterministic. No model call exists anywhere on the execution path, and SITF has no code path into it.

## 4. V1/V2 correction [OBS + DER]

- **Defect:** frozen `check_bars_response` initialises V2 to NOT_EVALUATED and returns early on every V1 failure.
- **Evidence:** `experiments/sl-pt-001/chain/events.jsonl` **seq 16** (run-stage-a-1) records V1 = FAIL, V2 = NOT_EVALUATED (DATA_INVALID). That violates R4.2i §4.7 (only V3–V11 depend on V1 and V2), TER-1 "V1/V2 both evaluated", and the auditor rule `'V1/V2 must evaluate'`.
- **Correction:** when a response exists, V2 is evaluated independently. PASS iff the body parses as strict JSON with `next_page_token` exactly null; otherwise FAIL, fail-closed.
- **Test results:**
  - The defect is reproduced against the frozen function.
  - Six V1-failure shapes now give V2 PASS or FAIL.
  - The V1-pass path is byte-identical to the frozen function.
- **Status:** the identification is DERIVED. The M1 audit verdict is not in the repo, so the **Founder must confirm** this is the correction the audit found.

## 5. Offline broker lifecycle results [COMP]

**26 lifecycle tests pass** (Python 3.12 and 3.13; `tests_i/results/sandbox_strikeI1_py3.1x.txt`):

| Area | Verified |
|---|---|
| Paper-only enforcement | `api.alpaca.markets`, `data.alpaca.markets`, http, port 8443, PATCH, a non-allowlisted path, a look-alike host and userinfo URLs are all refused; the guard runs **before** transport (transport spy never called); the default transport refuses I/O; secrets redacted |
| Ledger | Reservation from cumulative fills (worked: R = $100.25, outstanding = R − floor_cent(Q_f·L·1.0025)); idempotent fill id; over-fill and cumulative decrease → **halt**; single unreleased reservation; R6 cash check |
| Approval | Token bound to the proposal hash; wrong token, late (> 90 s), reused or cross-proposal approval refused |
| Pre-send | Stale quote (R4), band (R5), superseded bar (R21), equity gate (R12), R7 cap, EXIT while flat (R15). Every kill is journalled and **nothing reaches the venue** |
| Durable intent | SEND_INTENT is on disk when submit is called (spy); NOT_SENT when δ_send is exceeded (reservation released, no venue call) |
| Identity and duplicates | COID derived from a single-use approval; second execute refused; venue duplicate COID → 422 → refused |
| Fill outcomes | FULL, PARTIAL (half held, reservation released), ZERO (IOC cancel), REJECTED; duplicate fill event applied once; venue-reported decrease halts every later order |
| AMBIGUOUS | Timeout after acceptance → blocks every new order (R16) → resolved by **original COID only**, no resubmission; timeout before acceptance → NOT_FOUND, released |
| Reconciliation | L-1 request = intent; L-2 cash, BTC and open orders exact against the venue; L-3 every venue order ↔ a known COID |
| Closure | `operationally_closed: yes` with `accounting_final: no` (fees post end of day); journal tamper detected; restart re-flags an unresolved intent as AMBIGUOUS |
| Mode A | Round trip within 15 min; zero-fill exits retried until flat; a declined exit is reported as `unresolved_exposure: yes` and never abandoned |

Sample: `tests_i/results/sample_mode_a_STUB.json`. Journal sequence: PROPOSAL, APPROVAL, SEND_INTENT, ORDER_ACK, FILL, TERMINAL (×2), RECONCILE, CLOSURE. The chain verifies.

## 6. Scanner results [COMP]

**12 tests pass** (radar 5, replay and record 3, V1/V2 4):
- universe discovery is data-driven, with reasons;
- every eligible symbol is either shortlisted or carries an exclusion reason;
- the score equals the sum of its listed components;
- output is deterministic;
- NO_OPPORTUNITY is valid (flat market; BTC reference missing);
- requests are batched (250 symbols → 3 batched bar requests + 3 batched quote requests);
- replay hides unfinished bars, refuses future access and runs 40 minutes of history in milliseconds.

**Representative synthetic output** (`tests_i/results/sample_scan_SYNTHETIC.json`; synthetic fixture, not market data):
- **Shortlist:**
  - UNI/USD: score 3.55, MOMENTUM (momentum +1.43, accel +0.70, RS +0.37, rel-vol +0.31, cost +0.74 z)
  - AVAX/USD: score −2.08, PULLBACK
- **Exclusions:**
  - BTC/USD: cost burden 1.65 > 1.00, no setup
  - ETH/USD: cost burden 1.21
  - WIDE/USD: spread > 50 bps
  - THIN/USD: liquidity < $2,000
  - STALE/USD: stale quote
  - GAPPY/USD: grid gap
  - NOTRADE, OLD, BTC/USDT, AAPL: venue eligibility
  - DOGE, LINK, SOL: no setup
- Only two candidates qualified. The scanner returns up to five and never pads the list.

**Economic observation [DER, synthetic]:** an IOC limit at the touch pays taker fees. 25 bps per side (tier 1, documented) plus spread is **about 52 bps per round trip**. At BTC-like synthetic volatility that is **1.65× the 30-minute realised move**. Unless real BTC volatility is higher, maker execution lowers fees, or the volume tier changes, short-horizon BTC round trips start materially behind costs. This must be measured on real data before any Mode B claim.

**Representative opportunity record** (`tests_i/results/sample_opportunity_record_SYNTHETIC.json`) contains:
- `opportunity_id`, `observation_group` (correlated same-scan records), `data_class: SYNTHETIC_TEST`, information cutoff;
- universe, indicators, rank, components and `ranking_method: radar-0.1`;
- SITF `NOT_AVAILABLE`, model identity null, `founder_decision: NONE`, execution `NOT_EXECUTED`;
- horizons 5/15/30 `PROPOSED - NOT FROZEN`, estimated cost 52 bps, `result_kind: HYPOTHETICAL`, `verification_status: UNVERIFIED`, limitations listed.

## 7. Longitudinal invariants: formal versus methodological

**Implemented as formal checks:**

| # | Invariant | How it is enforced |
|---|---|---|
| 1 | Intelligence is not execution authority | The lifecycle has no SITF input; the radar has no order interface |
| 5 | Originals are not rewritten | Frozen listing check; append-only hash-chained journal; tamper detection |
| 7 | Provenance is retained | `data_class`, information cutoff, `verification_status`, limitations on every record |
| 8 | Operational failures are distinct from analytical ones | AUTHORIZATION_KILLED, AMBIGUOUS and HALT are journal events; radar exclusions are analytical |

**Held as methodological principles, not code:** 2, 3, 4, 6, 9, 10.

## 8. Remaining defects and limitations

1. **Restart recovery is partial:** an unresolved intent is re-flagged AMBIGUOUS (which blocks orders), but the ledger is not rebuilt from the journal. After a restart, reconcile from the broker before resolving.
2. **The stub models IOC partial fills** as terminal `canceled` with filled_qty > 0. The real paper behaviour, fill field names and the fee fields in the activities API are [UNV].
3. **Increments and minimum are [UNV]:** draft price increment 0.01, P-0.2 carried "1"; qty and min 0.0001. They are set at pre-flight.
4. **Reference capital $3,000 versus the paper account:** L-2 requires the ledger to equal the broker exactly, so the ledger must open from the account's actual cash. The equity gate (R12 = $2,700) **fails a $500 paper account**.
5. **L-3 against Alpaca** needs a closed-and-open order listing (`status=all`). The stub checks its internal list.
6. **Approver authentication [UNV]:** anyone at the console can type the token.
7. **Radar:** floats (analytics only); thresholds and weights [PROP]; synthetic fixtures only; the AVAX pullback ranks low because the weights favour momentum, which is disclosed, not tuned.
8. **Not built (deferred per §10):** P2 console, P3 automatic outcome reconstruction, P4 SITF comparison (A/B/C design retained, not implemented), live data adapter.

## 9. Exact blockers before paper-account pre-flight

| ID | Blocker | Owner |
|---|---|---|
| B1 | Adopt the supersession plan (FD-I1..I11) and confirm the V1/V2 correction (D1) | Founder |
| B2 | Authorise **read-only** paper connectivity; paper keys as environment variables on the operating machine | Founder |
| B3 | A real HTTPS transport for `AlpacaPaperClient` (stdlib `http.client`, guard first, no redirects), not written by design | Claude, next strike |
| B4 | Live wiring: Stage A `market.py` bars and quote → V1/V2 (corrected) / Q1–Q5 → `Quote` and `bar_t` | Claude |
| B5 | Pre-flight script: account (1×, shorting off, crypto active, cash), BTC/USD asset metadata, open orders empty, unknown COID → 404 | Claude |
| B6 | Windows run of `tests_i` and `tests` on the Founder machine | Founder |
| B7 | Push of patches EAR-0001/0002 (not authorised here) | Founder |

## 10. Founder decisions required before the first operational paper round trip

| ID | Decision |
|---|---|
| D1 | Confirm the V1/V2 correction (§4) is the M1-audit finding |
| D2 | Capital basis: ledger opens from paper account cash; reference capital $3,000 drives caps. Keep R7 $150 / R8 $300 / R12 $2,700, or rescale |
| D3 | Mode A parameters: venue-minimum size, 120 s hold, 15 min timeout, up to 5 exit attempts |
| D4 | Accept taker-cost IOC execution for Mode A (about 0.5% of a minimum-size notional, a few cents) |
| D5 | Typed single-use token `APPROVE <12 hex of proposal hash>` as the manual authorisation |
| D6 | Radar v0.1 thresholds, weights and the cost-burden basis (30-min realised vol ≤ 1.0); freeze horizons 5/15/30 before prospective outcomes |
| D7 | Authorise the read-only pre-flight strike (B3–B5), then Mode A on paper |

**Claim boundary:** offline stub results only. They establish nothing about Alpaca paper behaviour, market opportunity or profitability.
