# ENG-001-A — Consolidated equity data acquisition protocol (Claude)

Sentinel Labs / Subutai / ENG-001-A · 18 December 2026. **Design only.** No implementation, acquisition, spending or execution. HFX-001 economic STOP preserved. Activation NONE.

- **Basis:** MARKET-014-A-E PASS adopted. Founder result SHA-256 `59636a2979b22b3760662430146da22fc8fc188c8afc546da730be0a2bef242a`; code commit `61b10d1d01a858899d53551e76b10ea83c9e7da2`.
- **Established by the probe:**
  - historical SIP bars and quotes on the current (Basic) entitlement, from 6 requests;
  - 390/390 regular minute starts for both SPY and QQQ;
  - 37,838 quotes in one midday minute, across 13 and 14 exchange codes.
- **Scope of that result:** it covers the tested scope only and is not a performance claim.

**Objective:** a reliable, resumable, provenance-complete minute-bar archive with predetermined quote samples, sufficient for realistic transaction-cost estimation for small orders in liquid ETFs. Novelty is not an objective. No outcome inspection or strategy optimization happens at this stage.

## 1. Fixed universe (chosen a priori by liquidity and asset-class coverage, not by data)
Ten ETFs: **SPY, QQQ, IWM, DIA, XLF, XLK, XLE, XLV, TLT, GLD.** Adding or removing a symbol needs a new protocol version.

## 2. Partitions (chronological; never shuffled)
| Partition | Dates (regular sessions) | Status |
|---|---|---|
| Development | 2021-01-04 to 2023-12-29 | Acquire at E1 |
| Validation | 2024-01-02 to 2024-12-31 | Acquire at E1; **outcome-blind until the development protocol is frozen** |
| Sealed holdout | 2025-01-02 to 2026-11-30 | **Not acquired.** Acquire-on-unseal, only after a frozen and hash-pinned analysis protocol is published. That makes contamination impossible, not just forbidden. |
| Excluded | 2026-12-01 onward | Exposed (17 Dec IEX tape, 15 Dec probe); never used |

## 3. Session boundaries
- Regular session in America/New_York, **half-open [09:30, 16:00)**, converted to UTC per date (DST-aware). Early closes are **[09:30, 13:00)**.
- **Session table:** the NYSE published holiday and early-close schedule, encoded statically per year with its source and retrieval date recorded.
- A day whose bar coverage contradicts the table is flagged **SESSION_MISMATCH** and excluded, not repaired.
- Extended-hours bars are retained in raw files but are outside every regular-session statistic.

## 4. Bars (complete, primary dataset)
- **Request:** `GET /v2/stocks/bars`, `feed=sip`, `timeframe=1Min`, `adjustment=raw`, all ten symbols in one request, `limit=10000`.
- **Unit of work:** one calendar month: start at 00:00 ET on the first day, end before 00:00 ET on the first day of the next month.
- **Splits and distributions:** recorded from a separate corporate-actions record at unseal or analysis time. Raw prices are never altered in storage.
- **Per-unit validation** (inherited from the probe C2 rules):
  - the payload key is present and the page structure is valid;
  - strict RFC-3339 UTC timestamps, minute-aligned and strictly increasing per symbol, with no duplicates;
  - regular-session minute-start count per symbol and day is recorded.
- **Day-level quality flags:**
  - `COMPLETE` if all regular minutes are present;
  - `GAPPY` if at least 99% are present (allowed, flagged);
  - `DEFICIENT` if fewer, in which case the day is excluded from cost and statistic tables;
  - zero-volume minutes are counted, not imputed.

## 5. Quotes (predetermined selective sampling; no full-session tick acquisition)
- **Days:** one trading day per week, the **first regular session of each ISO week**. The rule is fixed and needs no seed.
- **Windows:** four **30-second windows per sampled day**, starting at 09:45:00, 11:30:00, 13:30:00 and 15:45:00 ET. These cover the opening hour, midday, afternoon and the pre-close; the first and last 5 minutes are excluded to avoid auction transients.
- **Request:** `GET /v2/stocks/quotes`, `feed=sip`, all ten symbols, `limit=10000`, paginated to completion.
- **Unit of work:** one (date, window).
- **Retained per quote:** timestamp, bid and ask price and size, exchange codes, tape and condition codes.
- **Validation:** the probe C2 rules, plus crossed and locked quote counts and a count of invalid exchange codes.

## 6. Transaction-cost estimation (realistic, conservative; no outcome use)
1. **Commission:** $0 (Alpaca stocks).
2. **Regulatory fees:** the SEC Section 31 fee and FINRA TAF on sells, at the rates in force on each trade date. Rates come from official SEC and FINRA notices recorded in a versioned table, never from memory.
3. **Spread:** the quoted half-spread from the sampled NBBO, time-weighted within each window.
4. **Small-order impact:** for order sizes of $2k–$5k, the share of time that top-of-book size covers the order is recorded. When it does not, cost is stepped up to two half-spreads.
5. **Unsampled minutes:** costs are estimated from a bar-based spread estimator (Corwin–Schultz high-low and Abdi–Ranaldo). The estimator is **calibrated only on sampled development windows** and reported with its calibration error. The validation partition checks calibration only.
6. **Reported cost per side:** median and 90th percentile, by symbol × window × year.
7. **Stress cost:** double the spread component plus fees. Any later study must report results at both base and stress cost.

## 7. Request and storage ceilings (hard; exceeding any one is ABORT)
| Item | Estimate (E1 = development + validation, 4 years) | Ceiling |
|---|---|---|
| Bar records | 3,931,200 (10 × 252 × 390 × 4) | — |
| Bar requests | about 394 | **600** |
| Quote records | about 53.5 million (assuming 315 quotes/s per symbol for SPY/QQQ from the probe, other ETFs at 0.6× of that) | — |
| Quote requests (multi-symbol) | about 5,800 (832 windows, about 7 pages each) | **7,000** |
| Raw JSON storage | about 0.45 GB bars + about 5.9 GB quotes (assuming 115/110 bytes per record) | **10 GB** raw; gzip on write (expected under 2 GB) |
| Request rate | 0.4 s pacing, ≤ 150/min (Basic limit 200/min) | **150/min** |
| Wall clock | about 45 min of requests in total | Run as **monthly batches of at most 1,000 requests per session** |
| Holdout (deferred) | about 1.88 million bars and about 25.6 million quotes | Separate authorization |

**Calibration step before E1.** Replace the per-record byte and quote-rate assumptions with the probe's own `bytes_total` and counts from `SANITIZED_SUMMARY.json`, plus one extra pre-registered window: 2021-01-04 at 09:45 ET, 30 s, all ten symbols. If the recomputed estimate exceeds any ceiling, reduce **windows per day from 4 to 2 (09:45 and 13:30)**, a rule fixed now, before relaxing anything else.

## 8. Resumability and integrity
- **Layout:**
  - pages are written to `archive/{endpoint}/{unit_id}/p{NNN}.json.gz` through a temporary file followed by an atomic rename;
  - a unit is finished when `{unit_id}.done` holds its page count, each page's SHA-256 of the **uncompressed** bytes, its validation verdicts and its HTTP category sequence.
- **Resume:** a unit with a valid `.done` whose page files re-hash correctly is skipped. Any other unit has its directory deleted and is refetched from page 1; there is no mid-unit resume.
- **Manifest:**
  - `MANIFEST.jsonl` is append-only, one line per finished unit: unit id, request parameters (no credentials), page hashes, bytes, retrieval UTC, code commit and entitlement-result hash;
  - `MANIFEST.sha256` is regenerated at batch end;
  - a batch ends with a full re-hash audit.
- **Failure handling:**
  - a 403, a redirect, a malformed page or a 401 means **STOP the batch**, with no retry and no IEX fallback;
  - a 429 or 5xx allows at most 3 retries per page with backoff of 2, 8 and 30 s, after which the unit FAILS;
  - network errors are handled the same as 429 and 5xx.
- **Provenance:** the API host and version, `feed=sip`, `adjustment`, the asof default, retrieval time, and the code and protocol hashes.
  - SIP history can be corrected after the fact, so retrieval time is part of each record's identity.
  - Re-acquiring a unit creates a new version; it never overwrites.

## 9. Governance
- **Credentials:** founder-local and in the environment only; not committed.
- **Raw data:** founder-local; never committed or shared.
- **What may be shared:** sanitized batch summaries only (counts, verdicts, hashes, byte totals). No prices, spreads or statistics are shared before the analysis protocol is frozen.
- **Stages, each separately authorized:**
  - **I1:** implementation, offline tests on synthetic fixtures, and independent verification;
  - **C0:** the calibration window;
  - **E1:** development and validation acquisition in monthly batches;
  - **U1:** holdout unseal, only after an analysis protocol is frozen.

## 10. Resource summary
- **Money:** $0 (Basic plan; historical SIP older than 15 minutes).
- **Requests:** about 6,200 for E1 (ceiling 7,600), about 45 minutes of API time spread over 7 or more sessions.
- **Storage:** under 2 GB compressed (raw ceiling 10 GB).
- **Compute:** negligible (I/O-bound).
- **Holdout:** a further ≤ 4,000 requests and ≤ 5 GB raw, deferred.
- **All estimates** rest on the stated byte and quote-rate assumptions and are superseded by C0.

**Arithmetic:** Claude Science run `run_dpzckdndqh281y9sypfpn8yj75`.
