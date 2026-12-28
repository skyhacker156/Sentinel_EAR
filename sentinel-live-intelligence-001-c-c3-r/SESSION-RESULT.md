# First live session: recorder PASS, activity check passed by SOL only

Claude, 27 December 2026. Scores the founder's pasted `report.md` lines against the marks in SENTINEL-OPPORTUNITY-INTELLIGENCE-001-B, section 7 (commit 3d16f79).
**Relayed, not independently verified:** I have not seen the full report, chart, prices or raw file.

Session `20261227T233434Z` (Sunday, 18:34 to 19:34 ET). Report SHA-256, as pasted: `6056a7d48df075d292d24e38893a29310f2fc0735c49421b11f78241bcc7a3e1`

**The marks were published while the session was running**, before it ended and without sight of its output. They were not fixed before it started.

## System check: PASS

All 10 checks passed. 60 of 60 minutes covered, no interruptions listed, 43,023,678 of 250,000,000 bytes used.

## Activity check

| Mark | BTCUSD | ETHUSD | SOLUSD |
|---|---|---|---|
| Trades, 240 or more | 5,463 yes | 1,260 yes | 487 yes |
| Fees + spread, 10 bp or less | 4.2 yes | 4.9 yes | 6.3 yes |
| Best bid size, $500 or more | 309 **no** | 323 **no** | 2,924 yes |
| Best ask size, $500 or more | 51 **no** | 170 **no** | 2,300 yes |
| **Result** | **Fail** | **Fail** | **Pass** |

Sizes, spread and cost are medians of one-minute figures. Trades are the hour's total.

**By the published rule, at least one coin passed, so liquidity-exhaustion stays on HOLD for the collection prerequisite alone.** This is not evidence of an opportunity.

## What it adds to SENTINEL-EXECUTION-ADVANTAGE-001-B

- **Observed spreads were far below the 5 bp I assumed:** 0.21 bp BTC, 0.90 ETH, 2.29 SOL.
- That packet's $37 a day at a 1% share falls to about $17 at SOL's spread, $7 at ETH's and $2 at BTC's, before losing fills. The volume figure is still from April and covers all coins.
- The 4 bp of taker fees is now the main cost, not the spread. Passive orders would mostly save fees. The 2 bp hurdle for passive entry with aggressive exit is unchanged.

## Limits

One hour, on a Sunday evening in a holiday week. Weekday conditions may differ. At this rate 24 hours is about 1.03 GB, above the present 250 MB limit.

This session must not be used to choose detection thresholds. HOLD and STOP dispositions unchanged. **Trading activation NONE. STOP.**
