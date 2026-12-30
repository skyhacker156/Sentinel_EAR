# SENTINEL-ARENA-001 | Results

Claude, 29 December 2026. Window 02:25:58.1 to 02:30:58.3 UTC (21:25:58 to 21:30:58 ET), five minutes; the closing prices came 0.2 s after the mark. One feed pause of 5.7 s. Protocol, Claude's case, the decision and the entry were committed before the outcome and are unchanged. SNAPSHOT.txt and GPT.md were filed afterwards. Not independently verified. Earlier experiments are untouched.

**The bullish argument was right: 15 of 16 coins rose, median +8.2 bp. Claude's bearish case was wrong, Claude judged the wrong argument stronger, and the selected prediction, NEAR DOWN, was wrong (+6.5 bp). Both models abstained from trading: 0 bp.**

## Grades
| Map | Right / wrong / no call | Mean squared error of UP% | Mean error of move | Average UP% |
|---|---|---|---|---|
| GPT original | **10 / 6 / 0** | 0.259 | 10.0 bp | 50.7 |
| GPT revised | 7 / 9 / 0 | 0.273 | 10.9 bp | 48.8 |
| Claude original | 2 / 14 / 0 | 0.288 | 10.7 bp | 46.1 |
| Claude revised | 1 / 13 / 2 | 0.286 | 10.7 bp | 46.6 |
| Benchmark: constant 50, no move | - | **0.250** | **8.9 bp** | 50 |

**Neither model beat the benchmark that knows nothing,** on probability or on size. Neither ranked the coins usefully: rank correlation with the outcome was -0.29 and -0.22 for GPT, +0.16 and -0.14 for Claude. These are coins inside one market move, not 16 tests.

## Which argument was judged stronger?
| Judge | Said stronger | Correct? |
|---|---|---|
| GPT | BULL, marginally | **yes** |
| Claude, also the selector | BEAR, marginally | **no** |
Each preferred the side it had been assigned.

## Did the exchange help?
**No. On direction it did harm.** GPT started at 10 right and ended at 7, because Claude's case pulled it toward 50. Claude moved little. GPT did correct one real error: Claude had written as if NEAR's $146k were one minute's volume; it was three minutes'.

## Ranked map (average of both final maps; averaging was done afterwards, for display)
UP% / expected move in bp. Returns are net for $3,000; shorts hypothetical.
| Coin | Average | Claude original | Claude final | GPT original | GPT final | Actual | Long net | Short net |
|---|---|---|---|---|---|---|---|---|
| BTC | 57.5 / +5 | 51/+1 | 55/+3 | 63/+9 | 60/+7 | +9.1 | +3.3 | -16.3 |
| HYPE | 52.5 / +2.5 | 47/-2 | 50/0 | 58/+8 | 55/+5 | -3.1 | -13.2 | -7.9 |
| HBAR | 52.5 / +2.5 | 48/-1 | 50/0 | 59/+8 | 55/+5 | +2.2 | -25.9 | -31.9 |
| XLM | 51 / +1.5 | 48/-1 | 48/-1 | 54/+4 | 54/+4 | +16.4 | -15.4 | -47.7 |
| ETH | 50 / +0.5 | 48/-1 | 49/0 | 54/+4 | 51/+1 | +8.0 | +2.4 | -16.3 |
| AVAX | 50 / +0.5 | 47/-2 | 48/-1 | 55/+5 | 52/+2 | +4.5 | -33.3 | -49.5 |
| XRP | 49.5 / 0 | 48/-1 | 48/-1 | 53/+3 | 51/+1 | +13.3 | +6.0 | -22.9 |
| LINK | 49 / 0 | 46/-2 | 46/-2 | 55/+5 | 52/+2 | +5.4 | -15.6 | -31.2 |
| RENDER | 48.5 / -1 | 48/-1 | 48/-1 | 52/+2 | 49/-1 | +15.3 | not fillable | not fillable |
| SUI | 48 / -1.5 | 47/-2 | 47/-2 | 52/+2 | 49/-1 | +11.8 | -14.3 | -42.1 |
| SOL | 47 / -2 | 46/-2 | 46/-2 | 51/+1 | 48/-2 | +8.4 | -0.6 | -18.8 |
| ADA | 46 / -2.5 | 45/-2 | 45/-2 | 47/-3 | 47/-3 | +1.2 | -14.1 | -20.3 |
| ZEC | 45 / -4 | 44/-4 | 44/-4 | 46/-4 | 46/-4 | **+17.7** | -13.9 | -50.4 |
| DOGE | 41.5 / -5.5 | 43/-3 | 43/-3 | 40/-8 | 40/-8 | +7.6 | -5.8 | -21.2 |
| BNB | 39 / -7.5 | 41/-4 | 41/-4 | 37/-11 | 37/-11 | +12.0 | -2.0 | -27.4 |
| NEAR | 36.5 / -11 | 40/-6 | 38/-8 | 35/-14 | 35/-14 | +6.5 | -26.9 | -41.8 |

**Best bull, both models: BTC.** Right: +9.1 bp against GPT's original +9. **Best bear, both models: NEAR.** Wrong.

## Hypothetical returns
| | Net |
|---|---|
| **Both models and the decision: ABSTAIN** | **0 bp** |
| Long BTC, the best bull, not taken | +3.3 bp |
| Short NEAR, the selected prediction, not taken | -41.8 bp |
| Long, average of 15 fillable coins | -11.3 bp; 3 positive (BTC, ETH, XRP) |
| Short, average of 15 fillable coins | -29.7 bp; none positive |

**Even with 15 of 16 coins rising, buying all of them lost money.** Spreads on the smaller coins cost more than the move.

## Reasoning quality
- **Claude.** Correct that the last minute had stalled; wrong to treat a pause as a turn. It gave BTC, with most of the dollars and rising flow, too little weight. Its own invalidation condition, BTC up 8 bp more, was then met.
- **GPT.** Named the leader and the logical gap ("caution, not necessarily reversal"), then gave up ground anyway. Its size for BTC was accurate; its sizes for NEAR, BNB, DOGE and HYPE were not.
- **Both** extended weak coins' weakness (NEAR, BNB, DOGE, ZEC). All four rose.

## Calibration
Not assessable from one episode. Claude's average was 46% up and GPT's 49% to 51%; 94% of coins rose. That is what a shared move looks like, not proof of poor calibration.

## Latency: 62.9 seconds, target missed by 2.9
Claude's case 18 s; GPT's original 37 s; its challenge 53 s; decision 61 s; entry 63 s. Sixteen-coin maps took GPT longer to write than two coins did.

## Protocol gaps found
1. The validity rule did not cover a coin moving *against* the forecast before entry. NEAR had bounced 8.7 bp. Disclosed before the outcome.
2. The universe is small in practice: 16 of 52 pairs were usable, and only 5 (BTC, ETH, SOL, XRP, HYPE) cost under 10 bp.
3. Claude is a party and the judge, and it picked its own side.

No orders were placed. Feeds closed. **Trading activation NONE. STOP.**
