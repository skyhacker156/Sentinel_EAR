# MARKET-004-A — Accelerated historical replay feasibility (Claude)

Sentinel Labs / Subutai / MARKET-004-A · 17 December 2026 · Documentary assessment only. Verified candidate: MARKET-002-I-C3 at 2c78ac2. No acquisition, credentials, broker access, orders or execution during this assessment. Activation NONE.

Sources (accessed 17 December 2026; snippets or stored copies):

- Alpaca historical trades and quotes reference: https://docs.alpaca.markets/reference/stocktrades-1 and https://docs.alpaca.markets/us/reference/stockquotes-1 (and the v1.1 and v1.4.2 copies)
- Alpaca market data overview: https://alpaca.markets/docs/market-data and https://docs.alpaca.markets/docs/market-data/getting-started/
- Alpaca Data API v2 historical (deprecated): https://alpaca.markets/deprecated/docs/api-documentation/api-v2/market-data/alpaca-data-api-v2/historical

## 1–4. Access, limits, pagination

**Free plan.**

- Historical equities data is available without restriction except the most recent 15 minutes.
- Feeds `iex` and `sip` are selectable on the trades and quotes endpoints.
- The interval `end` defaults to 15 minutes ago for users without real-time access to the feed.
- Historical calls are limited to **200 per minute** on the free tier.

**Endpoints.** Multi-symbol `/v2/stocks/trades` and `/v2/stocks/quotes`:

- `limit` is 1–10,000 per page, and it applies to the **total across symbols**;
- results are sorted by symbol, then timestamp;
- pagination is by `next_page_token`, and pages may come back short;
- gzip responses are supported.

**Available:** trades and bid/ask quotes.

**Not provided by these endpoints:**

- trading-status (halt) messages;
- LULD;
- correction and cancel *events*.

## 5. Acquisition estimates — fixed ten-symbol universe

These are order-of-magnitude assumptions, to be replaced by measured counts on the first session.

| Feed | Records per session | Pages (10k) per session | 5 sessions | 10 sessions | 20 sessions |
|---|---|---|---|---|---|
| **IEX** (trades + quotes) | about 0.6–3.5 M | about 60–350 | about 2–10 min | about 4–20 min | about 8–40 min |
| SIP (trades + quotes) | about 5–50 M | about 500–5,000 | about 15–125 min | about 0.5–4 h | about 1–8 h |

Times are at the 200 calls/min ceiling, before network latency.

**IEX is the only route compatible with tonight and with the frozen specification.** MARKET-001/002 define every input as IEX-only. SIP data would change the frozen inputs, and is only relevant to the unresolved outside-review question of whether IEX is a valid proxy, as a separate diagnostic.

## 6. Storage, RAM, runtime (IEX, ten symbols)

| | Estimate |
|---|---|
| Raw JSON | about 100–500 MB per session (gzip about 10–50 MB) |
| Engine RAM | about 0.2–1 GB per session; quotes are held as Python tuples |
| Replay runtime | unmeasured; estimated 1–10 min per session |

The C3 engine has only been exercised on fixtures of about 40–100 minutes. **The first session doubles as the MARKET-003-A B6 scale test.**

SIP at the same scale would exceed reasonable RAM in the current engine.

## 7. Exchange versus receipt timestamps

Historical records carry exchange or participant timestamps only. **No local receipt time exists.** The engine's receipt clock must therefore be synthesized as receipt = exchange timestamp, truncated to µs. Consequences:

- freshness, the skew check and "as-of" are measured on exchange time, not on what a live observer would have received;
- delivery latency, batching, reordering and outages are all absent, so the 30-second gap rule never fires;
- manual latency ℓ remains as specified, but the receipt-delay component is zero.

## 8. Correction and revision bias

The historical endpoints return the **stored, post-revision tape.** Late corrections and cancels are already applied, or removed, with no record of when they became known. Consequences:

- the engine's as-of correction logic cannot be exercised;
- small look-ahead: a decision sees revisions that a live observer would not yet have had;
- no halt or status data, so halts are unmodelled. Sessions known to contain a halt in the universe should be excluded by a declared rule.

## 9. Reuse

- **Unchanged:** the engine (scoring, three observers, budgets, ledger, outcomes, placebo, 60-second sensitivity); the report and evidence gate; the C3 tests.
- **New, small:**
  - **fetcher** (standard-library `urllib`; keys read from environment variables only; writes gzipped JSONL locally);
  - **adapter** (Alpaca historical record to engine frame; receipt = t);
  - **session runner.**
- **Pre-existing requirement still open:** R1, the silent `ell_s` default in `report.py`.

## 10. Smallest credible founder-local experiment tonight

**Universe (frozen before any data, chosen by liquidity, not outcomes):** SPY, QQQ, IWM, AAPL, MSFT, NVDA, AMZN, TSLA, META, AMD.

**Sessions:** the **5 most recent complete regular sessions** before tonight, excluding any declared half-day.

**Steps:**

1. Fetch IEX trades and quotes for 09:00–16:00 ET for each session. That is about 2–10 minutes in total at the rate limit.
2. **Measure quote cadence first.** For each symbol, record the share of regular-session seconds with a quote of age ≤ 2 s. This directly answers MARKET-003-A blocker B1 with zero live acquisition.
3. Replay each session through the unchanged C3 engine. Record the ledger hash, runtime and peak memory (the B6 data point).
4. Report through the gate under a new **RETROSPECTIVE_EXPLORATORY** label. **No comparative result is produced as validation.**

**Founder workload:**

- generate a free paper-account API key;
- set two environment variables;
- run two commands;
- about 20–40 minutes wall time, mostly unattended.

**Data stays local.** Raw recordings are never committed; only hashes and reports may be.

**Likely first result:** the frozen 2-second freshness rule starves eligibility on event-driven IEX quotes (MARKET-003-A B1). The experiment will confirm or refute that. It will not produce a meaningful A/B comparison if eligibility is starved. That is still the most valuable fast answer available.

## Retrospective versus prospective — kept separate

| | Retrospective (this route) | Prospective (MARKET-003) |
|---|---|---|
| Clock | Exchange time used as receipt | True local receipt |
| Corrections | Post-revision tape | As-of, at time of receipt |
| Halts | Unmodelled | Status messages |
| Universe and sessions | Chosen after the period ended | Frozen before recording |
| Gate status | **RETROSPECTIVE_EXPLORATORY only**; never counts toward the prospective ≥ 20 sessions or ≥ 200 discordant decisions | Eligible for REPORTABLE |

## Conditions on implementation

1. The gate gains a `retrospective` session flag. Any retrospective session forces RETROSPECTIVE_EXPLORATORY, with counts and labelled diagnostics only.
2. Fix R1 (explicit `ell_s`, no silent default) in the same change.
3. Keys are read from environment variables only. Never log or persist them, never commit raw data, and set no order or trading endpoints in code. The fetcher talks to `data.alpaca.markets` only.
4. Declared exploratory assumptions, labelled in every output:
   - receipt = exchange time;
   - all trade conditions are counted (B3 unresolved);
   - halts are unmodelled;
   - post-revision data.
5. Observer formulas, budgets, thresholds and the frozen comparisons are unchanged. There is no parameter search.

## Verdict

**ADMIT** for immediate historical acquisition implementation, scoped to **IEX, ten symbols and five sessions, as retrospective exploratory work** under the conditions above.

**STOP** for SIP acquisition and for any use of historical results as validation.
