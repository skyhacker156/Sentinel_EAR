# MARKET-COUNTERPOSITION-001-A | Conditional signal failure

Sentinel Labs / Subutai / MARKET-COUNTERPOSITION-001-A · Claude · 22 December 2026

**Verdict: ADMIT, for one frozen historical test on SPY and nothing more.** No live collection is justified yet.

- **I expect it to end in STOP.** My judgement is under a 10% chance of survival. The closest published test found
  almost nothing before costs.
- **It is still worth one run** because it is free, uses price bars only, and has enough events to give a clear no.
- **Even a pass would be small.** A net edge of half a basis point (bp, 0.01%) earns about $0.15 a trade on $3,000.
  That is roughly $37 to $196 a year.
- **Nothing starts** until the MARKET-014-A probe passes and you authorize the acquisition separately.

Design and literature only. No market data, implementation, connection or orders. HFX-001 STOP and MARKET-15M-001-A
HOLD preserved. Activation NONE.

---

## Stage 1. Foundations

### What is established

**Breakouts can speed up, and stops are one reason.** In currency markets, stop-loss orders cluster just beyond round
numbers, and prices move unusually fast after crossing those levels
([Osler 2003](https://doi.org/10.1111/1540-6261.00588) (not read in full)). The response to stop orders is larger and
lasts longer than the response to profit-taking orders
([Osler 2005](https://doi.org/10.1016/j.jimonfin.2004.12.002) (not read in full)). That work used a bank's actual
order records. It did not infer orders from charts.

**Simple breakout rules have not shown a dependable edge once data snooping and costs are counted.** None of 7,846 intraday
rules on SPY survived correction for data snooping. Channel breakouts were one of the five families, with five-minute
data from 2002 and 2003 ([Marshall 2008](https://doi.org/10.1016/j.jempfin.2006.05.003) (not read in full)). An
opening-range breakout on QQQ was reported as profitable for 2016 to 2023
([Zarattini 2023](https://papers.ssrn.com/abstract=4416622) (not read in full)). An independent web replication on
Nasdaq-100 contracts matched its gross result, then found
[about zero after spread and slippage](https://www.mql5.com/en/blogs/post/776235).

**Short-horizon reversal is real but small.** Across individual US stocks, 15-minute returns reverse more than any other
intraday horizon, with a correlation of −2.7%. The effect is weaker in large stocks, and the paper tested no index fund
([Baule 2025](https://doi.org/10.2139/ssrn.5227714)). At SPY-like volatility that correlation would be worth about 0.4
to 0.9 bp on a one- to two-standard-deviation move (my arithmetic). SPY itself shows a mix of momentum and reversal
depending on move size, but the paper reporting it gives no size in basis points and no costs
([Vlasiuk 2025](https://arxiv.org/abs/2511.06177)).

**Order flow moves prices, but its forecasting value fades fast.** In large NYSE stocks, order imbalance predicted
returns for up to 30 minutes in 1996 and only for 5 minutes by 2002
([Chordia 2005](https://doi.org/10.1016/j.jfineco.2004.06.004)). In S&P 500 futures, order-flow shocks now fade almost
entirely within a second ([Takahashi 2025](https://arxiv.org/abs/2508.06788) (not read in full)).

**Crowding needs position data.** Published work measures it from
[hedge fund holdings](https://consensus.app/papers/details/w:87d24cd6-8d4f-405d-b229-7de46fdb4931/?utm_source=claude_desktop)
(Brown 2021 (not read in full)), not from price charts. This design therefore makes **no claim about trapped traders**.
It tests a price event only.

**Adverse selection is a cost of trading, not a bonus.** The spread exists partly because some counterparties know more
([Glosten 1985](https://doi.org/10.1016/0304-405X%2885%2990044-3) (not read in full)). A resting order is more likely
to fill when the price is moving against it. The design assumes paid, marketable orders throughout.

### The closest direct tests

| Study | What it tested | Result |
|---|---|---|
| [Mesfin 2026](https://arxiv.org/abs/2605.04004), preprint, Micro Nasdaq futures | 6,442 events where price pierced a session extreme, then closed back inside | **Both directions lost money after costs.** Movement before costs was 0.2 to 0.8 points, about 0.1 to 0.7 bp |
| [Taylor 2026](https://arxiv.org/abs/2610.35887), preprint, Nasdaq-100 futures | False break of the overnight range, 484 days, direction to the close | **No general edge.** 46.9% right on bullish signals, 39.9% on bearish |
| [Syed 2026](https://consensus.app/papers/details/w:ecd85d73-c091-4618-aad8-c4e65f61ee39/?utm_source=claude_desktop), self-published (not read in full), Nasdaq-100 contract | First break of the 10:00 to 10:30 range, 230 sessions | The close was beyond the break level on only 45% of days. The mechanical rule showed no reliable edge |

SPY's cost at Alpaca is about 0.5 to 0.6 bp before slippage, so Mesfin's best case would roughly break even. That paper
does not state its holding time or its exact close-back rule, so it is strong discouragement, not a refutation.

### Is anything unresolved?

**Scientifically, little. Practically, one narrow point.** Two established effects point in opposite directions:

- **Stop cascades** suggest a failed breakout should keep moving back.
- **Ordinary reversal** suggests most of the snap-back has already happened by the time failure is visible.

I found no study that settles which wins for SPY after a real confirmation delay, inside a hard 15-minute limit, against
a reversal entered at the same moment, at today's costs. That is the question admitted here. It would be a trading
result, not a discovery.

---

## Stage 2. Design

### One rule, four fixed numbers

| Step | Definition |
|---|---|
| **Range** | Highest high and lowest low of the previous **30** completed one-minute bars, same session |
| **Initial signal** | A bar closes above that high (long) or below that low (short). This close is **minute 0** |
| **Observation delay** | Wait until the close at **minute 5**. No action before it |
| **Failure confirmed** | The minute-5 close is back inside the old range. Otherwise the breakout is "holding" |
| **Executable entry** | Opening price of the bar that starts at **minute 6**. One minute is left spare for a real order |
| **Absolute deadline** | Exit at **minute 15**, always. The position lasts 9 minutes |
| **No overlap** | No new signal until minute 15 has passed |

Signals run from the 10:00 bar to the 15:44 bar, Eastern time. Shortened sessions are excluded.

**Why a rolling range and not the opening range?** The opening range gives at most one first break a day: about 1,050
failures in eleven years, able to detect only a 1.2 to 1.7 bp net edge. The rolling range should give over 10,000.

**Why one fixed checkpoint?** Acting "as soon as it fails" gives every trade a different entry time and holding period.
A single checkpoint keeps the comparisons exact.

### Arms

| Arm | Position | Entry to exit |
|---|---|---|
| **A. Follow** | With the breakout | Minute 1 to 15 |
| **B. Reverse everything** | Against every breakout | Minute 1 to 15 |
| **A6, B6. Same, delayed** | As A and B | Minute 6 to 15 |
| **C. Reverse failures only** | Against confirmed failures | Minute 6 to 15 |
| **D. Random direction** | Coin flip at C's exact times, 10,000 draws | Minute 6 to 15 |
| **E. No trade** | None | Zero |

**B6 is the control that matters.** Comparing C with B mixes information with a later entry. The clean test of
incremental information is the reversal return after failures minus the reversal return after holding breakouts, both
from minute 6.

### The main trap

I ran a random walk with **no edge at all** through this rule. Measured from the signal price, its failures appear to
earn **8.6 bp**. From the extreme they appear to earn 11.4 bp. From the executable entry they earn **zero**. A failure
is defined by a move that has already happened. Chart examples of failed breakouts nearly always count it.

### What will be reported

- **Direction and money separately.** Accuracy, average win, average loss, then net return. Only money decides.
- **Failure frequency, coverage** (share of breakouts and sessions traded) and **opportunity left** after confirmation.
- **Net expectancy** per trade and per session at three costs: 0.6 bp (measured), **1.0 bp (base)**, 2.0 bp (stress).
- **Adverse excursion**, using one-minute highs and lows. No stop-loss, because that would add a tuned number.
- **Long-only results** (failed downside breaks), since the other half needs short selling.
- **A look-alike check:** the same five-minute pullback without any breakout. It shows whether the broken level matters.
  It cannot change the verdict.

**Planning values, assuming a random walk at 4.05 bp a minute. Not market results:**

| Quantity | Planning value |
|---|---|
| Breakouts and failures per session | 13 and 5.2, a 40% failure rate |
| Average move left after confirmation | 9.7 bp, 80% of what an entry at minute 1 has |
| Accuracy needed to break even at 0.6 / 1.0 / 2.0 bp | 53.1% / 55.2% / 60.3% |
| Adverse excursion on $3,000, median / 95th / 99th percentile | $2.26 / $6.97 / $9.09. Real tails will be fatter |
| Smallest net edge the test can reliably see | 0.3 to 0.5 bp |

### Safeguards

- **Look-ahead:** the range uses completed bars only. The entry is always later than the checkpoint.
- **Threshold selection:** 30, 5, 6 and 15 are fixed here, before any data. One run, no grid, no variants.
- **Overlap:** one position at a time, and errors are calculated by session.
- **Two tests on one market:** the bar is set at t ≥ 2.24 to allow for MARKET-EDGE-001-C1 as well.
- **Data already seen:** the sample ends 30 November 2026, before the 15 and 17 December sessions. The published
  literature covers much of this period, so the history is not truly unseen.

### Rejection criteria, first match wins

These are proposals. None is adopted.

1. **Existing limit.** If your HFX-001 rule applies (cost at most a tenth of the average move), check it first, using
   move size only. Fail: **STOP**. At 1.0 bp my planning ratio is **0.103, right on the line**.
2. **Data invalid.** More than 2% of sessions unusable, fewer than 3,000 failures, or a standard error above 0.5 bp:
   **no conclusion**.
3. **No edge.** C's net return at 1.0 bp is zero or less, or its t is below 2.24: **STOP**.
4. **No added information.** Failure minus holding is zero or less, or its t is below 2.24: **STOP**.
5. **Not better than chance.** C is not above 97.5% of the random draws: **STOP**.
6. **Unstable.** Net return is zero or less in either half of the sample, or once the best 1% of sessions are removed:
   **STOP**.
7. **Survives.** If it also loses at 2.0 bp, it is labelled **cost-sensitive**, and measured spreads decide next.

A STOP closes this rule for good. No rerun with other numbers. QQQ is tested only if SPY survives, with the same rule,
and can only downgrade the result.

---

## Stage 3. Infrastructure

| Component | Finding |
|---|---|
| **MARKET-014-A probe** (`61b10d1d`) | Its verified download function pages correctly for other dates, which I checked with made-up responses, and it refuses redirects. It needs a thin wrapper, not a rebuild. **Not yet run** |
| **MARKET-004-I collector** (`d5a3d77`) | Not suitable as it stands. It is fixed to the IEX feed and follows redirects, the defect Codex rejected in the first probe |
| **Rule evaluator** | Does not exist. Needs separate authorization and a Codex check before any data arrives |

**Historical or live?** History is sufficient, and live collection would be the wrong first step. A year of live
sessions gives about 1,300 failures, enough to see only a 1.0 to 1.6 bp net edge. History gives over 10,000 at once.

**Quotes and trades?** Not needed for the main test, because failure is defined by price. Quotes matter only later, to
measure the real spread at the entry times. WebSocket matters only for a forward test of timing and fills.

### Acquisition budget (proposal, not authorized)

| Stage | Condition | Data | Ceiling | Cost |
|---|---|---|---|---|
| **0** | Your authorization | Existing probe | 44 requests | $0 |
| **1** | Probe passes, evaluator verified | SPY one-minute SIP bars, 4 Jan 2016 to 30 Nov 2026, unadjusted | **393 requests**, about 290 MB | $0 |
| **2** | SPY survives | QQQ, same request | 393 requests, about 290 MB | $0 |
| **3** | SPY and QQQ survive | SIP quotes at 200 sampled trades, entry and exit | 400 requests | $0 |

No paid plan, no IEX substitute, no recurring collection. Any forward test needs its own dispatch.

---

## Founder decisions

1. **Run the MARKET-014-A probe?** Everything here waits on it. I recommend yes.
2. **Does HFX-001's one-tenth limit apply to SPY?** Until you rule, I treat it as applying. I recommend reporting it
   without letting it decide, because the net-return test asks the same question directly.
3. **Which test goes first?** If you fund only one, I recommend **MARKET-EDGE-001-C1**. It tests a SPY effect with a
   peer-reviewed study behind it. This one has mostly negative evidence behind it.
4. **Is short selling at 1× allowed?** If not, only failed downside breaks can be traded, about half the events.

## Limits

- Author work, not independently checked.
- The planning values assume constant volatility and no jumps. Real event counts, moves and tails will differ.
- Same-day reuse of sale proceeds at 1× is unresolved (MARKET-15M-001-C). It separates about $37 from about $196 a year.
- Two of the three closest tests are single-author preprints and the third is self-published. The web replication is not
  peer reviewed.

Coverage: except where marked, papers were read as an automatic summary of their full text, not the text itself, so
check an exact number before reuse. The replication is a web post. Crossref was busy, so the arXiv papers were matched
to their arXiv records only, and retraction checks cover Osler, Marshall, Chordia, Baule and Glosten.
