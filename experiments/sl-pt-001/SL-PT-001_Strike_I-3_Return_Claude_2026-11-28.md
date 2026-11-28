# SL-PT-001 Strike I-3 Return: Read-Only Pre-flight, I2-G Corrections, Radar Acquisition

**Date:** 2026-11-28 · **Author:** Claude · **Base:** `8bd1cb0` · **Patch:** EAR-0005 (not pushed)
**Boundary:** No network access was used. No credentials, orders, pushes or expenditure. Every transport test runs on offline fixtures, under a guard that fails the test if a socket connect is attempted. Frozen paths are untouched, and `HARNESS_LISTING_run-stage-a-1.txt` verifies.

## Summary

| | Result |
|---|---|
| New suite `tests_i` | **126/126** on Python 3.12.3 and 3.13.18 (was 68) |
| Frozen suite `tests` | **214/214** on both |
| Mutation check | **23/23 detected** (`results/mutation_strikeI3.txt`) |
| Offline pre-flight | `PREFLIGHT_PASS` on fixture; every request GET, no body |
| Read-only scan | Prepared and run on fixture only. **Not executed live.** |

## 1. Working read-only pre-flight (Front A)

**`sl_pt_001i/transport.py`** is `ReadOnlyTransport`, built on stdlib `http.client`.

- **GET only, structurally.** The single `conn.request(...)` call passes the literal `"GET"` and has no body argument. An AST test asserts this. Neither `transport.py` nor `preflight.py` contains the strings `POST`, `DELETE`, `PUT` or `PATCH`. Neither refers to `AlpacaPaperClient`, `StubBroker`, `Engine`, `submit_order` or `run_mode_a`. Another AST test checks this.
- **Guard first.** `readonly_guard` runs before any connection object exists. It admits only:
  - HTTPS on port 443, with no userinfo;
  - `paper-api.alpaca.markets` on the read paths `/v2/account`, `/v2/positions`, `/v2/orders`, `/v2/orders:by_client_order_id`, `/v2/assets` and `/v2/account/activities`;
  - `data.alpaca.markets` on the crypto bars and latest-quotes paths only.

  `api.alpaca.markets` is refused, and so are look-alike hosts.
- **Credentials.** The transport attaches the key headers itself, and only for the paper host. Credential headers supplied by a caller are refused. Logs carry redacted headers only. No proxy is used, so keys cannot reach a proxy.
- **No redirects.** A 3xx is classified `REDIRECT_REFUSED` and its `Location` is not followed. A test checks that exactly one request is made.
- **Classification:**
  - `UNREACHABLE`: `connect()` failed and nothing was sent;
  - `TRANSPORT_UNCERTAIN`: the failure came after the request began;
  - `INCOMPLETE_RESPONSE`: the body was short against `Content-Length`, an `IncompleteRead` occurred, or the body exceeded 32 MiB;
  - `AUTH_FAILED` for 401 and 403, `NOT_FOUND` for 404, `RATE_LIMITED` for 429;
  - `SERVER_ERROR` for 5xx and `CLIENT_ERROR` for any other 4xx;
  - `MALFORMED`: a 2xx response whose body is not JSON;
  - `OK` otherwise.

  Every response is recorded with its HTTP status, class, body SHA-256 and byte count.

**`sl_pt_001i/preflight.py`** has two subcommands, `check` and `scan`. Each run needs exactly one of `--offline-fixture FILE` or `--live-read-only`.

**`check` makes these calls (plan §7):**
1. account
2. asset `BTC%2FUSD`
3. positions
4. open orders
5. the full order listing (500 rows, truncation flagged)
6. a never-used COID, which must return `NOT_FOUND`; a 401 is not a 404
7. FILL activities
8. the keyless BTC/USD latest quote
9. keyless 15-minute bars, where pagination must be explicitly `COMPLETE`

**Validation and outputs:**
- **Account:** `ACTIVE`, crypto `ACTIVE`, USD, not trading- or account-blocked, multiplier 1, shorting off.
- **Asset:** crypto, active, tradable, and positive `min_order_size`, `min_trade_increment` and `price_increment`.
- **Positions:** checked by instrument identity (`btc_position`).
- **Proposed policy:** derived through `freeze_policy_from_account` and reported as **PROPOSED**, with its digest, the Mode A quantity and the reservation at the ask.
- **Resume test:** `resume_authority()` succeeds when replayed from the recorded values (test `ResumeFromRecordedPreflight`).

**Artifacts** go to a new folder outside the repository. A path inside the repo is refused, and so is a missing key in live mode, both before any I/O. The folder holds the report and `SHA256SUMS.txt`. Account `id` and `account_number` are stored only as SHA-256 prefixes.

## 2. Execution corrections I2-G01..G07 (Front B)

| ID | Correction | Direct tests (`test_i3_corrections.py`) |
|---|---|---|
| G01 | Only **consecutive** 404s count: any other response resets the counter. A listing whose row count reaches the limit is truncated and therefore inconclusive. The listing is fetched with `after = t_intent − 120 s`. | `non_404_resets_consecutive_count`, `truncated_listing_is_inconclusive` |
| G02 | On start the engine rebuilds its state from the journal: authorization states, day and session entry counts (since the last `SESSION_OPEN`), `ROUND_CLOSED` P&L, the open round's starting cash (stored in `SEND_INTENT`), `DUST_ACK`, `LEDGER_HALT`. Every unclosed intent becomes AMBIGUOUS. | 5 restart tests |
| G03 | `Authorization` is frozen. `execute` requires exactly one journal `AUTHORIZATION` body equal to the object passed and to the registry entry. State changes are allowed only from `ACTIVE` to `KILLED` or `CONSUMED`. A policy digest that differs at approval or execution kills the authorization. | 5 |
| G04 | `FLAT` / `SELLABLE` / `DUST` use the minimum and the increment together; `UNRESOLVED` is added at engine level. Operational closure only when `FLAT`. | 3 |
| G05 | The BTC/USD position is identified by instrument, never aggregated. A duplicate row, or a BTC row that is not crypto, is refused. Other instruments are reported, not absorbed. | 2 |
| G06 | Mode A milestone values: `NO_ENTRY`, `ENTRY_UNRESOLVED`, `ROUND_TRIP_COMPLETED` (entry and exit both filled, ending FLAT or DUST, nothing unresolved), `ROUND_TRIP_INCOMPLETE`. | 7 |
| G07 | `REJECTED` only for a recognised (HTTP, code) pair: (403, 40310000) or (422, 42210000). A 4xx without a code is `UNCERTAIN`, so the order stays AMBIGUOUS and its reservation stays held. | 2 |

**Capital (§5):** `freeze_policy_from_account` keeps the research reference at $3,000 and derives limits from the verified account. For a **$500** account:

| Limit | Rule | Value |
|---|---|---|
| R7 | min($150, 5% of equity) | $25 |
| R8 | min($300, 10%) | $50 |
| R12 | 90% of equity | $450 |
| R20 | 3% of equity | $15 |

The Mode A size is 0.0002 BTC, with a reservation of about $18.09 at $90k, so it fits. **R7 binds once BTC is above about $124k.** Pre-flight reports this as a check.

## 3. Scanner acquisition corrections (Front C)

- **Pagination:** `COMPLETE` only when a page carries an explicit `next_page_token: null`. A page without the key is `INCOMPLETE_TOKEN_MISSING`, and `bars_from_alpaca` passes the key through only when it is present.
- **Bar validity:** duplicates with differing values are recorded as conflicts. Conflicts, off-grid or out-of-interval bars, and invalid values each make a symbol `INVALID`, never `COMPLETE`.
- **Scan admission:** the scan admits a symbol's bars only if its batch pagination is `COMPLETE` and the symbol is `COMPLETE` or `PARTIAL`. Otherwise the symbol appears as `NO_VALID_DATA`.
- **Retired helper:** `radar.batched_requests` was interval-insensitive and is removed; a test asserts it is absent. `acquisition.plan` is the only request builder.
- **Unchanged:** the population stays complete (every listed asset is a member), and ranking weights and limits are unchanged.

## 4. Exact Founder commands (Windows PowerShell)

**Step 1 is authorised now:** offline only, with no keys and no network.

```powershell
cd <your Sentinel_EAR folder>\harness
py -3.12 -B -I -m unittest discover -s tests_i      # expect: Ran 126 ... OK
py -3.12 -B -I -m unittest discover -s tests        # expect: Ran 214 ... OK
New-Item -ItemType Directory -Force "$HOME\sentinel_preflight" | Out-Null
py -3.12 -B -m sl_pt_001i.preflight check --offline-fixture tests_i\fixtures\preflight_offline.json --out "$HOME\sentinel_preflight"
```

**Step 2 needs your separate network authorisation:** live read-only pre-flight. The keys are typed in, never printed, and cleared afterwards.

```powershell
cd <your Sentinel_EAR folder>\harness
$env:APCA_API_KEY_ID = Read-Host "Alpaca PAPER key id"
$s = Read-Host "Alpaca PAPER secret" -AsSecureString
$env:APCA_API_SECRET_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s))
py -3.12 -B -m sl_pt_001i.preflight check --live-read-only --out "$HOME\sentinel_preflight"
Remove-Item Env:APCA_API_KEY_ID, Env:APCA_API_SECRET_KEY; Remove-Variable s
```

Send back `preflight_report.json` and `SHA256SUMS.txt` from the new `check_...` folder. They contain no keys and only hashes of the account identifiers.

**Step 3 needs separate authorisation (§5 of the dispatch):** the read-only full-universe scan. Same key setup as step 2, then:

```powershell
py -3.12 -B -m sl_pt_001i.preflight scan --live-read-only --out "$HOME\sentinel_preflight"
```

Notes:
- `-I` is not used with `-m` for the pre-flight, because isolated mode would hide the package.
- Run from `harness\`.
- Artifacts are refused if the output folder is inside the repository.

## 5. Expected first genuine scanner output schema

Files: `scan_report.json`, `terminal_snapshot.txt`, `SHA256SUMS.txt`. Fixture examples are in `tests_i/results/sample_scan_report_FIXTURE.json` and `sample_terminal_snapshot_FIXTURE.txt`.

```
scan_report.json
  version, kind = READ_ONLY_SCAN, source = LIVE_READ_ONLY_PAPER, observed_utc, interval [start, end) (300 x 1Min)
  assets_listed, eligible
  acquisition[]: {symbols[], pagination COMPLETE|INCOMPLETE_TOKEN_MISSING|INCOMPLETE_PAGE_CAP|FETCH_FAILED:<class>,
                  pages, conflicts, invalid, quotes <class>, completeness {symbol: COMPLETE|PARTIAL|INVALID|EMPTY}}
  scan: {version radar-0.1, now_ns, information_cutoff_ns, universe[], coverage{eligible, valid, fraction,
         rejected_future_observations, min_coverage}, result OPPORTUNITIES|NO_QUALIFYING_OPPORTUNITY|INSUFFICIENT_COVERAGE,
         shortlist[<=5], ranked[], population[] {symbol, status INELIGIBLE|NO_VALID_DATA|EXCLUDED|RANKED, reasons[],
         metrics, score, rank, setups[], components, rejected_future_observations}, weights, limits, note}
  population_record: {record_id, data_class PROSPECTIVE_REALTIME, observed_ns, information_cutoff_ns, ranking_method,
         result, coverage, members[] {symbol, status, rank, reasons, score, setups, reference_close, roundtrip_cost_bps,
         outcomes{5,15,30: PENDING|NOT_APPLICABLE}}, horizons_min, horizon_status PROPOSED - NOT FROZEN,
         threshold_status EXPLORATORY, independence_note, evidence_limitations[], verification_status UNVERIFIED}
  requests[] (redacted), responses[] {url, class, http, sha256, bytes, headers, error}
```

`INSUFFICIENT_COVERAGE` is a data-coverage finding. It does not mean no opportunity exists. Nothing in the scan has execution authority.

## 6. Remaining authorisation decisions

| ID | Decision | Status |
|---|---|---|
| D2 | Capital: adopt `freeze_policy_from_account` (percent-of-equity limits, R7 ≤ $150, R8 ≤ $300), with the $3,000 research reference retained | **PROPOSED** (§5 of the dispatch) |
| D8 | Dust: does acknowledged dust permit entry, or is strict FLAT required? The engine currently permits entry after `DUST_ACK`. | OPEN |
| D9 | FD v5 source-access: adopt the limited supersession for `sl_pt_001i` (record filed), or restate the restriction | **PROPOSED** record |
| D10 | Push EAR-0005 | OPEN |
| D11 | Network authorisation for the live read-only pre-flight (step 2) | OPEN |
| D12 | Separate authorisation for one read-only full-universe scan (step 3) | OPEN |
| D13 | Paper-order authorisation for attended Mode A | OPEN, and not requested yet |

## 7. Shortest remaining path to Mode A

1. **Offline check:** step 1 on Windows; send the two `Ran ... OK` lines.
2. **Authorise and run the live pre-flight:** D11, then step 2. It must return `PREFLIGHT_PASS`. Any failure is reported as recorded, with no workaround.
3. **Freeze the policy:** adopt D2 and the reported proposed-policy digest. The real asset increments replace the UNVERIFIED defaults.
4. **Build the order-capable path (next strike; nothing here sends):**
   - an order-capable transport, separate from `ReadOnlyTransport`, that adapts responses to the engine's `_http` dict shape;
   - live wiring of corrected V1/V2 and Q1–Q5 into `Quote` and the decision bar;
   - a bounded smoke test: one live render and one declined proposal, with no order.
5. **Mode A:** D13 authorised, then attended Mode A. One entry at the smallest exitable size; IOC limit; 120 s hold; manual approval of every exit attempt; no abandonment; reconcile; closure. The milestone is reported as `ROUND_TRIP_COMPLETED` or `ROUND_TRIP_INCOMPLETE`.

Steps 1–3 need no new code. D12 (the scan) is independent of Mode A.

## Limitations kept visible

- The Alpaca response shapes in the fixture follow the documentation but are **synthetic**. The live pre-flight is the first observation of the real shapes, the 404 semantics and the fee fields.
- Rejection codes 40310000 and 42210000 come from documentation. A GET-only pre-flight cannot exercise them.
- Direct connection only: a network that requires a proxy will show `UNREACHABLE`.
- Approver authentication is still [UNV], fees post at end of day, and radar thresholds remain exploratory.

## Files

New:
- `sl_pt_001i/transport.py`
- `sl_pt_001i/preflight.py`
- `tests_i/test_i3_corrections.py`
- `tests_i/test_transport_preflight.py`
- `tests_i/preflight_fixture.py`
- `tests_i/fixtures/preflight_offline.json`
- `tests_i/mutate_i3.py`
- FD-v5 supersession record (PROPOSED)

Changed: `lifecycle.py`, `ledger.py`, `broker.py`, `acquisition.py`, `radar.py`, `operational.py`, `terminal.py`, and the existing tests, samples and results. Hashes are in `harness/SHA256SUMS_strikeI3.txt`.
