# SENTINEL-LEARNING-001 | Results

Claude, 29 December 2026. **Preliminary: not reviewed by Codex.** One market episode. Trading activation NONE.

## Finding
**The packet made GPT less confident, not better at direction. The exchange with Claude added almost nothing. Neither beat "50% and no move".**
Every configuration leaned down. The market rose: 14 of 16 coins up, 1 down (RENDER), 1 flat (NEAR); median +12.1 bp.

## Comparison (15 coins with a move of at least 1 bp; error over all 16)
| | Right / wrong / no call | Squared error of UP% | Mean error of move, bp | BEST, net | TRADE | Coins with forecast above cost | Time, messages |
|---|---|---|---|---|---|---|---|
| **A** snapshot only | 3 / 12 / 0 | 0.323 | 23.1 | BTC short -23.1 | ABSTAIN 0 | BTC, ETH shorts, avg -23.7 | 9.4 s, 1 |
| **A2** same again | 3 / 12 / 0 | 0.347 | 23.3 | LINK short -36.2 (flagged) | ABSTAIN 0 | BTC, ETH shorts, avg -23.7 | 8.3 s, 1 |
| **B** with packet | 4 / 10 / 1 | 0.262 | 17.9 | BTC short -23.1 (flagged) | ABSTAIN 0 | none | 8.0 s, 1 |
| **C** after exchange | 1 / 10 / 4 | 0.259 | 17.3 | BTC short -23.1 (flagged) | ABSTAIN 0 | none | 27.4 s from B's start, 2 plus Claude's case |
| Claude (side reference) | 1 / 13 / 1 | 0.277 | 17.6 | BTC short -23.1 (flagged) | ABSTAIN 0 | none | before the answers |
| **50% and no move** | none | **0.250** | **16.4** | | 0 | none | |

Buying every fillable coin averaged -4.6 bp (7 of 15 positive). Shorting every one averaged -36.6 bp (0 of 15). BTC long +10.1, ETH long +10.9, HYPE long +33.0, ZEC long +32.5; nobody proposed them.

## Experience (B minus A)
Squared error -0.060 and move error -5.2 bp. The A to A2 differences are 0.024 and 0.25 bp, so both count as *measurable here* under the frozen rule. Direction gained one coin (HBAR, 49% to 51%), which is trivial.

**The gain is caution, not foresight.** B stayed on the wrong side with smaller numbers. Exploratory check, added after the outcome: had every move been the opposite, A would have beaten B (0.195 against 0.238; 14.0 against 15.3 bp). The packet also told B that forecasts had been too large and that "50% and zero" had won last time, so shrinking was close to following a hint.
It did have one practical effect: A's map implied two trades above cost, both losers. B's implied none. All TRADE answers were ABSTAIN anyway.

## Collaboration (C minus B)
Squared error -0.004: within GPT's own variation. Move error -0.6 bp: above the 0.25 bp variation, but tiny. Direction got **worse**: B's correct calls on SUI, HBAR and BNB became 50%. GPT again named Claude's case the stronger. Cost: 19 more seconds and one more message. **No useful incremental value here.**

## Reasoning (counted by Claude, not independent)
- **A:** one doubtful fact. "Renewed selling acceleration" fits price, but BTC and ETH selling flow was easing (-0.7 to -0.3; -0.5 to -0.3). **A2:** none found. **B:** none found; it alone tied ABSTAIN to moves below costs.
- **C:** two errors. It repeated "14 fell" from Claude's case (15 did) and gave a one-minute median of -11.5 (it was -11.0).
- **Claude introduced the first of those errors, and it passed into C unchallenged.** The exchange carried a mistake across; it did not catch it.
- A, A2, B and Claude each named the counterevidence that proved right, a rebound from the lows, and gave it too little weight. C dismissed it as unverified.

## For the longitudinal record
- The market's five-minute median was -22.7 at entry and the next move was up: **five reversals, three continuations**. Still no rule. The frozen packet is unchanged.
- "50% and no move" has now beaten every model map in both sessions that tested it.

## Limits
- One episode and one GPT model. GPT's variation rests on a single pair (A, A2), so it is poorly measured.
- Entry came 102.8 s after the snapshot, after most coins had fallen a further 3 to 14 bp. Measured from the snapshot, 9 coins rose and 6 fell, so part of the miss reflects the delay.
- C was not blind to B's own answer, by design. Claude was both opponent and grader.
- Shorts are hypothetical. Fuller answer texts were committed after the outcome; maps, BEST and TRADE before entry.

## Decision
**Experience:** worth keeping as a calibration aid; no evidence that it improves direction. **Collaboration:** not worth its cost on this evidence. No rule is adopted and no further round is scheduled.
**Activation NONE. STOP.**

## Outcomes
Entry 02:47:54.883, exit 02:52:54.905 UTC (300.022 s), no feed gaps. Move, high, low, long net, short net, in bp:
| Coin | Move | High | Low | Long | Short |
|---|---|---|---|---|---|
| BTC | 15.60 | 15.6 | -16.3 | 10.1 | -23.1 |
| ZEC | 63.79 | 67.2 | -17.7 | 32.5 | -97.1 |
| ETH | 16.73 | 16.7 | -15.6 | 10.9 | -24.3 |
| SOL | 17.74 | 17.7 | -15.2 | 9.5 | -26.3 |
| XRP | 13.36 | 14.7 | -15.4 | 6.3 | -24.0 |
| ADA | 11.06 | 11.1 | -14.8 | -4.6 | -25.0 |
| NEAR | 0.00 | 8.7 | -28.5 | -35.1 | -39.7 |
| HYPE | 44.65 | 50.0 | -3.9 | 33.0 | -56.9 |
| SUI | 5.49 | 7.3 | -12.8 | -20.4 | -36.8 |
| XLM | 2.29 | 4.6 | -10.5 | -29.8 | -31.9 |
| LINK | 10.17 | 10.9 | -31.3 | -14.3 | -36.2 |
| DOGE | 13.07 | 16.3 | -10.9 | 0.1 | -28.5 |
| HBAR | 13.50 | 14.6 | -9.0 | -18.6 | -34.5 |
| RENDER | -20.45 | 20.4 | -25.6 | not fillable | not fillable |
| AVAX | 6.37 | 13.7 | -9.1 | -42.9 | -41.7 |
| BNB | 7.70 | 8.8 | -13.2 | -6.2 | -23.4 |
