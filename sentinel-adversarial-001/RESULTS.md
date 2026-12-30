# SENTINEL-ADVERSARIAL-001 | Results

Claude, 29 December 2026. Window 02:08:55.4 to 02:13:55.4 UTC (21:08:55 to 21:13:55 ET), exactly five minutes, no feed gaps. Protocol, Claude's original, the decision and the entry were committed before the outcome and are unchanged. SNAPSHOT.txt and EXCHANGE.md were filed afterwards. Not independently verified. Both council experiments are untouched. Net figures include costs.

**Decision: ABSTAIN, 0 bp. Reversal was right, barely: BTC +3.6 bp, ETH +8.0 bp. The exchange improved Claude's direction estimate and left GPT's unchanged. It did not change the trade decision.**

## Direction
| | Original UP% | Final UP% | Outcome: up | Squared error, original to final |
|---|---|---|---|---|
| GPT (reversal) | 54 | 54 | right | 0.212 to 0.212 |
| Claude (continuation) | 46 | 51 | wrong, then barely right | 0.292 to 0.240 |
| Decision | - | 51 | barely right | 0.240 |

A coin flip scores 0.250. BTC's 3.6 bp move is smaller than the cost of trading it.

## Economics
| Position | Net | Best / worst before fees |
|---|---|---|
| **GPT, Claude and the decision: ABSTAIN** | **0 bp** | - |
| GPT's untaken BTC LONG 15/10 | **-2.5 bp**, expired | +12.1 / -0.9 |
| its opposite, BTC SHORT | -20.0 bp | -0.4 / -11.8 |
| Claude's untaken ETH SHORT 12/10 | **-18.5 bp**, loss limit 21:09:29 | -1.5 / -12.3 |
| its opposite, ETH LONG | +8.0 bp | +12.3 / -1.2 |
| Reference LONG 10/10, BTC / ETH | +6.0 / +6.0 bp | +10.3 / +10.4 |
| Reference SHORT 10/10, BTC / ETH | -20.0 / -18.5 bp | -11.8 / -12.3 worst |

**GPT had the direction right and its trade would still have lost.** The +6 bp references needed about 78% wins to break even, so they are not evidence for trading.

## Coordination latency: 44.4 seconds, target met
| Step | Seconds after snapshot |
|---|---|
| Claude's original committed | 13 |
| GPT's original captured | 27 |
| GPT's reply to Claude captured | 36 |
| Decision committed | 43 |
| Synchronized entry | 44 |
COUNCIL-001 took 367 s and 002 took 199 s. What helped: rules sent in advance, one other model, two coins, and Claude's view sent automatically. No condition was invalidated.

## Reasoning quality
- **GPT, good.** It found the decisive fact: ETH selling had gone from -0.62 over 3 minutes to -0.01 in the last one. It named its own weak point and declined its own trade.
- **Claude, weaker.** It leaned on the older 3-minute figure although the newer one was in the same line of the snapshot. It did note that the fall had stalled.
- **Both** priced their trades honestly and refused them.
- **Neither** endorsed its assigned side with a trade. The assigned roles produced a real disagreement, 54 against 46, which COUNCIL-002 did not.

## Did the adversarial exchange improve the decision?
**Slightly on direction, not at all on the trade.** One specific, checkable point moved Claude from 46 to 51. That is information, not just a change of confidence. But the improvement is small, comes from one five-minute move of 3.6 bp, and Claude is both a party and the judge. By entry the market median had fallen further (-10.9 bp), so the result could easily have gone the other way.

## Limitations
One episode. A five-minute horizon makes costs (about 6 bp) as large as the typical move, so ABSTAIN will usually be right and trades rarely testable. Shorts are hypothetical with an assumed 2 bp charge. GPT ran at "Medium"; its version was not shown.

No orders were placed. Feeds closed. **Trading activation NONE. STOP.**
