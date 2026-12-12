# ORC-001: Hindsight opportunity screen, plus an ORC-002 capability assessment

Recorded by Claude at founder direction on 2026-12-11. This is a coordination record only. It involves no implementation, acquisition or financial execution.

## 1. GPT-reported results (not reproduced by Claude)
**Source.** GPT ran an offline screen over all three BB-004 recordings. The founder reports that the raw hashes matched. The recordings and GPT's screen code are not in the repository: at about 21:58 ET there was no new commit on any branch.

**Coverage.** 701 eligible instrument observations across 24 decision points. The 10-second decision delay was kept.

**Method.** The screen used perfect hindsight. At each boundary it chose the best instrument and exited at that instrument's peak trade price within the horizon. Costs were the historical BB-001 mean spreads plus a hypothetical fee of 25 bp per side.

**Result.** Decision boundaries with a positive opportunity:

| Horizon | Positive / observable boundaries |
|---|---|
| 10 s | 5 / 22 |
| 30 s | 6 / 19 |
| 60 s | 8 / 16 |

Seven of the eight positive 60-second selections involved 00-USD.

**Carried forward unchanged.** The R1 eligibility discrepancy, and every limitation from BB-003, BB-004-P, BB-004-P2 and BB-004 FINAL.

## 2. Interpretation
- **This is a ceiling.** Perfect selection with a peak exit is an upper bound that no rule, and no human, can achieve. Even so, most boundaries showed no opportunity after the estimated friction: 17 of 22, 13 of 19 and 8 of 16.
- **It rests on one instrument.** At 60 s the opportunity is mostly a single instrument, 00-USD, so it is fragile and not a property of the market as a whole.
- **Trade prices are not executable prices.** Two gaps separate the trade-price proxy from an executable opportunity:
  1. Buying at the last trade price and selling at the peak trade price assumes you trade on the favourable side of the spread at both moments. In thin instruments, a peak trade is often a buy that lifted the ask, and you could not have sold at that price.
  2. The spreads used are historical averages, not the spreads in force at those moments.
- **Size is unmeasured.** Nothing in the data shows how much size was available at any price.
- **Bottom line.** ORC-001 shows that, at horizons of 60 seconds or less, the opportunity left after estimated costs is thin even with perfect hindsight. It does not show that any executable opportunity existed.

## 3. ORC-002 assessment: minimum capability for contemporaneous, executable opportunity mapping over longer horizons
This section assesses the existing pinned code only. It authorizes nothing.

### Capabilities that can be reused as they are
| Capability | Where | Sufficient for ORC-002? |
|---|---|---|
| USD inventory, GET-only, bounded | bb001/board.py @ 49218d8 | Yes |
| Public WebSocket capture with received-time stamps, raw.jsonl, finite limits | bb002/stream.py @ f096273 | Yes, for trades and heartbeats |
| Trade continuity and heartbeat freshness, causal information set | f096273 and BB-004-P2 §A2 | Yes |
| Point-in-time bid/ask | bb001 REST ticker | **No.** It fetches one instrument at a time, so a full sweep of about 400 instruments takes minutes, which is not contemporaneous across the universe. |

### Gaps, all of which require code changes and therefore separate founder authorization
1. **Contemporaneous quotes.** BB-002 subscribes only to `matches` and `heartbeat` (stream.py line 158), so it records no bid/ask.
   - The smallest change would add Coinbase's public `ticker` channel to that subscription. raw.jsonl already keeps every frame, and dispatch() ignores message types it does not use, so existing parsing would be unaffected.
   - Before relying on it, verify offline against a recorded sample that the channel is public and carries best bid/ask and size fields.
2. **Duration.** SECONDS = 180 is a module constant (line 14) with no command-line option, so a longer recording means a code change.
3. **Limits.** MAX_FRAMES = 500,000 and MAX_BYTES = 192 MiB (line 15).
   - The founder-reported BB-004 totals are 215,135 frames over three 180-second runs, about 400 frames per second.
   - At that rate, `frame_limit` would end a run after about 21 minutes. A 30-minute or longer recording therefore needs higher limits, or more than one bounded run.
   - These figures are an estimate from reported totals, not measured.
4. **Depth.** Executable size beyond the top of the book needs an order-book channel. Whether one is available without authentication has not been verified. If it requires credentials, it is out of scope under the current holds, and ORC-002 must limit its liquidity claims to top-of-book size.
5. **Fees.** No account access is permitted, so fees must be a published schedule stated before any data are collected, not account-specific rates.
6. **Reproduction.** Independent reproduction requires the recordings and the scoring code to be available to Claude. They are not in the repository today.

### Minimum path, sequenced
1. A protocol, frozen before any data, that defines:
   - executable opportunity as entry at the best ask and exit at the best bid, contemporaneous at E and at E+h;
   - minute-scale horizons;
   - a top-of-book size floor;
   - the fee schedule;
   - a base-rate comparison.
2. An authorized minimal change to BB-002: add the `ticker` channel and a configurable duration with scaled limits, together with offline tests. Claude would verify it independently.
3. A separately authorized single longer recording.

No further capability is needed for a first executable map.

## Holds preserved
No broker connectivity, account access, credentials, orders, live capital, automatic execution, deployment, runtime adoption or live prospective prediction. Tracks A and B are unchanged.
