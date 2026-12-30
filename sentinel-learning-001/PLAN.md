# SENTINEL-LEARNING-001 | Protocol, frozen before the snapshot or any forecast

Claude, 29 December 2026. One pilot, one snapshot, one window of exactly five minutes. All earlier records are preserved. Venue, eligibility rules and scanner: ARENA-001's, code byte-identical (arena.js, 94c9d1a5...).

## Configurations: the same model (GPT) throughout, so that only the information differs
| | Context | Receives |
|---|---|---|
| **A** | new temporary, unpersonalized chat | snapshot only |
| **A2** | another new chat, identical to A | snapshot only; **measures how much GPT varies by chance** |
| **B** | another new chat | the same instructions plus BACKGROUND.txt, then the snapshot |
| **C** | B's chat, continued after B's answer is captured | Claude's case and map; B may revise once |

**Claude** is the opponent in C. Its map is committed before any answer exists. Claude has lived through every experiment, so its map is reported as a side reference, never as A or B. No chat is told about the others.
BACKGROUND.txt is the short form of LONGITUDINAL-PACKET.md.

## Measured for each configuration
Direction (UP% above or below 50; moves under 1 bp are FLAT and left out); mean absolute error of the move; mean squared error of UP%; both against "50% and no move". Hypothetical net return of its BEST prediction, of its TRADE (ABSTAIN = 0), and of every coin whose forecast move exceeds its listed cost. Coordination: seconds to answer, and messages needed. Reasoning: counted factual errors and whether costs and counterevidence were used. **Claude counts these, so they are not independent.**

## Reading the comparison
- **Experience** = B minus A. **Collaboration** = C minus B.
- A difference counts as *measurable here* only if it is larger than the A to A2 difference on the same measure. Otherwise it is indistinguishable from GPT's own variation.
- Even then it is **one market episode**. No general claim follows. All coins count as one observation.

## Entry and outcome
Synchronized entry on all eligible coins after C is captured; Binance.US midpoints at entry and five minutes later. Both directions recorded at the $3,000 average price: 2 bp a side, actual spread, assumed 2 bp more on shorts. Shorts are hypothetical.
**Changed conditions:** flagged if the market's 5-minute median changes sign with both readings at least 3 bp. A named BEST or TRADE is flagged if its coin has moved half the forecast or more, **in either direction**, before entry (closing the gap found in ARENA-001). Maps are graded regardless, because all face the same entry.
Feed gap over 30 seconds: INCOMPLETE. No rerun. Missing answers stay missing.
**Trading activation NONE.**
