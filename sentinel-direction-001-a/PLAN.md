# SENTINEL-DIRECTION-001-A | Plan, frozen before fresh prices were viewed

Claude, 28 December 2026. Basis: Codex d7c1902 (REVISE, structural asymmetry confirmed); its corrections to the audit are accepted. **Not blind:** I know the 27 December results. Existing thresholds are reused or mirrored, not fitted.

## Design
Three rounds. Each: hunt up to 5 minutes, one information cutoff, then a 15-minute horizon. The next hunt starts when the horizon ends, so cutoff windows do not overlap. Five minutes of warm-up first.
**Cutoff** = first 5-second check at which either arm has a signal on an eligible coin, held for two checks. With no signal in 5 minutes, the cutoff is that moment and both arms stand aside.
**Eligible:** the 18 coins of ORDERFLOW-003 with a round-trip cost of 10 bp or less on $3,000 at Binance.US.

## Two arms, same cutoff
**ORIGINAL (long-only):** ORDERFLOW-003 observer, byte-identical (SHA-256 f2fbb0a1...). GREEN = LONG, else NO TRADE. If it has nothing at the cutoff, its first later GREEN within the 5-minute hunt is kept separately as ORIG-LATER, so that the neutral arm cannot suppress it.

**NEUTRAL:** same thresholds, mirrored. I = (bought - sold) / total, at the aggressor side.

| Signal | LONG | SHORT |
|---|---|---|
| Absorption, 3 min | I <= -0.30, price >= -3 bp, last >= 5 bp above low | I >= +0.30, price <= +3 bp, last >= 5 bp below high |
| Confirmation, 60 s | I >= +0.30, price >= +3 bp | I <= -0.30, price <= -3 bp |

**ABSTAIN if any:** flow too thin (same minimums), cost above 10 bp, no signal, signals conflict, market 5-minute median 3 bp or more against the call, price already moved 15 bp or more in the call's direction over 3 minutes, or not held for two checks.
The last two context limits are judgments prompted by last night. They apply equally to both directions.

The bullish case, bearish case and abstention reasons are generated from the readings at the cutoff for **every** eligible coin. Only the table's rules decide; the 15-minute, 1-hour and 4-hour changes are shown, not scored. Primary per arm: first in the observer's list order.

**Chances, set now:** signaled direction first 33%, opposite first 27%, neither 40%. ABSTAIN: 27 / 27 / 46. Break-even is about 58% of resolved longs and 62% of resolved shorts, so **every trade is expected to lose on average**. This tests direction, not profit.

## Outcomes
- At each cutoff **both** a long and a short are opened on every eligible coin, whatever the calls. Inverses and no-signal comparisons therefore exist before any outcome.
- Entry: average price for $3,000 on the correct side of the book. Target and loss 25 bp each way. Longs exit on the bid, shorts on the ask. Targets fill at the target; losses and expiries at the average price for $3,000.
- Fee 2 bp a side. Shorts carry a further assumed 2 bp for borrowing. **Shorts are hypothetical:** not available on this spot venue, and the 2 bp is an assumption, not a quote.
- The first level reached in time order decides. Excursions and one-minute positions are kept.

## Counting
One cutoff = one episode, however many coins. Adjacent rounds whose market medians move the same way are also reported as one merged episode. At most three.
**No verdict on skill is possible from three episodes.** Reported as counts and averages only.

## Integrity
Predictions are committed at once after each cutoff; delay and any level already hit are reported. Feed gaps over 5 seconds are listed; over 30 seconds makes a round INCOMPLETE. No reruns, replacements or threshold changes.

No orders, leverage or infrastructure. **Trading activation NONE.**
