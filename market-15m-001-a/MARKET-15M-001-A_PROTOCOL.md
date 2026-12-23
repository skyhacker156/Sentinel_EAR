# MARKET-15M-001 — Protocol v1 (freeze candidate)

Prepared by Claude, 22 December 2026. **Not adopted and not authorized to run.** The founder's
authorization freezes this text by its SHA-256. Any later change is a new protocol. Activation NONE.

## 1. Question
After observation of an instrument begins, could a $50 long round trip finish within 15 minutes and clear
all costs? How often, and what accuracy would a trader need? The study is descriptive. **Hindsight
opportunity is not a predictive edge**, and no result here can show one.

## 2. Sample
- **Instruments:** BTC/USD, ETH/USD, SOL/USD, LTC/USD on Alpaca US. No substitutes.
- **Period:** 2025-12-01T00:00Z inclusive to 2026-12-01T00:00Z exclusive.
- **Windows:** T0 at every UTC quarter hour, so windows never overlap: 35,040 per instrument.
- **Volatility regime:** standard deviation of 1-minute log returns over the 24 h before T0, split into
  thirds within each instrument. It uses only information available at T0. The cut points use the whole
  year, so regimes are descriptive. Windows without a full prior 24 h are left out of regime tables only.
- **Exposure:** the run reveals move sizes for this year. Record it, and never tune a later study on it.

## 3. Timing
- **Delays d:** 0, 1, 3, 5 and 10 minutes. **Primary: 1 minute.**
- No entry before T0 + d. Every exit at or before **T0 + 15 minutes**. There are no extensions.
- Holding time is therefore at most 15 − d minutes.

## 4. Returns, always reported separately
Net return = (1 − f)² × (bid at exit ÷ ask at entry) − 1, with slippage from §5. Long only.

| Label | Data | Entry | Exit | Status |
|---|---|---|---|---|
| **U** | 1-minute bars | Lowest low | Highest high in the same or a later bar | **Theoretical upper bound.** Not executable |
| **X** | Quotes | Best ask in hindsight | Best later bid in hindsight | Executable ceiling. Unachievable in practice |
| **X10** | Quotes | As X, using the worst ask over the next 10 s | As X, using the worst bid over the next 10 s, all before the deadline | **Primary ceiling.** Allows a human reaction time |
| **H** | Quotes | First valid ask at or after T0 + d | Best later bid in hindsight | Partly hindsight |
| **D** | Quotes | First valid ask at or after T0 + d | Last valid bid before the deadline | **No hindsight.** The base case |

- **Adverse excursion:** lowest bid between entry and exit ÷ entry ask − 1, for H and D. It is not
  reported for U, X or X10, where a hindsight entry hides it. Report median, 90th percentile and worst.
- **Valid quote:** 0 < bid < ask, both sizes above 0, and at most 60 s old at the moment used
  (the earlier Agora rule). A quiet quote can still be live, so a tighter limit would drop good windows.
- **Missing data:** count by reason (`no_quote`, `stale_quote`, `missing_bar`). Never fill in.
  `insufficient_size` counts as infeasible, not missing.

## 5. Costs and size
| Item | Primary | Also reported |
|---|---|---|
| Fee per side | **25 bp** (Alpaca taker, tier 1) | 0, 2 and 15 bp. The 15 bp maker case ignores fill risk |
| Spread | Actual quotes in Stage 2, zero in Stage 1 | Median and 90th percentile by instrument and regime |
| Slippage per side | **0 bp** | 1, 2, 5 and 10 bp |
| Position | **$50** | $15, $25, $75, $100, $500 and $3,000 |

A size is feasible only if displayed size covers it at both entry and exit. Larger sizes are reported as
**unsupported**. No market-impact model is applied.

## 6. Measures
1. **Clearing rate:** share of windows with net return above 0, by label, delay, fee and slippage. Also the
   share above +10 bp and +25 bp, and results in dollars.
2. **Break-even accuracy:** p\* = ½(1 + cost ÷ m), where m is the mean absolute midpoint move from T0 + d to
   the deadline. Cost includes the median spread. Report overall and by regime. Above 100% means impossible.
3. **Concentration:** clearing rate by instrument, regime and month, and the share of all clearing windows
   that fall in the ten busiest days.
4. **Any-instrument rate:** share of windows where at least one instrument clears.

**Uncertainty:** bootstrap of whole UTC days, all instruments together, 2,000 draws, seed 20261222.
Decision intervals are 98.75% (95% shared across four instruments).

## 7. Decision rule
Two conditions per instrument, at delay 1 minute, 25 bp, zero slippage and $50. **Both thresholds are my
proposals. The founder sets them before the freeze.**

| Condition | Met | Failed |
|---|---|---|
| **C1, exists:** X10 clearing rate at least **10%** | Interval wholly at or above 10% | Interval wholly below 10% |
| **C2, capturable:** p\* at most **60%** in the highest-volatility third | Interval wholly at or below 60% | Interval wholly above 60% |

- **STOP** for an instrument if either condition fails.
- **FEASIBLE IN PRINCIPLE** if both are met. This authorizes nothing and claims no edge.
- **INCONCLUSIVE** otherwise.
- **Overall STOP** if all four instruments STOP.

**Expected result, stated now: STOP on C2 for all four**, because C2 needs mean 15-minute moves of about
250 bp. The other delays, fees, slippage levels and sizes are descriptive and cannot change the verdict.

## 8. Stages
**Stage 1, bars.** Compute U, m and p\* at zero spread. Zero spread understates cost, and U is at least as
large as X10 if bars contain every quote midpoint. So Stage 1 can **only STOP or continue**.
- **Bound check:** fetch quotes for 25 windows per instrument, chosen as in Stage 2. If X exceeds U in any of
  them, U is not a bound and Stage 1 may not stop on C1.
- An instrument stops if its U rate at delay 1 fails C1, or its p\* fails C2. C2 does not depend on the bound.
- If all four stop, the study ends without Stage 2.

**Stage 2, quotes, surviving instruments only.**
- **Candidates:** windows where U clears 25 bp fees at delay 0. No other window can clear, if bars contain
  every quote midpoint.
- **Sample:** 200 candidates and 50 non-candidates per instrument. Choose the smallest SHA-256 values of
  `MARKET-15M-001|symbol|T0`, where T0 is written as `YYYY-MM-DDTHH:MM:SSZ`.
- **Estimate:** weight the two groups by their share of all windows.
- **Bound check:** report every sampled quote midpoint outside its bar's high–low range. If any
  non-candidate clears on X, the bound has failed. Report the weighted estimate and the failure.

## 9. Acquisition budget (hard limits)
| | Stage 1 | Stage 2 | Total |
|---|---|---|---|
| Requests, retries included | 500 | 1,700 | **2,200** |
| Response bytes | 512 MiB | 1 GiB | 1.5 GiB |
| Rows | 3,000,000 | 4,200,000 | 7,200,000 |
| Expected | About 320 requests | Up to 1,000 windows | At most about 14 min at the earlier pace |

- **Host:** `data.alpaca.markets` only, GET only. Paths `/v1beta3/crypto/us/bars` (1Min) and
  `/v1beta3/crypto/us/quotes`. No keys, account, WebSocket or order endpoint. **$0.**
- At least 0.35 s between requests, and page size 10,000.
- **One run.** Reaching a limit ends that stage as INCOMPLETE. Seal what exists and do not rerun.
- Raw data stays on the founder's machine. Publish only hashes and aggregates.

## 10. Integrity gates
Any failure gives **DATA-INVALID**, with no verdict:
- more than 5% of an instrument's 1-minute bars missing, or any duplicate bar with different values;
- timestamps out of order or outside the requested range;
- in Stage 2, more than 10% of an instrument's sampled windows with no valid entry quote;
- a seal, protocol or code hash that does not match.

## 11. Implementation requirements (for a later dispatch)
- **Base:** Agora `csl001_alpaca_probe.py` at `97b743f`. Changes: four symbols, 1-minute bars, page size
  10,000, a response cap raised to match, and the window sampler.
- **Synthetic tests before any request:** a planted cost-clearing move; the same move finishing one second
  late; a high before its low; an exactly break-even trade; a 5-second spike that X counts and X10 rejects;
  too little size on one side; missing quotes; and each budget limit.
- **Independent verification:** Codex checks the code before any request and recomputes the verdict after.

## 12. Out of scope
Prediction, selection rules, shorting, leverage, maker-fill modelling, other instruments or venues, live
recording, and paper or live orders. A STOP closes only this question: long round trips within 15 minutes,
on these four instruments, at this venue and cost.
