# MARKET-RADAR-001-B — Observational study design and feasibility (Claude)

Founder dispatch SUBUTAI — MARKET-RADAR-001-B, 2026-12-20, under charter amendment **A2**
(`claude/sl-charter-90d` @ `a118d17`, design only). Instrument: MARKET-RADAR-001-A-C1 (`7ad72d3`,
Codex PASS `c73e34f`, visual reconciliation `8207b33`), **not modified**. No implementation, execution,
export or collection. **Not an economic or selector study:** HFX-001 STOP preserved. No cost model, no
positions, no claim about trading. Activation NONE.

## 1. Feasibility inside TradingView (Basic)

| Question | Answer |
|---|---|
| Event counts, forward measures, MFE/MAE, baselines in Pine? | **Yes, causally.** A separate evaluator indicator resolves each event at bar t+H, using only bars ≤ t+H that have already printed: forward range, signed return, MFE and MAE over (t, t+H]. Results accumulate in `var` sums and show in one table. No future reference, no `strategy()`, no export |
| Agent observation needed? | No. The evaluator computes over loaded history when added. One screenshot of the table, plus the script hash, is the record |
| History depth | Basic: **5K bars on intraday timeframes**. Daily and higher: full history. So 1h ≈ 208 days on a **rolling** window; 1D = full Coinbase history (BTC since 2015) and **stable** |
| Runtime | Basic total execution limit **20 s**; loops ≤500 ms per bar. Accumulators are O(1) per bar, with no loops over history |
| Indicator slots | The evaluator takes 1 of 2 slots. It runs **instead of** the Radar, with the Radar's conditions copied verbatim. The Radar file is untouched |
| Reproducibility | Freeze the evaluator source by SHA-256. Fix symbol, timeframe and an end-date input. On 1D the start is fixed by listing date, so results are re-derivable |

**Decision:** the primary test runs on **daily bars** (full stable history). 1h is used only as a
secondary replication, because a rolling 208-day window cannot be frozen.

## 2. Candidate conditions, screened

| # | Condition | Verdict |
|---|---|---|
| 1 | RVOL vs price displacement | Descriptive only. A volume–|return| association is contemporaneous and well known, so it is not a prediction test |
| 2 | **Compression → subsequent expansion** | **Primary.** Non-directional, separable from HFX economics, and a clear contrary prior (volatility clustering) |
| 3 | VWAP displacement and divergence | Exploratory. Daily-session VWAP is degenerate on 1D, and divergence events are sparse and parameter-heavy |
| 4 | BTC/ETH disagreement | Exploratory. Directional by construction, which sits close to the stopped selector line |
| 5 | Co-occurrence | Exploratory. The combinatorial space inflates multiplicity, and sparse cells fall under the minimum n |

## 3. Primary hypothesis (one, falsifiable)

**H1:** On COINBASE:BTCUSD daily bars, the first confirmed bar of a Radar compression episode
(band-width percentile ≤ 20, 200-bar lookback) is followed by **greater forward realised range than
ATR-matched non-compression bars**.

- **Primary statistic:** R = Σ true range over the next H = 5 bars ÷ (5 × ATR14 at the event bar), on a
  log scale.
- **H0:** mean log R of compression events − mean log R of matched baseline ≤ 0.
- **Falsified (supports H0)** if the one-sided 95% interval for the difference includes 0.

**Why the baseline must be matched:**
- Low band width implies low ATR, and low ATR mean-reverts. Against an unconditional baseline, R > 1 at
  compression is expected mechanically.
- So the comparator is non-compression bars in the **same ATR14-percentile quintile**, using the
  200-bar trailing percentile. The test asks whether compression adds information **beyond the volatility
  level**.
- Volatility clustering predicts no added information, or less.

**Direction separated from volatility:**
- R is sign-free.
- Signed return/ATR, MFE/ATR and MAE/ATR are reported **descriptively only**, with no test.

## 4. Smallest credible evaluation

| Element | Specification |
|---|---|
| Data | COINBASE:BTCUSD 1D, all available bars to a frozen end date. Replication on COINBASE:ETHUSD 1D (same frozen rules, reported separately) |
| Events | First bar of each compression episode (previous bar not compressed). Each event and baseline bar locks its window: no new event or baseline sample until H bars have passed, so there are **no overlapping windows** |
| Baseline | Non-compression bars meeting the same non-overlap rule, per ATR quintile. Difference = event log R − mean baseline log R in the event's quintile. Averaged over events |
| Warm-up | First 200 bars excluded (percentile lookbacks) |
| Missing data | Bars with na or zero volume and range are excluded from both groups, and counted |
| Look-ahead | Every input is known at the event bar's close. The outcome uses bars t+1…t+5 and is resolved at t+5. No `request.security` in the evaluator. No negative offsets |
| Latency | Not relevant on confirmed daily history. Realtime bars excluded (`barstate.isconfirmed` only) |
| Minimum sample | n ≥ **88** non-overlapping events gives 80% power for d = 0.3 at α = 0.05, two-sided (88 for d = 0.3; 50 for d = 0.4; 197 for d = 0.2). Below 50, report **INSUFFICIENT** with no inference |
| Inference | Mean difference with a t-interval on per-event differences. Expected BTC daily episodes are roughly 80–150 (author estimate, unverified). Report n first |
| Multiplicity | One primary test. Everything else is labelled exploratory: no p-values, effect sizes and counts only |
| Freeze | Evaluator source, thresholds (20 / 200 / 14 / 5), quintile rule, end date and both symbols committed with SHA-256 **before** the evaluator is first added to a chart. No re-runs with altered parameters |
| Verification | Codex does a static review of the frozen evaluator for look-ahead and overlap before execution, then reads the result table independently from its screenshot |

**Selection-bias notes:**
- The threshold 20 and lookback 200 are the Radar defaults, fixed before seeing any outcome.
- Coinbase BTC history starts in a thin market. Report results with and without the pre-2017 bars as a
  stated sensitivity, not a choice.

## 5. What the result can and cannot say
- It can say whether compression carries information about forward range beyond the ATR level, on one
  venue's daily BTC (plus an ETH replication).
- It cannot support any trading or economic claim, any intraday claim, or any claim about the other four
  conditions.

## 6. Next authorization needed
To proceed, the founder must authorize MARKET-RADAR-001-B-I: write the evaluator, freeze it, have Codex
review it statically, then run it once per symbol. That needs one indicator slot for one session.
