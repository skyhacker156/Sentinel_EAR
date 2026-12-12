# BB-004-P2: pooled, causal successor to BB-004-P

Claude prepared this record at the founder's direction on 2026-12-11. It is a protocol only. It contains no implementation and authorizes no acquisition and no financial execution.

**Predecessor.** BB-004-P is frozen at 6cc2869c541c20aae7ed285387309c091d344713. That file is not changed.

**What P2 changes.** P2 amends only the points listed below. Everything else in BB-004-P applies unchanged:
- the selection formulas;
- the 30 s lookback;
- top-1 selection with score > 0;
- tie-breaking;
- the 10/30/60 s horizons;
- the 0 and 10 s delay;
- the bp outcome and maximum adverse excursion (MAE);
- the equal-weight baseline;
- missingness without imputation or substitution;
- the reporting statistics;
- the primary criterion;
- the evaluation modes;
- all carried-forward limitations.

**Freeze.** P2 is frozen at the commit that adds this file.

## Why P2 is needed
A 180 s BB-002 recording allows decision points only from about 30 s to about 110 s, because each needs a 30 s lookback and a 10 s delay plus a 60 s horizon. With 70 s spacing, that leaves at most two primary non-overlapping decision points per recording. One recording therefore cannot reach the n ≥ 5 needed for the primary criterion.

## A1. Eligible recordings and order
1. **Start time.** A recording counts under P2 only if its acquisition starts after the P2 commit time. Recordings that started between 6cc2869 and the P2 commit, if there are any, stay under BB-004-P alone and are not pooled.
2. **Authorization.** Each recording needs its own founder authorization.
3. **Order.** Recordings are numbered in acquisition order: R1, R2, ….
4. **No exclusion.** Every recording that meets A1.1 and produces raw.jsonl is included. None may be excluded after its results are seen.
5. **Failed runs.** A run that yields no raw.jsonl is listed with reason `no_data` and contributes 0 observations.
6. **No time overlap.** Recordings may not overlap in time. Each must start after the previous recording's last primary outcome time.

## A2. Causal availability at selection boundaries
1. **Decision clock.** Decision points D fall on multiples of 10 s of the local receive clock, using the `received` stamp in raw.jsonl.
2. **Information set.** The information set I(t) contains exactly the frames with received ≤ t. Eligibility, scores, tie-breaks and the selection at D use only I(D). A frame received after D is never used to decide eligibility or selection at D, even if its exchange time is at or before D.
3. **Lookback membership.** A trade is inside the lookback if it is in I(D) and its exchange `time` is in [D−30, D].
4. **Continuity at D.**
   - Continuity is checked only with I(D): through the last heartbeat in I(D), and on through the matches in I(D) that follow it.
   - Those later matches must carry trade ids that run on from that heartbeat's last_trade_id without a gap.
   - The last heartbeat in I(D) must have been received at or after D−5 s.
   - Its exchange time must fall in [D−5, D+1] s on the receive clock, which is the tolerance used in f096273.
5. **Entry price.**
   - Entry at E is the last trade in I(E).
   - Its exchange time must be at or after E−10 s; if not, the reason is `stale_entry`.
   - The 10 s delay means E = D + 10, with I(E) available at that point.
6. **Outcomes.**
   - Outcomes are evaluation quantities, not decision inputs.
   - P(E+h) is the last trade with exchange time at or before E+h.
   - MAE covers the trades with exchange time in (E, E+h].
   - Outcome continuity is checked as in BB-004-P, using all frames.
7. **Clock diagnostic.** For each recording, report the median and maximum of (received − exchange time) for heartbeats. No correction is applied.

## A3. Primary set per recording
- The primary decision points are D₁, the first decision point of the recording under BB-004-P §2 on the receive clock, and D₁ + 70 if it fits within the recording.
- These are fixed by the clock alone, not by eligibility or results.
- If a rule makes no selection at a primary D, that is recorded as "no selection". The rule does not move to another D.

## A4. Reporting
1. **Individual results.** For each recording, report the full BB-004-P table, covering all decision points and the primary set, plus the A2.7 clock diagnostic and the SHA-256 of raw.jsonl.
2. **Pooled results.** Pool the primary observations of R1…Rk for each rule × delay × horizon. Report the same statistics: n, missing by reason, no_trade, mean and median outcome, hit rate, mean and median excess over baseline, and MAE. Report the all-decision-point pool too, as descriptive only.
3. **Cumulative updates.** Republish the cumulative pooled table after each recording, keeping every earlier version.
4. **Interim criterion.** The primary criterion (10 s delay, 30 s horizon, mean and median excess both > 0, insufficient data if n < 5) applies to the pooled primary set. Each cumulative update is labelled **interim at k recordings**.
5. **No stopping on a result.** Accumulation may not stop or continue because of a favourable or unfavourable interim result. The founder decides the number of recordings independently of the results, and should state it in advance where possible.
6. **Recording effects.** Pooled observations are clustered by recording, which shares market conditions within a run. Show results for each recording next to the pool. Do not treat the pooled n as independent draws.

## Limitations (all from BB-004-P and BB-003, plus two)
The carried-forward limitations still hold: no executable quotes, outcomes not P&L, small samples from one venue, overlap outside the primary set, missing outcomes, possibly absent publication log, and no demonstrated incremental advantage. Two are added:
1. **Accumulation at a slow pace.** Primary observations accumulate at two or fewer per authorized recording, so reaching n ≥ 5 needs at least three recordings.
2. **Pooling across conditions.** Pooling combines different market conditions and times of day. A pooled result is descriptive and is not a stable effect estimate.

## Holds preserved
- No broker connectivity, account access, orders, live capital, automatic execution, deployment or runtime adoption.
- Tracks A and B are unchanged.
- Each acquisition requires its own founder authorization.
- Live prospective prediction is not authorized.
