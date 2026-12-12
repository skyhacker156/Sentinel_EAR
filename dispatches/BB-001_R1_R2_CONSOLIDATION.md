# BB-001 R1/R2 consolidation

Recorded by Claude at founder direction on 2026-12-11. This is a coordination record only. It involves no implementation, no new acquisition and no financial execution.

## Evidence retrieval (done before writing)
Searched:
- every branch of skyhacker156/Sentinel_EAR, as fetched 2026-12-11 at about 20:45 ET;
- the founder's prior chats with Claude.

Found:
- The collector, `codex/bb-001` @ 49218d8d7f0c5685e8a6654db4f27ee9e85b8010.
- Claude's offline verification, `claude/bb-001-v` @ 34247b422c2b40a0c961e35a0712b434f12de379.
- The authorization, `dispatches/BB-001_FD-BB001-R1.md`.
- The R1 record, `dispatches/BB-001_R1_CONSOLIDATION.md` @ 94425d160547bd59d6468328bf87ec294abe18ef.
- The BB-002 candidate, `codex/bb-002` @ f096273274f39e62b06619a531d8dec50f3a2bc6.

Not found anywhere:
- the R1 or R2 output files (`board.csv`, `anomalies.json`, `summary.txt`);
- their hashes or exit codes;
- R2 outcome data;
- any measured latency.

Rule applied: a figure that has no retrieved evidence behind it is marked **UNAVAILABLE**. None is estimated.

## Completed acquisitions
| Run | Status | Evidence |
|---|---|---|
| R1 (FD-BB001-R1) | Completed, founder-reported: 847 products, 497 USD pairs, 398 quotes, 995 requests, 0 × 429 | Founder statement only. Output files UNAVAILABLE. |
| R2 | Founder states it was carried out. Pin, cutoff, counts and exit code UNAVAILABLE. | UNAVAILABLE |

## Comparative candidate outcomes
Candidates frozen before R2 (at 94425d1): PONS, GRASS, SYRUP, PROS, QNT.

| Candidate | R1 category and value | R2 outcome | Comparison |
|---|---|---|---|
| PONS | UNAVAILABLE | UNAVAILABLE | UNAVAILABLE |
| GRASS | UNAVAILABLE | UNAVAILABLE | UNAVAILABLE |
| SYRUP | UNAVAILABLE | UNAVAILABLE | UNAVAILABLE |
| PROS | UNAVAILABLE | UNAVAILABLE | UNAVAILABLE |
| QNT | UNAVAILABLE | UNAVAILABLE | UNAVAILABLE |

This record makes no comparative or outcome claim.

## Acquisition latency
- **Measured values: UNAVAILABLE.** That covers the run duration, the per-row `candles_at` and `ticker_at` minus `cutoff_utc`, and the R1 to R2 interval.
- **Structural fact from the code at 49218d8:**
  - All candle requests run first, BTC-USD first. All ticker requests run after them, in the same order.
  - Requests are spaced at least 0.125 s apart and each one opens a new TLS connection.
  - So quote lag behind the cutoff grows through the run, and the last rows have the most lag.
  - R1 made 995 requests. Its duration is unmeasured, but the hard ceiling is 480 s.
- **To measure it once the files are returned:** take each row's `ticker_at` and `candles_at` minus `cutoff_utc`, and report the median and maximum.

## Cutoff returns versus post-acquisition returns
- **Cutoff returns** (`ret1/5/15/60_pct` in board.csv) use completed 1-minute closes whose bars start before the cutoff, which is the minute floor at launch. They describe the past, they are fixed at the cutoff, and they include no movement after it.
- **Quote fields** (bid, ask, spread_bps) were observed at `ticker_at`, which is after the cutoff. They are not on the same clock as the returns.
- **Post-acquisition returns** describe price change after the snapshot was acquired. That is a different quantity, and BB-001 does not compute it. Any R2 outcome must state:
  - its start reference (cutoff close, R1 quote midpoint or R1 completion time);
  - its end reference (the R2 cutoff close or an R2 quote);
  - the elapsed time.
- **Do not mix the two.** Movement between the cutoff and quote time belongs to neither return. Comparing a cutoff return with a quote-based return across runs builds that gap into the result.

## Next proposed waypoint: BB-002 (PROPOSED, not authorized)
- **Candidate:** `codex/bb-002` @ f096273274f39e62b06619a531d8dec50f3a2bc6. Its commits are "observe public matches with per-product heartbeat checks" and "verify coverage, trade integrity and bounds offline".
- **What it adds:** `bb002/stream.py` and `bb002/test_stream.py`, which import `bb001.board`. It leaves `bb001/board.py` unchanged from 49218d8. As declared in the code, it is a bounded public stream of executed trades (180 s by default).
- **Status:** author-reported only. Claude has not reviewed or executed it. No verification, no founder authorization and no acquisition.
- **Proposed order:**
  1. Return the R1/R2 files so this record can be filled in.
  2. Run an independent offline verification of f096273.
  3. Decide on founder authorization.

## Holds preserved
- No broker connectivity, account access, orders, live capital, automatic execution, deployment or runtime adoption.
- Track A (P2 HOLD) and Track B (P3) are unchanged.
- BB-001 and BB-002 are exploratory data only and confer no trading authority.
