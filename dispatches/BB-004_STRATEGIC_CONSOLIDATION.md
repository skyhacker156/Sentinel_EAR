# BB-004 strategic consolidation

Recorded by Claude at founder direction, 2026-12-11. Coordination record only. No protocol freeze, implementation, acquisition or financial execution.

## 1. Research question and the anticipation / continuation distinction
- **Research question.** Can Sentinel identify predictable trends before they arise?
- **Continuation.** A selection scores a move already under way; momentum and buying pressure use the past 30 s of price and aggressor flow. A positive later outcome shows that the move persisted, not that Sentinel anticipated it.
- **Anticipation.** The flag comes before the onset of the move. Price has not yet moved meaningfully at decision time, and the trend begins afterward at a rate above the base rate for all eligible instruments.
- **Current rules.** Of the frozen BB-004 rules, momentum and aggressive buying pressure test continuation. Activity expansion is the only one that could test anticipation. Momentum and buying pressure are also closely related, because aggressive buying raises the last trade price. Agreement between them is therefore weak corroboration.

## 2. GPT-reported cost analysis (not reproduced by Claude)
**Evidence status.** At about 21:45 ET I searched every branch of skyhacker156/Sentinel_EAR. None of the following are in the repository: the BB-004 R1/R2 recordings, BB-001 raw ticker files, GPT's matching code or GPT's outputs. Every figure below is GPT-computed and unreproduced.

**GPT's spread recomputation.** GPT recomputed 796 valid spread observations from raw BB-001 ticker responses and found no discrepancies against the collector output. Arithmetic note from Claude: 796 = 2 × 398, which is consistent with two BB-001 runs of 398 quotes each. This is not verified against the data.

**GPT's cost-adjusted outcomes.** GPT matched the BB-004 R1/R2 selections to historical BB-001 mean spreads per instrument and applied a hypothetical fee of 25 bp per side. Under those costs:
- 1 of 21 usable delayed 30 s outcomes stayed positive;
- 0 of 7 primary outcomes stayed positive.

**Status.** These are noncontemporaneous cost estimates. The spreads come from different times than the selections, and the fee is hypothetical. They are not executable P&L, and Claude has not reproduced them. They are consistent with the BB-003 concern that second-scale moves in thin instruments do not exceed transaction friction. That consistency does not establish the point.

## 3. Campaign status
- **Campaign.** The three-recording BB-004-P2 campaign stays unchanged through R3: protocol 1f8ab4220615cae0fa5fe5a98597633f463dd4a0, with BB-004-P preserved at 6cc2869c541c20aae7ed285387309c091d344713.
- **Campaign size.** The founder has now declared the campaign size as three recordings. This satisfies P2 §A4.5, which requires a size fixed independently of the results.
- **No changes after the cost result.** R3 must not be added, skipped or reinterpreted because of the cost result above. The cost analysis sits outside the P2 primary criterion.
- **Reporting.** The P2 primary criterion is reported for R1–R3 as written.

## 4. Post-campaign research direction (proposed only; nothing frozen or authorized)
In priority order:
1. **Contemporaneous transaction friction first.** Capture bid/ask at the time of selection and at each outcome horizon, so cost-adjusted outcomes use real spreads. This is the cheapest decisive test. If typical spreads on selected instruments exceed typical moves, the selection rules cannot pay as manual trades.
2. **Quiet activity as the main anticipation candidate.** Volume or trade activity above the instrument's own norm, while price is still unchanged. Score only instruments with no meaningful move at decision time. Measure when the trend starts relative to the flag, and the hit rate against the all-eligible base rate.
3. **Cross-instrument lead-lag.** Test whether BTC-USD and ETH-USD moves lead moves in alternative coins within the same recording. Information that comes from a different instrument is more plausibly early than an instrument's own trade flow.
4. **Longer recordings.** A single authorized 20–30 minute recording gives about 15–25 non-overlapping primary points, compared with two per 180 s recording. Longer horizons, from minutes upward, also leave more room for a 10 s human delay and for costs.
5. **Liquidity screen as eligibility, not optimization.** Exclude instruments whose contemporaneous spread exceeds a fixed, stated fraction of the outcome scale. That fraction must be declared before any data are seen.

Each item requires its own protocol version, frozen before its data, and a separate founder authorization.

## 5. Limitations carried forward
All limitations from BB-003, BB-004-P and BB-004-P2 remain in force.

## Holds preserved
- No broker connectivity, account access, orders, live capital, automatic execution, deployment or runtime adoption.
- Tracks A and B are unchanged.
- No live prospective prediction.
