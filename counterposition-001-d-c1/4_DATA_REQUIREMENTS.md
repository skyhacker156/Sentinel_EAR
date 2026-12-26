# G2-SELECTION-001 · 4 · Data requirements and acquisition constraints · Version D

**Nothing here is authorized.** No data is acquired, no key is used and no request is sent.

## Required dataset

| Item | Specification |
|---|---|
| Source | Alpaca market data, `data.alpaca.markets`, historical stock bars v2. Read-only |
| Symbol / feed / adjustment | SPY / **sip** / **raw** |
| Timeframe and span | 1Min, 2016-01-04 to 2024-12-31 |
| Fields | t, o, h, l, c, v (n and vw may be kept but are unused) |
| Request ceiling | **324 requests in total**, across 108 monthly intervals, in pages of up to 10,000 rows. **No retries.** A hard ceiling, not a guarantee of completeness (below) |
| Expected size | About 240 MB of raw JSON at most (001-A estimate, all hours, scaled to 108 months) |
| Plan | Free Basic plan. Historical SIP is documented as free when the window ended at least 15 minutes ago. **This has not been proven on the founder's account** (MARKET-15M-001-C §2) |

## Dependency: MARKET-15M-001, restored as data access only

- Uses MARKET-15M-001-C (`28dbbc33`) and the verified probe MARKET-014-A-C2, code `61b10d1d`, Codex PASS `0d3f1151`.
- MARKET-15M-001's own 15-minute study stays on **HOLD**. Only its access path is restored.
- **E0 prerequisite:** one founder-local probe run, 44 requests, on 15 December 2026 for SPY and QQQ, with all seven
  verdicts PASS. Exit code 0 alone is not enough. Any other result ends acquisition. The study is then recorded as NO CONCLUSION, data inaccessible,
  and G2′ as partial.
- **403 rule: ruled. Strict STOP** (founder, 24 December 2026). Any 403 ends the attempt with no retry. That includes a
  403 on the first request that might only mean a mistyped key.

## Constraints

1. **Zero incremental expenditure.** There is no paid plan and no IEX substitute. If SIP is refused, the study stops.
2. **Founder-local.** Keys exist only on the founder's machine, entered at a hidden prompt and cleared at exit. Claude
   never sees or holds a key.
3. **Raw prices stay local.** They are never committed or sent, because of Alpaca's data terms. Only sanitized
   aggregates, per-file SHA-256 hashes, and row and session counts leave the machine.
4. **The acquisition code** is a thin wrapper on the verified probe's download function. It needs separate
   authorization to implement and an independent check before use (E1, E2). Redirects are refused and only the bars
   endpoint is allowed.
5. **One pass.** One acquisition. The integrity check below runs before evaluation. A failed check ends the study as
   NO CONCLUSION. There is no second download.
6. **Not exposure.** No account, order, position, paper session or live stream is involved.
7. **Sealed period.** No request may end after 23:59 New York time on 31 December 2024. ENG-001-A's holdout starts with the
   session of 2 January 2025. A request reaching past the limit is a changed parameter, so A4 applies.

## The request ceiling is a planning allowance, not a guarantee

- **324 allows three requests a month on average.** It is one shared total, not a limit on each month.
- **It rests on full pages.** The longest month could hold 22,080 rows, which is three pages if the first two are full.
- **Nothing guarantees full pages.** A page may hold fewer than 10,000 rows and still be followed by another. Partly filled pages and extra
  pagination can use up all 324 requests before every interval is complete.
- **If that happens:** request 325 is never sent, acquisition is incomplete, and stopping rule A3 applies: **NO CONCLUSION, acquisition
  integrity.** The ceiling is not raised, nothing is retried and no other feed is used. A second attempt or a changed ceiling is a deviation
  under A4.

## Acquisition integrity, separate from missing minutes

Three different questions, answered in this order. None may stand in for another.

| Layer | Question | Consequence |
|---|---|---|
| **1. Acquisition integrity** (below) | Did we receive a complete and valid response? | Any failure: **NO CONCLUSION**, stopping rule A3 |
| **2. Missing minutes** (Protocol §1, §2) | Did a minute have no bar in a valid response? | **Tolerated.** The session is unusable above 7, and the event is EXCLUDED or not scanned |
| **3. Quality gate** (stopping rule B1) | Is enough usable data left? | **NO CONCLUSION** if not |

Integrity passes only if **all** of these hold:

| # | Check |
|---|---|
| I1 | The requested monthly intervals cover 2016-01-04 to 2024-12-31 with no gap or overlap |
| I2 | Every page returned HTTP 200 with a valid structure for SPY, and every interval's pagination ended with a null token |
| I3 | At most 324 requests were made, with no retry |
| I4 | Every request used `feed=sip`, `adjustment=raw` and `timeframe=1Min` |
| I5 | Every timestamp parses, falls on a whole minute, lies inside its requested interval, and is strictly later than the one before it. This makes timestamps unique |
| I6 | **Date coverage:** every session in 𝒮 has at least one bar with m from 0 to 389 |
| I7 | Every such bar has finite prices above zero, with low ≤ open, close ≤ high |

- A session with **no** regular-session bars fails I6. A session with **some** bars but more than 7 missing passes
  integrity and is unusable.
- Bars outside regular hours, or on dates outside 𝒮, are discarded after I5. Their count is reported.
- The check reports pass or fail and counts. It computes no return and no event.

## Data already seen

The sample overlaps published research, and SPY's behaviour in this period is widely known. It is not truly unseen
data. The founder's 17 December IEX archive is not used.
