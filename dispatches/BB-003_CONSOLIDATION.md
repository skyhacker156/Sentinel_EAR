# BB-003 consolidation: GPT offline replay of BB-002-R1

Recorded by Claude at founder direction on 2026-12-11. This is a coordination record only. It involves no implementation, no new acquisition and no financial execution.

## Basis
- Collector: codex/bb-002 @ f096273274f39e62b06619a531d8dec50f3a2bc6
- Claude verification: claude/bb-002-v @ 26899b2624b0e98253b57438a122a79047058d13 (offline PASS, websockets==17.4 pin)
- Acquisition BB-002-R1: founder-executed
- Replay: performed by GPT offline

## Evidence status
I searched every branch of skyhacker156/Sentinel_EAR at about 21:00 ET on 2026-12-11. None of the following are in the repository:
- BB-002-R1 outputs (raw.jsonl, board.csv, summary.txt, stdout log);
- GPT's replay code;
- GPT's replay outputs.

**Every figure below is GPT-computed and has not been reproduced by Claude.**

| Category | Status |
|---|---|
| GPT-computed (reported) | All counts, all basis-point figures, the PONS and 00 identifications |
| Independently reproduced by Claude | **None** |
| Claude arithmetic consistency checks on reported counts only | (1) 71,640 heartbeats ÷ 398 instruments = 180.0, which matches one heartbeat per instrument per second over the 180 s run. (2) 6,762 intervals ÷ 398 ≈ 17.0 ten-second intervals per instrument, which is consistent with a 180 s run less warm-up and the unpublished tail. (3) 398 subscribed instruments equals the BB-001-R1 count of 398 available quotes; whether they are the same set is not verified. |

These checks show the reported counts are internally plausible. They do not verify the counts against data.

## GPT-reported replay results (BB-002-R1)
| Measure | Value |
|---|---|
| Subscribed instruments | 398 |
| Live match messages | 5,174 |
| Heartbeats | 71,640 |
| Reconciled ten-second intervals | 6,762 |
| Eligible instrument observations | 141, across 34 instruments and 15 decision points |

Mean subsequent movement by selection rule, in basis points (GPT-computed):

| Rule | 7 matched 30 s decision points | 5 common delayed observations |
|---|---|---|
| Buying pressure | +21.87 | +13.36 |
| Momentum | +18.22 | +13.51 |
| Trade count | +1.24 | not reported |
| Activity expansion | −2.96 | not reported |

Instrument identifications (GPT-reported):
- PONS and 00 were each selected by both momentum and buying pressure before a subsequent rise in price.
- Both also showed adverse moves along the way and were subject to timing limitations.
- PONS was one of the five exploratory candidates frozen in BB-001-R1 (94425d1). 00 was not among them.

## Limitations (recorded as stated by the founder, with Claude notes)
1. **Retrospective and exploratory only.** The analysis looks back over one 180 s session from one acquisition, so the sample is very small: 7 and 5 decision points.
2. **Missing outcomes.** Not every observation has a measured subsequent outcome.
3. **Overlapping horizons.** Thirty-second outcomes from ten-second decision points overlap, so the observations are not independent.
4. **No executable quotes.** Prices come from trades only, with no bid/ask. The figures are not achievable entry or exit prices, and spread and fees are excluded.
5. **No exact publication log.** Stdout was not captured, so the published board boundaries cannot be replayed exactly (see BB-002-V). GPT's boundaries are reconstructions.
6. **No demonstrated advantage.** No incremental predictive or economic advantage has been shown. There is no baseline comparison, no significance test, no out-of-sample period and no cost model. The rule results are sample means from a single session.
7. **Rules not frozen in advance.** The selection rules and the PONS and 00 identifications were not pre-registered before the R1 outcomes were known, apart from PONS's inclusion in the BB-001-R1 candidate list.

## Reproduction path (not authorized here)
To reproduce these figures, Claude needs three things committed to the repository: the BB-002-R1 raw.jsonl (and the stdout log, if one exists), GPT's replay code, and its outputs. With those, Claude can replay the data through the f096273 `dispatch`/`read` logic and recompute every figure.

## Holds preserved
- No broker connectivity, account access, orders, live capital, automatic execution, deployment or runtime adoption.
- Tracks A and B are unchanged.
- These findings authorize no trading decision and no new acquisition.
