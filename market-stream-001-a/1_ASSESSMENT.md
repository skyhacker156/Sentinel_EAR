# MARKET-STREAM-001-A | Does the order of trades and quotes carry information that totals miss?

Exploratory frontier assessment, 25 December 2026. Documentary, plus a check on invented sequences. No market data, capture, backtest, pilot
return or sealed file. Version D untouched. **Activation NONE.**

## Return: ONE candidate, on HOLD

> **S1. The order of one-second SPY trade events over the last 15 minutes predicts how much SPY will move in the next 15 minutes, beyond what is
> already known from recent volatility, volume, trade count, spread, imbalance and time of day.**

- It concerns the **size** of the move, not its direction.
- My estimate that it holds in useful size: **about 10%.** The likely result is a clean null.
- Why it is still the best question: a published SPY result claims something close to it **without the controls that decide the matter**.
- Why HOLD: Version D goes first, and there is **no zero-cost way to use the result live** on the full market feed.

## 1. Earlier Sentinel work: all dispositions stand

| Line | What it tried | Standing result |
|---|---|---|
| BB-004 | Momentum, pressure and activity in crypto streams | Closed, insufficient data; no advantage shown |
| VANISH, HALF-LIFE | Signal persistence at 10–60 s | No robust advantage |
| PRED-001A | BTC displayed-liquidity sign | **STOP**; best of 12 cells, reversed on ETH and SOL |
| PRED-002 | Order-book changes beyond momentum and flow | Offline only; last verification HOLD; campaign recorded at 1 of 50 slots |
| MRS-001/002 | Trade pressure and delayed response, with matched controls | Descriptive replay; MRS-002A unfrozen |
| PROP-001 | Lead-lag across coins | Initial STOP on data access; later limited founder-local replay |
| MARKET-008 to 012 | IEX quote disturbances, event clustering | Closed, inconclusive. Mostly one-venue quote flicker plus biased choice of controls |
| HFX-001 | Crypto trading economics | **STOP** |

**None tested event order with totals held fixed.** MRS-002A is nearest in method, but it asks about net pressure, not order. S1 reopens none of
these. **Lesson carried forward:** MARKET-012 showed that a single-venue feed can manufacture "event" patterns.

## 2. What is established

- **Order-flow imbalance** explains price moves in the *same* interval well. Its *forecasting* power fades within seconds to minutes.
  [Cont, Cucuringu and Zhang 2023](https://www.tandfonline.com/doi/full/10.1080/14697688.2023.2236159) (excerpts only) find information for up to
  several minutes that decays quickly.
- **Trade direction is persistent** for long periods, mainly because large orders are split
  ([Sato and Kanazawa 2023](https://arxiv.org/pdf/2301.13505), excerpts only). Prices nevertheless stay close to unpredictable
  ([related theory](https://arxiv.org/html/2502.17906), excerpts only). Predictable flow is not predictable return.
- **Events cluster.** But part of the measured clustering is an artifact:
  [a 2026 study](https://arxiv.org/pdf/2610.36317) attributes the sub-millisecond part to the consolidated feed, and finds raw estimates about 2–3
  times the cleaned ones over 1–10 seconds. An earlier paper shows that simple [changes of regime](https://arxiv.org/pdf/1308.6756) (excerpts only) can
  look like near-critical self-excitation.
- **Trade counts and spacing relate to volatility.** That is already an aggregate-type predictor, so it belongs in the baseline.
- **Closest published claim:** ["Hidden Order in Trades"](https://arxiv.org/pdf/2512.15720). One-second SPY entropy over 120 seconds; the lowest-entropy
  5% of moments precede 5-minute moves 2.89 times larger. Direction is no better than chance. I found **no controls** for past volatility, time of day or
  spread, no volatility benchmark, and no correction for overlapping windows. It covers 36 days, October–November 2025.

I found no study that repeats that claim with those controls. The search was bounded.

## 3. Order versus amount

Entropy sounds like a measure of order. It splits exactly into two parts:

> **entropy rate = H (mix of event types) − I (how much one event tells you about the next)**

**H depends only on amounts**: how many quiet, busy, up and down seconds there were. **Only I reflects order.** A busy, volatile window changes H
with no ordering at all. Since volatility is persistent, that alone could produce a "prediction".

Check on invented sequences (80 runs each; `4_output.txt`):

| Invented sequence, 900 s window | Entropy | Full-shuffle z | Within-minute-shuffle z |
|---|---|---|---|
| Even mix, random order | 0.95 | +0.1 | 0.0 |
| Concentrated mix, **random order** | **0.79** | 0.0 | 0.0 |
| Mix drifts each minute, random within it | 0.84 | **+13.8** | 0.0 |
| Even mix, **genuine sequence** | 0.92 | +8.7 | **+8.6** |

- **Entropy moved most when there was no order at all**, only a different mix.
- **With 120 seconds and 15 states the estimate is mostly bias.** Purely random sequences still show an "order" value of 0.84, and genuine order was
  flagged in only about a quarter of runs. The published window is too short to separate the two.

## 4. Candidate properties

| Property | Measurable from | Judgment |
|---|---|---|
| **Next-event dependence (I) of one-second states** | Trades | **Chosen.** Splits exactly from totals |
| Length of same-direction runs | Trades with inferred side | Side is inferred with error; overlaps imbalance |
| Burstiness of arrival times | Trade timestamps | Very sensitive to feed timing |
| Quote-then-trade or trade-then-quote order | Trades and quotes | Not trustworthy: the two arrive with different delays |
| Self-excitation estimates | Either | Artifacts and regime changes, as above |

One-second steps are deliberate: they sit well above typical reporting delays.

## 5. Feed quality

| Issue | Full market feed (SIP) | IEX |
|---|---|---|
| Coverage | All US exchanges and off-exchange reports | One venue: 2.5% to 4% of volume, by source |
| Live, free plan | **No.** $99 a month | Yes, 30 symbols |
| Historical, free plan | Yes, since 2016, if over 15 minutes old | Yes |
| Ordering | Venues arrive with different delays | Clean within one venue, but one venue only |

- **Delays:** an older study put average reporting delays at [1.1 ms for quotes and 22.8 ms for
  trades](https://www.semanticscholar.org/paper/How-Rigged-Are-Stock-Markets-Evidence-from-Bartlett-McCrary/f9b29689b3f18626db9cd7c34ffacf7e221449e5)
  (abstract only). Off-exchange trades may legally be reported [up to 10 seconds
  late](https://eml.berkeley.edu/~jmccrary/bartlett_mccrary2016b.pdf) (excerpt; rule as of that paper). True order across venues cannot be fully
  recovered, and late reports must be excluded or tested separately.
- **Dropped messages:** Alpaca's [stream format](https://docs.alpaca.markets/us/docs/real-time-stock-pricing-data.md) documents trade IDs, corrections and
  cancellations but **no sequence number**. On the pages I read, a gap could not be proven or ruled out from the stream. Which clock its timestamp uses is
  also not stated there.
- **Consequence:** test on historical SIP trades, not on a live capture. Corrected historical data can differ from what a live user saw.

## 6. Can shuffling isolate order? Partly.

**Do not shuffle raw trades or quotes.** That creates impossible markets: trades outside the quotes, broken price paths, trades during halts.

**Shuffle one-second records whole** (price change, volume, count together), **within each minute**:

| Preserved | Destroyed |
|---|---|
| Total move, volume, count and one-second volatility | Which second followed which |
| Minute-by-minute build-up or fade | Bounce, bursts and runs inside the minute |

- **Full-window shuffling is invalid here.** It flagged pure volatility drift as order every time (third row above).
- The shuffled sequence is a **reference for one statistic, not a realistic market.** It shows that order inside the minute is present, not why.
- **Bid-ask bounce remains a confounder,** because it is a form of order. The baseline must include a bounce measure, such as the correlation of
  successive one-second price changes.
- **Matched totals** are a useful second check: pair windows with the same time of day, volatility, volume and spread but different order. Matching alone
  leaves residual differences, so it supports the shuffle rather than replacing it.

**Cheapest meaningful negative control:** give the forecasting model the **shuffled** version of the order measure. If it "helps" as much as the real one,
the effect is amounts or bias.

## 7. How S1 would be tested (sketch, not a protocol)

- **Data:** SPY trades, 120 sessions drawn from **2016–2023** by a fixed rule. 2024 is reserved for Version D; 2025 to November 2026 is sealed.
- **Unit:** non-overlapping 15-minute windows, then a one-minute gap, then the next 15 minutes' volatility.
- **Baseline:** volatility over the last 1, 5, 15 and 60 minutes; previous day; volume; trade count; spread; absolute imbalance; bounce; time of day.
- **S1 fails if any one holds:**
  - forecast error improves by less than **1%** out of sample;
  - the gain is not significant at t ≥ 2.24, clustered by session;
  - the shuffled measure does as well;
  - the gain vanishes when late-reported trades are removed.
- **Power:** 120 sessions give 2,760 windows, enough to detect a partial correlation of about 0.06, or 0.09 if errors are 1.5 times larger.
- **First gate, no outcome needed:** on a few sessions, check whether order is measurable and is not almost entirely explained by the baseline. If over 90%
  is explained, stop there.

## 8. Feasibility

| Need | Status |
|---|---|
| Historical SPY trades | Documented as free; the earlier probe passed on limited dates. Trade-level depth over 2016–2023 not verified |
| Volume | At 2025 rates, about 128 million trades, 12,800 requests and over an hour of downloading. Likely several gigabytes |
| Computing | Ordinary laptop; no GPU |
| Live use | Free feed covers one venue. Full feed costs $99 a month. The free delayed feed arrives after the whole 15-minute horizon |
| Economic use | Move *size* only. It could help time costs or risk; it gives no direction to trade |

**Contamination note.** The published paper covers SPY in October–November 2025, inside the ENG-001-A sealed period. I read its published aggregate results,
not data. They concern move size, not breakouts, but the exposure should be on record.

## 9. Recommendation

1. **HOLD S1.** Do not acquire anything before Version D is finished; the 2016–2023 sessions overlap.
2. If it is ever opened, authorize **only the first gate**.
3. Treat it as a test of a published claim, not a route to income.

## 10. Limits

Items marked "excerpts only" or "abstract only" were not read in full. Others were read as an automatic summary, some cut short; check exact figures
before reuse. The invented sequences test the method, not markets.
