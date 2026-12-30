# Sentinel tactical experiments: longitudinal intelligence packet

Compiled by Claude, 29 December 2026, before this pilot's snapshot. Covers RAPID-RECON-001-A to ARENA-001, plus one verified SPY study. Commits are in each branch. **Not a rulebook:** nothing here is a mandatory trading rule.

## 1. Independently verified (Codex)
| Finding | Source |
|---|---|
| SPY, 2016 to 2024: no sufficient support for a reversal after a failed breakout. 10,006 failures, mean -0.05 bp, t -0.44. Final STOP. Not proof of zero effect, and SPY only | codex/market-counterposition-001-d-e5, 0e5c079 |
| The 27 December order-flow rules could choose only long or abstain. The asymmetry is structural | codex/sentinel-reasoning-audit-001-v, d7c1902 (verdict REVISE) |
| In the same review: retrospective groupings and inverse results do **not** establish a predictive advantage | same |

## 2. Preliminary: recorded by Claude, not independently verified
| Observation | Basis |
|---|---|
| 27 December long picks: 7 wins, 14 losses, 6 expired, about -11.8 bp each | about 6 market episodes |
| Entering on a timer did better than either signal | 1 session |
| Costs dominate. BTC, ETH, SOL, XRP and HYPE cost about 5 to 11 bp for $3,000; most other coins 13 to 40. With 15 of 16 coins rising, buying all lost 11 bp each | every session |
| Coins move together within minutes. One session is one observation | every session |
| Council majority direction was wrong | 2 of 2 |
| Exchange moved Claude 46 to 51 toward the right answer once; moved GPT from 10 to 7 coins right once | 2 exchanges, opposite effects |
| Neither model's coin map beat "50% and no move" | 1 session |
| Expected moves were usually too large | several |

**After a market-wide move, what came next?** 5-minute median at entry, then the outcome:
| Session | Median at entry | Next |
|---|---|---|
| DIRECTION-001-A round 1 | +27 | fell 34 (15 min) |
| DIRECTION-001-A round 3 | +20 (reading spanned a feed gap) | rose 32 (15 min) |
| DIRECTION-001-B | +25 | fell 19 (15 min) |
| COUNCIL-001 | +19 | rose about 40 (15 min) |
| COUNCIL-002 | +11 | fell 30 (15 min) |
| ADVERSARIAL-001 | -11 | rose 4, BTC (5 min) |
| ARENA-001 | +22 | rose 8 (5 min) |
**Four reversed and three continued. This supports neither rule.**

## 3. Failures and corrections
- Long-only habit carried on after the dispatches stopped asking for it.
- Selling absorption read as a reversal, once wrongly. The same reading was followed by a rise another time.
- A stall over the last minute read as a turn (ARENA-001): wrong.
- An older 3-minute flow figure preferred to the newer 60-second one (ADVERSARIAL-001).
- 3-minute volume described as 1-minute volume (ARENA-001).
- Price paths written relative to now were misread by two models (COUNCIL-001). Fixed.
- Claude as contestant and judge chose its own side (ARENA-001).
- HYPE cited as a winning control in the wrong session (reasoning audit; corrected by Codex).

## 4. Unresolved
- Does a stalled market-wide jump reverse? Mixed.
- Does BTC flow lead the other coins over five minutes? One supporting session.
- Can any 5 to 15 minute view beat costs on this venue? Not shown.
- Does actual positioning (open interest, wallet positions) add anything that aggressor flow does not? Untested.
