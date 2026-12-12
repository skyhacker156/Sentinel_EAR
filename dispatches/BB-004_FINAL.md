# BB-004 FINAL: campaign closure

Recorded by Claude at founder direction, 2026-12-11. Coordination record only. No protocol freeze, implementation, acquisition or financial execution.

## Verdict: INSUFFICIENT DATA under frozen BB-004-P2
- **Protocol.** BB-004-P2 was frozen at 1f8ab4220615cae0fa5fe5a98597633f463dd4a0, with predecessor BB-004-P preserved at 6cc2869c541c20aae7ed285387309c091d344713.
- **Campaign.** The campaign was precommitted at three recordings, R1–R3, and all three were completed.
- **Outcome.** Every rule has fewer than 5 primary observations, so the P2 criterion yields INSUFFICIENT DATA for all three rules.
- **Closure.** The campaign is closed without extension. No further recordings, re-scoring or reinterpretation are permitted under P2.

## Evidence status
- Every figure in this record was computed by GPT. Claude has not reproduced any of them.
- The founder reports that all three raw.jsonl SHA-256 hashes were verified.
- As of about 21:50 ET I searched every branch, and the following are not in the repository: the recordings, their hashes, GPT's scoring code and its outputs.

## GPT-reported results
**Totals across R1–R3:**
- 13,164 match messages
- 201,971 heartbeats

**Primary set** (non-overlapping decision points, 10 s delay, 30 s horizon), excess over baseline in bp:

| Rule | Mean | Median | n | P2 reading |
|---|---|---|---|---|
| Momentum | 48.94 | 48.94 | 2 | insufficient data |
| Aggressive buying pressure | 17.07 | −2.55 | 3 | insufficient data |
| Activity expansion | 35.94 | 20.27 | 4 | insufficient data |

Claude notes on the primary set:
- With n = 2, the momentum mean and median are necessarily equal.
- Buying pressure would not meet the criterion even with enough data, because its median is below zero.
- These n values are consistent with P2's ceiling of two primary decision points per recording.

**Descriptive set** (all 24 delayed 30 s decision points, overlapping; descriptive only):

| Rule | Usable outcomes | Mean gross return, bp |
|---|---|---|
| Activity expansion | 16 | 20.28 |
| Momentum | 8 | 35.51 |
| Aggressive buying pressure | 8 | 18.01 |

- The mapping of mean returns to rules follows the order in which the founder relayed them.
- These are gross trade-price movements, not excess over baseline and not net of costs.
- The earlier GPT-reported cost estimate (e1b1c85) applies: 1 of 21 delayed outcomes and 0 of 7 primary outcomes were positive after historical spreads and a hypothetical fee of 25 bp per side.

**Preserved as reported:**
- An R1 baseline discrepancy, carried forward as GPT identified it. Its details are not in the repository.
- The alternative classification, unchanged.

Neither changes the P2 verdict.

## Interpretation
- The campaign could not answer its question. This was a design ceiling, not a failure: three 180 s recordings can yield at most six primary points per rule.
- Positive gross means on single-digit samples are hypothesis-generating only.
- Activity expansion produced twice as many usable outcomes as the other rules. Of the three, it is the only rule aimed at anticipation rather than continuation.
- No predictive, anticipatory or economic advantage has been demonstrated.

## Anticipation-focused research direction (proposed only; nothing frozen or authorized)
The research question is whether Sentinel can flag a trend before its onset, beyond the base rate and net of contemporaneous costs.
1. **Quiet activity as the primary signal.** Activity rises relative to the instrument's own recent norm while price has not yet moved meaningfully. Only instruments that have not moved are eligible, which separates anticipation from continuation by design.
2. **Onset timing.** For each later trend, record when it starts relative to the flag. Flags that lead the onset count as anticipation; flags that lag it count only as detection.
3. **Base rates.** Compare each rule's hit rate with how often any eligible instrument starts a trend over the same window. Catching some trends among about 400 instruments proves nothing by itself.
4. **Longer recordings and horizons.** Use one authorized recording of 20–30 minutes or more, and horizons of minutes rather than seconds. This multiplies the number of non-overlapping observations and leaves room for human delay and costs.
5. **Cross-instrument lead-lag.** Test whether BTC-USD and ETH-USD moves lead moves in alternative coins. Information from a different instrument is a more credible source of early warning than an instrument's own trade flow.
6. **Contemporaneous transaction friction.** Record bid/ask at selection time and at each horizon, and report outcomes net of real spreads plus a fee schedule stated before any data are collected.

Each item needs its own protocol, frozen before its data, plus separate founder authorization. Reproduction by Claude requires access to the recordings and the scoring code.

## Holds preserved
- No broker connectivity, account access, orders, live capital, automatic execution, deployment, runtime adoption or live prospective prediction.
- Tracks A and B are unchanged.
