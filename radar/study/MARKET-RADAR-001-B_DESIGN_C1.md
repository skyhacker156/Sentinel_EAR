# MARKET-RADAR-001-B-C1 — Corrected study design (Claude)

Founder dispatch SUBUTAI — MARKET-RADAR-001-B-C1, 2026-12-20, after Codex review (ADMIT concept / HOLD
implementation) of `20c44a8`. **Documentary only**, under charter A2: no implementation, evaluation, browser
work or data. The original question and the verified Radar (`7ad72d3`) are preserved. HFX-001 STOP
preserved. Activation NONE.

This version **supersedes §3–§4 of `MARKET-RADAR-001-B_DESIGN.md`**, which is kept unchanged. §1–§2
(feasibility, screening) and §5 (scope of claims) stand, except where noted in §8 below.

## 1. Question (unchanged)
Does a Radar compression episode carry information about forward realised range **beyond the prevailing
volatility level**? This is non-directional and non-economic.

## 2. Data, dates and replication hierarchy (frozen)

| Item | Rule |
|---|---|
| Primary | COINBASE:BTCUSD, **1D**, confirmed bars only |
| Replication | COINBASE:ETHUSD, 1D, identical rules. Interpreted only after the primary is classified |
| 1h | **Removed from the study.** The earlier 1h replication reference is withdrawn: its 5K-bar window rolls and cannot be frozen |
| Eligibility window | Event bars dated **2017-01-01 to 2026-11-25** inclusive (UTC). The end date leaves 5 bars to mature before 2026-11-30 |
| Data cut-off | No bar after **2026-11-30** is read |
| Bars before 2017-01-01 | Used only as warm-up history. The earlier pre-2017 "sensitivity" is withdrawn: one rule, no alternatives |

## 3. Definitions

**Inputs.** All are computed at the event bar's close with the Radar's frozen parameters:
- band-width percentile: BW over 20 bars, percentile over 200;
- ATR14;
- ATR percentile: `ta.percentrank(ATR14, 200)`.

**Missing bars.** A bar is a *gap* if its time differs from the previous bar's by more than 1 day, or if
it has na or zero range.

**Warm-up and eligibility.** A bar t is **eligible** only if all of these hold:
- (a) it lies in the eligibility window;
- (b) at least 250 consecutive gap-free bars end at t. That covers 20 for BW, 200 for its percentile and
  14 for ATR, with margin; 250 ≥ 20 + 200 and ≥ 14 + 200;
- (c) BW, BW percentile, ATR14 and ATR percentile are all non-na;
- (d) bars t+1…t+5 exist, are confirmed and are gap-free, which is maturity. Immature or gapped windows
  are **excluded and counted**.

**Strata.** ATR-percentile quintiles at t: [0,20), [20,40), [40,60), [60,80), [80,100].

**Event.** An eligible bar with BW percentile ≤ 20 whose previous bar had BW percentile > 20, i.e. the
first bar of a compression episode.
- **No window reservations.** Every qualifying first bar is an event, even if its forward window overlaps
  an earlier event's. The resulting dependence is handled in §4, not by deleting events.

**Baseline.** **Every** eligible bar with BW percentile > 20.
- Compression bars that are not episode starts belong to neither group.
- The rule is fully deterministic and uses no outcome information. There is no sampling, so no baseline
  choice can exclude events.

**Primary endpoint (one).** The forward window is t+1…t+5, and the ratio is computed at t:

  Y = ln( Σ TR over those 5 bars ÷ (5 × ATR14 at t) )

TR is true range, i.e. the **cumulative true range**. This is **not** the 5-day high–low range (max high
− min low), which is a different, smaller quantity and is not computed. No secondary endpoint is tested.

## 4. Estimation and dependence

**Unit of inference: the calendar quarter (block).** Volatility clusters, so neighbouring bars and
overlapping windows are dependent. Assigning each bar to the quarter of its date t, and inferring across
quarters rather than across events, absorbs within-quarter dependence. That includes overlap and shared
baseline means.

**Within quarter q and stratum s:**
- e = mean Y over events;
- b = mean Y over baseline bars.
- The cell is **usable** if it has ≥1 event and ≥10 baseline bars.
- Events in unusable cells are **unmatched**: excluded and counted.

**Quarter difference:** D_q = Σ_s n_event(q,s)·(e − b) ÷ Σ_s n_event(q,s), over usable cells. A quarter
with ≥1 usable cell is a **valid block**.

**Estimate:** D̄ = mean of D_q over valid blocks, unweighted. Standard error is the SD of D_q / √B, where
B is the number of valid blocks. The **90% two-sided t-interval** uses df = B − 1, which is equivalent to
two one-sided 95% bounds. Baseline-mean estimation error is inside each D_q, so it is carried into the
between-block variance.

**Residual dependence:** adjacent quarters may still correlate. As a stated limitation, the interval is
**approximate**. Half-year blocks are reported **descriptively** only and do not change the classification.

**Pine feasibility:**
- per-quarter accumulators (5 strata × {event, baseline} × {n, ΣY}) are finalised once all of a quarter's
  windows have matured;
- an array of D_q;
- end-of-history mean and SD.
- t critical values come from a hard-coded table for df 19–60, with z = 1.645 above that.
- O(1) work per bar, no loops over history, within the Basic 20 s limit.

## 5. Outcome classification (applied in this order)

| Order | Condition | Classification |
|---|---|---|
| 1 | Any gap inside an eligible event's lookback or window was not excluded as specified, or the evaluator errors | **INVALID RUN** |
| 2 | Events (matched + unmatched) < 50 | **INSUFFICIENT — events** |
| 3 | Unmatched events > 20% of events | **INSUFFICIENT — matching** (empty strata or too few controls) |
| 4 | Valid blocks B < 20 | **INSUFFICIENT — blocks** |
| 5 | 90% CI lower bound > 0 | **POSITIVE**: compression precedes more range than matched volatility predicts |
| 6 | 90% CI upper bound < 0 | **NEGATIVE**: compression precedes less range than matched |
| 7 | 90% CI entirely within (−0.10, +0.10) | **NO MATERIAL EFFECT**: equivalence at δ = 0.10 log units, about ±10% range, by TOST at 5% per side |
| 8 | Otherwise | **INCONCLUSIVE** |

- Events between 50 and 87 are not rejected. They proceed and are labelled **LOW-N** alongside the
  classification.
- **Failure to reject H0 is never reported as support for H0.** Only row 7 makes a claim of no material
  effect, and only within ±δ.
- δ = 0.10 is a prespecified materiality judgement, not a derived constant.

**Replication (ETH).** Classified independently by the same rules.
- *Consistent* if it falls in the same class as BTC among POSITIVE, NEGATIVE and NO MATERIAL EFFECT.
- *Not replicated* if it falls in the opposite directional class.
- *Uninformative* if INCONCLUSIVE or INSUFFICIENT.

## 6. Power (honest version)
- Inference runs on blocks, so event counts do not set power. The earlier "n ≥ 88" figure is
  **withdrawn**: it was two-sided and per-event.
- A one-sided α = 0.05 with 80% power at a standardised effect of 0.3 would need about **69 independent
  units** (normal approximation). The available units are quarters. BTC has at most ~40 in the window, and
  fewer will be valid.
- Between-block SD is unknown before the run, so power **cannot be justified in advance**. Thresholds 50
  events and 20 blocks are floors for computability, not power guarantees.
- **INCONCLUSIVE is a likely and acceptable outcome.** The interval width is reported in every case.

## 7. If defensible inference proves infeasible in Pine
If the block t-interval cannot be implemented as specified (e.g. the 20 s runtime or the array limit
is exceeded), the run reports a **DESCRIPTIVE-ONLY** result:
- per-quarter D_q;
- events and baseline n per stratum;
- the mean D̄.
- It gets **no classification beyond "descriptive"** and no interval. Its limitation is stated: dependence
  is uncorrected, so no inferential claim.

## 8. Retained from the original design, and changed
- **Retained:** the scope of claims; Codex static review before any run; one run per symbol; the freeze by
  SHA-256 before first use; exploratory status of conditions 1, 3, 4 and 5 (effect sizes only).
- **Changed:**
  - the window-reservation rule is removed;
  - the per-event t-test is replaced by quarter-block inference;
  - the 1h replication is removed;
  - the pre-2017 sensitivity is removed;
  - the n ≥ 88 rule is replaced by §5–§6;
  - signed-return, MFE and MAE descriptives are **dropped** from this study, which leaves one endpoint.
