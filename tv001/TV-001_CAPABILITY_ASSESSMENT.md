# TV-001 — Browser capability assessment (TradingView), Claude

Founder dispatch SUBUTAI — TV-001 BROWSER CAPABILITY CAMPAIGN, 2026-12-19. Claude
in Chrome, under the founder's existing sign-in.

**Read-only.** No layout, watchlist, screener, alert or broker change. No orders.
The linked Alpaca paper-trading panel was not touched. No paid resources.
Activation NONE.

**Charter note.** SL-CHARTER-90D lists new market-facing lines as non-goals until
2027-03-19. This assessment ran on explicit founder instruction. Recording it as
a dated charter amendment is the founder's decision.

Session: 2026-12-20, 03:36:12–03:36:45 UTC (Saturday evening ET; crypto only).
All timings come from in-page JavaScript (`performance` API) unless stated
otherwise.

## 1. Capability matrix

| Capability | Result | How established | Limitation |
|---|---|---|---|
| TradingView reachable | **Yes** | Navigation succeeded | — |
| Authentication | **Signed in, free tier** (inferred) | Earlier visit the same evening showed the founder's chart layout, watchlist, an "Upgrade" button, "Indicative data / Get real-time" on Coinbase, and the linked paper account | My DOM sign-in check on a symbol page returned false. That selector is unreliable; this is not evidence of being signed out |
| Watchlist | **Readable** | Earlier visit: indices, stocks, futures, FX and crypto rows with last price and change | Not re-read in this session |
| Screener | **Readable** (crypto coins screener, default view) | 100 rows extracted, about 1.4 s after navigation | Default columns are 24h change, 24h volume, market cap and a technical rating. **No relative volume or intraday displacement** without editing columns, which would modify saved screener state (not done) |
| Multi-timeframe reading | **Yes, via the symbol "Technicals" pages** | 5m, 15m and 1h for BTCUSD and ETHUSD (Coinbase): RSI(14), EMA 10/20/30, summary rating | These are TradingView's precomputed generic ratings, not a custom workspace |
| Chart and timeframe manipulation | **Possible but not performed** | The chart page loads the founder's saved layout, which autosaves | Changing symbol, timeframe or indicators would modify the saved layout. Avoided per dispatch |
| Indicator availability | Volume, anchored VWAP and RSI-divergence studies already on the founder's layout; a full built-in library (≈100 technicals) exists | Earlier visit | Free plans cap indicators per chart (exact cap not verified). Adding EMA 9/21 and RSI 14 to the existing layout was not attempted |
| Data freshness | **Indicative, not exchange real-time**, for Coinbase on this plan | Chart header label "Indicative data / Get real-time" | Unsuitable as research evidence; not the primary feed |
| Simultaneous reads | **Sequential within one tab**; many fields per read | One read returns all indicators for a timeframe | Parallel tabs not tested |

## 2. Workspace configuration record

**No workspace was created or modified.** Phase B could not be done without
modifying saved layouts: TradingView autosaves chart layouts, and a new layout
would add a saved object to the account. The read-only alternative used instead
was the per-symbol Technicals pages, which already provide RSI(14) and EMA
values by timeframe.

**EMA 9/21, VWAP and relative volume are not available there.** The pages give
EMA 10/20/30.

## 3. Latency measurements

| Measure | BTCUSD | ETHUSD | Screener |
|---|---|---|---|
| Page load (DOMContentLoaded / load event) | 1,489 / 3,577 ms | 795 / 2,004 ms | 812 ms / — |
| Text extraction once loaded | 3.1 ms | — | 0.2 ms (after 1,426 ms waiting for rows) |
| First change after timeframe click (5m, 15m, 1h) | 116 / 104 / 111 ms | — / 216 / 126 ms | — |
| Values settled 1.5 s later | — | **5m: first read empty; 1h: summary changed Sell → Neutral** | — |
| Whole three-timeframe sequence | 335 ms (first-change only) | 5,209 ms (with 1.5 s settle per timeframe) | — |

**Main latency finding.** The sub-200 ms "first change" reads are **not
reliable**. On ETH, one was empty and one rating changed within 1.5 s. A safe
read needs roughly 1.5 s of settling per timeframe. Fast browser-read timings
(including GPT's 0.093 s) should not be read as reliable information retrieval.

**End-to-end.** Data across three pages were gathered within about 33 s of wall
clock (03:36:12 to 03:36:45 UTC). The **dominant cost is model turns**: each tool
call plus reasoning takes several seconds or more. Writing a human-readable
assessment then adds the model's response time. Browser operations are not the
bottleneck.

**Price change during the session.**
- BTC: 46,469.45 → 46,475.39 (+5.94, +0.013%).
- ETH: 1,545.97 → 1,546.51 (+0.54, +0.035%).
- These are indicative prices from the page.

## 4. Screening (Phase C), reported as displayed

| | 5m | 15m | 1h |
|---|---|---|---|
| BTC RSI(14) | 40.56 | 33.72 | 43.31 |
| BTC EMA10 vs EMA20 | below | below | above |
| BTC summary | Sell | Sell | Sell |
| ETH RSI(14) | 42.63 | 38.93 | 50.31 |
| ETH EMA10 vs EMA20 | below | below | above |
| ETH summary | Sell | Sell | Neutral (after settling) |

- **Multi-timeframe disagreement:** short-term EMAs sit below on 5m and 15m and
  above on 1h for both coins.
- **Momentum:** mild negative short-term.
- **Unusual volume and displacement:** not detectable from the available read-only
  views. There is no relative-volume field, and 24h change is −0.80% for BTC and
  −0.76% for ETH.
- **Exhaustion:** BTC 15m RSI 33.7 approaches oversold but does not reach it.
- **Developing versus completed candles:** the Technicals pages appear to compute
  on the developing bar (values changed within seconds). This is not verified,
  and **no completed-candle view was available without opening the chart**.

These are displays of TradingView's generic indicators, not a signal or a
recommendation.

## 5. Feasibility (Phase E)

1. **Reliable with the browser:**
   - opening pages;
   - reading precomputed multi-timeframe indicator tables and screener rows into
     structured text, after a settle delay;
   - compiling a short summary.
2. **Faster manually:** a person glancing at an already-open chart takes about
   1–3 s. One AI assessment cycle takes tens of seconds, because of model turns.
3. **Main consumers of time and model capacity:**
   - model reasoning and tool round-trips;
   - page loads (1–4 s);
   - settle waits (about 1.5 s per timeframe).
4. **Preconfigured TradingView tools:** a saved layout or screener with exactly
   the needed columns (relative volume, custom EMAs) would remove repeated work.
   Creating one modifies account state, which is a founder action. The free tier
   may cap indicators.
5. **Is further development justified:**
   - The data are indicative, not primary.
   - The analytics are generic.
   - The binding latency is the model, not the browser.
   - The use case is market observation, which the charter places downstream
     until March.

## 6. Recommendation

**STOP for further capability development within the charter window.**

The capability is established. What remains is a workflow question, not a
research one. If the founder wants an observation aid, the minimal workflow is
manual-triggered and single-pass:

1. **Founder action, once:** create a dedicated TradingView layout or screener
   containing only the needed fields, separate from the trading layout.
2. On request, the browser agent opens it once, waits for settling, extracts
   values, and returns a five-line summary that marks developing versus completed
   bars.
3. Any observation worth keeping goes to the hypothesis parking lot.
4. No monitoring, alerts, orders or automation.

Re-assess after 2027-03-19 if the market line is reopened, using primary data
(exchange APIs), not indicative browser displays.

## 7. Evidence

The raw JavaScript return objects are reproduced in
`TV-001_EVIDENCE.json`. GPT's reported timings were not reproduced and are not
relied on.
