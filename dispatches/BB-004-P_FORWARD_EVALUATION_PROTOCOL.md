# BB-004-P — Forward-intelligence evaluation protocol (frozen)

This protocol was prepared by Claude at founder direction on 2026-12-11, before any new acquisition. It is a protocol only: it includes no implementation and authorizes no acquisition or financial execution.

**Freeze.** This protocol is frozen at the commit that adds this file. Any change requires a new version, BB-004-P2 or later. Results produced under one version are never re-scored under another.

## 1. Data
- **Source.** The source is a BB-002 recording made with codex/bb-002 @ f096273274f39e62b06619a531d8dec50f3a2bc6. That recording is raw.jsonl, plus the stdout log if one was captured.
- **When it counts.** The recording counts for this protocol only if its acquisition starts after this protocol's commit time.
- **Excluded data.** BB-002-R1 and all earlier data are development data. They are excluded from evaluation.
- **Clock.** Windows use exchange timestamps: match `time` and heartbeat `time`. Received time is used only for freshness checks.
- **Prices.** Prices come from match `price`.
- **Aggressor side.** Coinbase reports the maker side in `side`. So `side = "sell"` means the taker bought (aggressive buy), and `side = "buy"` means the taker sold (aggressive sell).
- **Privacy.** Recordings may remain private. The record of a run consists of the SHA-256 of raw.jsonl, its acquisition start and end times, and the results; no public disclosure of the data is required. Findings that Claude has not reproduced from the data are labelled GPT-computed or author-computed.

## 2. Decision points
- **Times.** Decision points D are UTC instants that fall on multiples of 10 s.
- **First decision point.** D starts at the first such instant that is at least 30 s after the first heartbeat of any instrument.
- **Last decision point.** D ends at the last instant with D + 10 + 60 ≤ the last heartbeat time.

## 3. Universe and eligibility (per instrument, per D)
An instrument is eligible at D only if all four conditions hold:
1. **Subscription.** It was subscribed and acknowledged on both `matches` and `heartbeat`.
2. **Continuity over [D−30, D].** Consecutive heartbeats are at most 5 s apart, no fault conditions occur (as defined in f096273 `Product.accept`), and the number of matches seen equals the span of trade ids.
3. **Trade count.** It has at least 2 trades in [D−30, D].
4. **Recent trade.** Its last trade at or before D is no older than 10 s.

## 4. Selection rules
All three rules use lookback [D−30, D]. None of them has a tuned threshold.

| Rule | Score | Selected only if |
|---|---|---|
| Momentum | ln(last trade price ≤ D ÷ first trade price in window) | score > 0 |
| Aggressive buying pressure | (taker-buy base size − taker-sell base size) ÷ total base size in window | score > 0 |
| Activity expansion | trades in [D−10, D) − (trades in [D−30, D−10) ÷ 2) | score > 0 |

- **Selections per rule.** Each rule selects the single eligible instrument with the highest score at each D. If no eligible instrument has a score above 0, that rule makes no selection at D, and this is recorded as such.
- **Tie-breaking.** Ties go to the instrument with more trades in the lookback, then the larger base volume in the lookback, then the lower product_id in ascending string order.
- **Baseline.** The baseline at each D is the equally weighted mean outcome of all eligible instruments at that D. It is computed over the same instruments, horizons and delay as the selections.

## 5. Entry, delay and outcomes
- **Entry time.** E = D for the immediate case. E = D + 10 for the simulated 10-second human decision delay. Both cases are always reported.
- **Entry price.** The entry price is the last trade price at or before E. It must be no older than 10 s; otherwise the entry is missing (reason `stale_entry`).
- **Horizons.** h = 10, 30 and 60 s.
- **Outcome.** The outcome is 10,000 × (P(E+h) ÷ P_entry − 1) bp, where P(E+h) is the last trade price at or before E+h.
- **No trades in the horizon.** If there were no trades in (E, E+h] and continuity is intact, the outcome is 0 bp. These cases are flagged `no_trade` and counted.
- **Maximum adverse excursion (MAE).** MAE is min(0, the minimum over trades in (E, E+h] of 10,000 × (p ÷ P_entry − 1)), in bp.
- **Excess.** Excess equals the selection outcome minus the baseline outcome at the same D, E and h.

## 6. Missingness
- **Missing outcomes.** An outcome is missing when continuity breaks in (E, E+h] (`gap`), when heartbeats go stale (`stale`), when the run ends before E+h (`run_end`), or when the entry is stale (`stale_entry`).
- **No imputation, no substitution.** Missing outcomes are never imputed. A selected instrument whose outcome is missing is never replaced by the next-ranked instrument.
- **Reporting.** Each rule, delay and horizon reports the count of missing outcomes by reason. Instruments with missing outcomes are excluded from the baseline for that cell.

## 7. Reporting (descriptive only)
For each rule × delay (0 or 10 s) × horizon, the report gives:
- n selected
- n with an outcome
- n missing, by reason
- n flagged `no_trade`
- mean and median outcome
- hit rate (the share of outcomes above 0)
- mean and median excess over the baseline
- mean and worst MAE

Two sets are reported:
- **All decision points.** Horizons overlap, so these results are descriptive only.
- **Non-overlapping subset.** This uses decision points spaced 70 s apart, starting from the first D. It is the primary set.

The primary criterion is fixed now, before any data. A rule is described as **consistent with forward information** in a run only if, in the non-overlapping subset with a 10 s delay and a 30 s horizon, both the mean excess and the median excess are above 0. Any other outcome is described as **not consistent** or **insufficient data** (when n is below 5). The criterion is descriptive: meeting it demonstrates no predictive or economic advantage.

## 8. Evaluation modes (kept distinct)
- **Frozen out-of-sample replay (authorized by this protocol for future recordings).** The frozen rules are applied after acquisition to a fresh recording that played no part in developing them. This is retrospective computation on unseen data, not prediction.
- **Live prospective prediction (not authorized here).** Selections would be made and time-stamped at D, before outcomes exist, and committed or hashed at that time. This would need implementation and a separate founder authorization. Replay results must never be described as live predictions.

## 9. BB-003 limitations carried forward
1. **Not executable.** There are no executable quotes. Outcomes are trade-price movements, not achievable fills, with spread, fees and slippage excluded. Outcomes are not P&L.
2. **Small samples.** Samples are small and come from one venue, Coinbase USD.
3. **Overlap.** Horizons overlap across decision points. Only the non-overlapping subset is primary.
4. **Missing outcomes.** Outcomes can be missing. Missing outcomes are counted, never imputed.
5. **Publication log.** The publication log may be absent. This protocol uses exchange-time decision points that do not depend on the log.
6. **No demonstrated advantage.** No incremental predictive or economic advantage has been demonstrated. The baseline excess is descriptive, and no cost model is applied.
7. **Prior-data names.** PONS and 00 were identified on development data. Their identification carries no weight under this protocol.

## Holds preserved
- No broker connectivity, account access, orders, live capital, automatic execution, deployment or runtime adoption.
- Tracks A and B are unchanged.
- Any new acquisition requires a separate founder authorization.
