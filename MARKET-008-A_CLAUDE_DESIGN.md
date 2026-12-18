# MARKET-008-A — Outcome-blind census of asymmetric IEX quote disturbances: design and prior art (Claude)

Sentinel Labs / Subutai / MARKET-008-A · 17 December 2026 · Offline methodological design and prior-art assessment only.

- No implementation, execution, acquisition, threshold optimization, delay selection or financial activation. Activation NONE.
- Branch `claude/market-008-a`, from `59081c0` (MARKET-007-I).
- The three motivating events are taken from the dispatch (MARKET-007-E). I have not seen the archive.

## 0. What the three events most plausibly are, and why they mattered

All three show **one IEX quote side jumping away while the other side barely moves, then returning within 3–4 s**:

| Event | Displaced side | Displacement | Opposite side | Duration |
|---|---|---|---|---|
| NVDA 12:05:30 | Bid | 136.38 → 135.43 (95¢, ≈70 bp) | Ask 4¢ lower | ~3 s |
| NVDA 12:50:30 | Ask | 136.43 → 136.78 (35¢, ≈26 bp) | Bid ~unchanged | ~4 s |
| AMZN 15:25:30 | Bid | ~259.10 → 258.02 (108¢, ≈42 bp) | Ask unchanged | ~3 s |

This is the signature of the **single resting order at IEX's best price being cancelled or executed, with the next IEX price level far away.** IEX's displayed book is one venue's book, and the consolidated best bid and offer (NBBO) need not move at all.

The frozen freshness rule checks only age, timestamp skew and bid < ask, not plausibility. Each disturbed quote was therefore USABLE, and it moved:
- the IEX **midpoint** by half the displacement (contaminating M and the midpoint returns), and
- the **touch** used for modeled execution by the full displacement.

A single 3-second IEX book event landing at an entry or exit offset can then dominate a mean over 33 unique selections. That is consistent with what MARKET-006/007 found.

**Implication for the census.** The question is not "does this predict returns". It is:

1. How common these one-venue quote disturbances are.
2. How long they last.
3. How often they resolve by **same-side recovery** (a book artifact) versus **opposite-side adjustment** (a price move).
4. How much any retrospective result depends on measurement windows that overlap them.

## 1. Retrospective discovery: binding rules

The three events were found **after** looking at outcomes: they were the largest contributors to the Policy B improvement in an analysis chosen after MARKET-005/006/007. They are outcome-selected, and the disturbance concept was formed from them.

Binding rules:

1. **Excluded from every census rate, comparison and control.** Each event, with a ±300 s window on its symbol, is excluded. They are reported only in a separate *motivating-events* table.
2. **No confirmation value.** Whether the census rule detects them is reported as a *calibration check* only. A rule that catches them proves only that it was built with them in view. They never count toward any frequency, duration, recovery or economic statement.
3. **Parameters fixed now, before any census output exists** (§3). They are not revised after seeing the census. Any revision needs a new dispatch, and results under both versions are reported.
4. **Single session, many prior analyses** (MARKET-004/005/006/007 on the same 17 December tape). The census generates hypotheses; it does not test them. Any claim needs sessions not yet acquired. Acquisition is not authorized here and is not proposed as part of this dispatch.
5. **Outcome-blind construction.** Event definitions use only quote and trade data at or before the first detection time. Recovery classes, controls' outcomes and economic consequences are retrospective variables, computed after the event list is frozen and hashed.
6. **Independent of Sentinel alerts.** Detection scans every symbol's quote stream over the whole decision window. Alert membership is attached only afterwards, as a label (§9).

## 2. Data and unit of analysis

- **Source:** the existing sealed archive, with seal `5960405711b1…5390` verified before any output, as in MARKET-005-I and 007-I. The archive is IEX quotes and trades only, with receipt time equal to the exchange timestamp.
- **Unit:** the **quote update** (event time), not the 1-second grid. Every IEX quote update for each of the 10 symbols, 10:05:00–15:54:30 ET (the frozen decision window).
- **Why event time:** the engine samples once per second, so a disturbance shorter than 1 s can be invisible to it, while one lasting 3–4 s can land on a sampled offset. The census records each event's duration and **whether it was visible on the frozen 1-second grid** (any whole second inside the episode with a USABLE disturbed quote).

## 3. Event definition (fixed a priori; primary plus a declared grid, all reported, none selected)

**Notation:** s₀ is the baseline spread, m₀ the baseline midpoint, and b₀, a₀ the baseline bid and ask.

**Baseline** at a candidate quote update received at r:
- the median bid, ask and spread over the USABLE one-second states in [r − 60 s, r − 1 s];
- valid only if at least 80% of those seconds are USABLE, with no halt, no feed gap over 30 s, and no symbol reset in the window.

Otherwise the candidate is **NOT_EVALUABLE** (counted, not dropped silently).

**Conditions.** The update at r starts an asymmetric disturbance if all of these hold:

1. **Displacement (item 1).** One side moves *away* from the other, against its baseline: bid displacement D_b = b₀ − bid(r), ask displacement D_a = ask(r) − a₀. The displaced side has D ≥ max(k·s₀, f bp × m₀).
2. **Opposite-side stability (item 2).** The opposite side has moved at most max(s₀, $0.01) in either direction from its baseline.
3. **Frozen validity.** The quote at r passes the frozen USABLE rule. This is deliberately the same rule that admitted the motivating quotes.

**Thresholds:**
- **Primary:** k = 4, f = 10 bp.
- **Declared grid, reported in full as a descriptive dose-response, never ranked:** k ∈ {2, 4, 8} × f ∈ {5, 10, 20} bp.

The baseline lengths and tolerances are the only other parameters, fixed as above. All three motivating events exceed every grid cell (≥ 26 bp, and ≥ 8·s₀ assuming typical NVDA/AMZN IEX spreads). The grid therefore cannot be "fitted" to separate them, and it gives them no evidential role (§1).

**Contraction class (symmetry check).** One side jumps *toward* the other by the same thresholds with the other side stable. This is the ordinary price-improvement direction. It is counted with the same machinery, so the widening class can be compared with a mechanically similar but economically different event type.

## 4. Variables at detection: observable at or before r (items 3, 4, 5)

- **Prior spread and quote-state baseline (3):**
  - s₀ and its 60 s minimum and maximum;
  - USABLE share of the baseline;
  - counts of STALE, SKEW and INVALID seconds;
  - the age of the last quote before r;
  - the number of distinct bid and ask price levels seen in the baseline (a thin-book proxy).
- **Quote age and update intensity (4):**
  - quote updates in (r − 5 s, r] and (r − 60 s, r];
  - IEX trades and shares in those windows;
  - whether an IEX trade printed at the about-to-vanish price in (r − 1 s, r] (consistent with execution rather than cancellation; IEX data cannot distinguish the two).
- **First observable detection time (5):**
  - r is the receipt time of the first qualifying update. In this archive receipt equals the exchange timestamp, so r is a **lower bound** on when a live observer could detect it. Real-time detectability needs live capture (open MARKET-003 items B1–B5).
  - The first whole second at which the frozen 1 s sampler would see it is also recorded, with the lag.

## 5. Episode evolution: retrospective, after the event list is frozen (items 6, 7, 8)

Each event is followed in event time and classified at the **fixed horizons H ∈ {1, 2, 3, 5, 10, 30, 60, 300} s** after r. All horizons are reported; no horizon is preferred.

| Class | Rule at H (USABLE quote at r + H required; else UNOBSERVABLE, no forward fill) |
|---|---|
| RECOVERED (6) | Displaced side within max(s₀, $0.01) of its baseline price, and opposite side still stable |
| ADJUSTED (7) | Opposite side has moved toward the displaced side by at least 50% of the displacement (consistent with a genuine IEX price move) |
| DETERIORATED (6) | Displacement at least 1.5× its value at r, or a further same-side move |
| PERSISTENT_WIDE (8) | Spread ≥ 2·s₀ and none of the above |
| OTHER | None of the above, including both sides having moved |
| UNOBSERVABLE | No USABLE quote at r + H (STALE, SKEW, INVALID, HALTED, NO_QUOTE recorded) |

**Also recorded:**
- the exact episode **duration**: time to first RECOVERED or ADJUSTED update in event time, censored at 300 s;
- the count of re-displacements ("flickers") inside the episode;
- the maximum displacement;
- the IEX trades printed during the episode and their prices relative to the baseline and displaced quotes.

## 6. Clustering and duplicate suppression (item 9)

- **Same symbol.** One event per episode. After detection, no new event on that symbol until the episode is RECOVERED, ADJUSTED, or reaches 60 s. Repeated displacements inside count as flickers of one episode. Episodes are also reported with a stricter 300 s refractory period as a declared sensitivity.
- **Cross-symbol.** Events on different symbols with detection times within 5 s form a **cluster**. Results are reported per event and per cluster. A cluster spanning index ETFs (SPY, QQQ, IWM) and constituents is flagged *possibly market-wide*. A singleton is flagged *possibly venue-local*. This is a proxy only (§10).
- **Inference unit.** For any summary, the unit is the cluster within a session-hour. With one session, everything is descriptive.

## 7. Matched non-disturbance controls (item 10)

For each event (and each cluster), choose control times by **calendar hash**: `sha256(date|seal|CTRL|event_id|j)`, j = 1..3. The draw is outcome-blind, and an unavailable control is **reported and not replaced** (the MARKET-005-I rule).

- **Same symbol, same session-hour.** A calendar second at least 300 s from any detected episode on that symbol (under any grid cell), with a valid baseline. Matching is by exact stratum, using strata fixed now:
  - baseline-spread tertile, computed per symbol over the whole window *before* events are scanned;
  - update-intensity tertile;
  - half-hour of day.

  A control falling outside the event's stratum is UNAVAILABLE.
- **Same second, other symbols.** Symbols with no episode within ±300 s, for market-wide co-movement.
- **Measurement.** Controls are measured on the identical horizons and variables. Contrasts are event − control within stratum, reported per stratum with unsupported strata listed (the MARKET-005-I composition rule).

## 8. Economic execution consequences (item 11)

**Separated into three layers, never merged:**

1. **IEX-displayed counterfactual.** What the frozen modeled execution (long: buy at IEX ask, sell at IEX bid; frozen 0/1/2¢ fees) would record if an entry or exit offset fell inside an episode. This is computed for all census events and controls at the fixed offsets of MARKET-007-I relative to r. It is labelled **"IEX-displayed, not executable-verified."**
2. **Executability caveat.** Under Regulation NMS order protection, a marketable order is not executed at a price inferior to a protected quote elsewhere. It is routed away or held, so a fill at a displaced IEX bid or ask far from the NBBO is implausible. Without consolidated quotes, the census **cannot bound** realistic fills. Every economic figure carries the status **CONSOLIDATED_UNKNOWN**.
3. **Contamination sensitivity of earlier results (the decision-relevant output).**
   - The frozen census episode list (primary cell) defines an *exclusion set*: any measurement offset (entry or exit at 30/60/330/360 s) falling inside an episode, or within 5 s of its end, on that symbol.
   - MARKET-007-I's grid and decompositions are recomputed for policies A, B and C, selected and placebo legs, with and without the excluded legs. The motivating-event exclusion (§1.1) is reported separately, so the two cannot be confused.
   - This uses no outcome to define the exclusion. It applies identically to every policy and leg, and it selects no delay.

## 9. Relation to Sentinel alerts (outcome-blind ordering)

Only after the census list is frozen and its SHA-256 recorded, label each episode with three things:
- whether any MARKET-005-E alert (any policy or observer, either leg) had a decision second or measurement offset inside it;
- whether it overlaps the motivating events;
- its distance from the nearest alert.

Report the share of alert measurement offsets affected and the share of episodes touching alerts. These are labels, not selection criteria.

## 10. IEX-only versus consolidated liquidity (item 12)

- Everything measured is **IEX's own displayed top of book** (Alpaca IEX feed), one venue among many. A one-sided IEX jump most often means IEX's best order left and IEX's next level is far away. The consolidated NBBO may be unchanged, and consolidated liquidity may be undisturbed.
- **Proxies available without new data, all weak:**
  - cross-symbol simultaneity (§6);
  - IEX trade prints at or near the displaced price;
  - opposite-side adjustment (§5);
  - recovery speed. Sub-second same-side recovery is typical of a single venue's book refilling.
- **None identifies consolidated behaviour.** Every event carries `consolidated_status = UNKNOWN`. Consolidated (SIP) quotes for the same session would be required to tell venue-local from market-wide events and to bound executable prices. That would be a new acquisition and is outside this dispatch.
- The census therefore describes **IEX quote resiliency**, not market liquidity resiliency. It must not be reported as the latter.

## 11. Prior art (item 13): what is known, and what this census adds

I read none of the papers below in full. Each is cited for its general place in the literature, and no census parameter or conclusion depends on a specific number from them.

- **Liquidity dimensions and resiliency.**
  - [Kyle 1985](https://doi.org/10.2307/1913210) (not read in full) names resiliency, the speed at which prices recover from uninformative shocks, as a dimension of liquidity beside tightness and depth.
  - [Biais, Hillion & Spatt 1995](https://doi.org/10.1111/j.1540-6261.1995.tb05192.x) (not read in full) documents order-book replenishment after liquidity is consumed.
  - [Degryse et al. 2005](https://doi.org/10.1007/s10679-005-7590-6) (not read in full) and [Large 2007](https://doi.org/10.1016/j.finmar.2006.09.001) (not read in full) measure how a limit order book's spread and depth recover after aggressive orders, using event-time models of replenishment. The census's RECOVERED/ADJUSTED split and duration are a descriptive analogue on a single venue's top of book.
  - [Foucault, Kadan & Kandel 2005](https://doi.org/10.1093/rfs/hhi029) (not read in full) models resiliency as arising from liquidity suppliers' patience.
  - [Obizhaeva & Wang 2013](https://doi.org/10.1016/j.finmar.2012.09.001) (not read in full) models execution cost as depending on how fast the book recovers.
- **Quote withdrawal, fleeting orders and quote volatility.**
  - [Hasbrouck & Saar 2007/2009](https://doi.org/10.2139/ssrn.994369) (not read in full) documents fleeting limit orders cancelled within seconds.
  - [Hasbrouck & Saar 2013](https://doi.org/10.1016/j.finmar.2013.05.003) (not read in full) studies millisecond-scale strategic order activity.
  - [Hasbrouck 2018](https://doi.org/10.1017/s0022109017001053) (not read in full) measures short-term volatility in bids and offers that exceeds what fundamentals imply. This is the closest analogue: rapid bid/offer movements that do not reflect price changes.
  - [Egginton, Van Ness & Van Ness 2016](https://doi.org/10.1111/fima.12126) (not read in full) studies bursts of quote activity ("quote stuffing") and their association with degraded liquidity.
- **Fragmentation: why a single venue's quote can vanish while the market does not.** [van Kervel 2015](https://doi.org/10.1093/rfs/hhv023) (not read in full) shows liquidity providers posting duplicate orders across venues and cancelling them on one venue after trades on another. This is directly relevant to one-sided IEX withdrawals that recover within seconds.
- **IEX's own quote-instability machinery.**
  - IEX operates a Crumbling Quote Indicator built from the quoting activity of other exchanges' protected quotes. Its SEC filings describe rule families for disappearing bids and offers, quote-size imbalance, locked or crossed markets and quotation-price changes, with the indicator on for 2 ms ([IEX filing, SEC 2022](https://www.sec.gov/files/rules/sro/iex/2022/34-96416.pdf); [SEC 2017](https://www.sec.gov/files/rules/sro/iex/2017/34-81484.pdf)).
  - Bishop's account of the signal's origin ([Bishop, The Evolution of the Crumbling Quote Signal](https://www.cb.cityu.edu.hk/ef/doc/GRU/HFT%202017/The%20Evolution%20of%20the%20Crumbling%20Quote%20Signal.pdf), not read in full) and the economics of delayed messaging ([Aldrich & Friedman 2017](https://doi.org/10.2139/ssrn.2999059), not read in full) concern *consolidated* quote transitions seen from IEX.
  - **The census's object is the reverse:** IEX's own displayed quote, without the consolidated context the CQI uses.
- **Abrupt short-lived dislocations and speed.**
  - [Johnson et al. 2013](https://doi.org/10.1038/srep02627) (not read in full) catalogues sub-second extreme price events.
  - [Budish, Cramton & Shim 2015](https://doi.org/10.1093/qje/qjv027) (not read in full) analyses stale-quote sniping in continuous markets. It is relevant to why a displaced quote could be hit or withdrawn within milliseconds.

**Assessment.** Resiliency and transient quote behaviour are well studied in consolidated or full-depth data. Nothing in this archive can contribute to that literature beyond a single-venue, single-session description.

The census's value is **internal**: to quantify how much of Sentinel's retrospective outcome measurement is driven by IEX-specific top-of-book artifacts, and to prevent those artifacts being mistaken for signal. Hasbrouck's bid/offer volatility and van Kervel's cross-venue cancellations are the strongest prior reasons to expect such disturbances to be frequent, short and venue-local.

## 12. Outputs proposed for a future MARKET-008-I (not authorized here)

**Release gate:** archive seal and, for §8.3 and §9, the MARKET-005-E and 007-E integrity checks already implemented.

**Outputs:**
- **Frozen episode list:** primary cell plus the declared grid, with SHA-256, written before any retrospective variable is computed.
- **Census tables:**
  - counts by symbol, session-hour and side;
  - visibility on the 1 s grid;
  - durations;
  - class mix at each fixed horizon;
  - flickers;
  - clusters;
  - NOT_EVALUABLE counts;
  - the contraction-class comparison.
- **Event-minus-control contrasts** by stratum, with unsupported strata and unavailable controls listed.
- **The three-layer economic report** (§8), including the MARKET-007 contamination sensitivity.
- **Motivating-events table:** calibration only, excluded from everything else.

**Compute:** a single linear pass over each symbol's quote updates (the archive's 7.6M records include trades), plus fixed lookups. Smaller than one MARKET-005 replay. Tests are synthetic.

## 13. Explicit prohibitions carried into implementation

- No threshold, horizon or delay search; the grid in §3 and the horizons in §5 are exhaustive and fixed.
- No use of the three motivating events, or of any outcome, in defining events, baselines, strata or controls.
- No forward filling of non-USABLE quotes.
- No statement about consolidated liquidity, executability or profitability from IEX data alone.
- No financial activation.
