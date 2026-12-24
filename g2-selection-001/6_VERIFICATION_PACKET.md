# G2-SELECTION-001 · 6 · Independent design-verification packet

**For:** Codex, in the independent verifier role. **Scope:** documentary review of the design. No execution, data or
network is authorized by this packet. Running the synthetic `planning.py` from 001-A is optional and needs its own
founder authorization, because this dispatch says "no simulation".

## Objects under review (pinned)

| Object | Pin |
|---|---|
| Proposition | `2_PROPOSITION.md` `5300c2f9…0483` |
| **Protocol** | `3_PROTOCOL.md` `f62dd29e…f09a` |
| Data requirements | `4_DATA_REQUIREMENTS.md` `c188ea5d…a9ab` |
| Stopping criteria | `5_STOPPING_CRITERIA.md` `32228cb5…b9` |
| Predecessor design | `claude/market-counterposition-001-a` `cfa2befa`; assessment `c5c920cc…b6a`; `planning.py` `3da890dc…e1` |
| Access dependency | MARKET-15M-001-C `28dbbc33` (`55323f9f…015`); probe `61b10d1d`, PASS `0d3f1151` |
| Charter | SL-CHARTER-90D with A6′ (`c74e345`) |

## Checks requested. Answer each PASS, HOLD or FAIL, with the reason.

**Definitions and look-ahead**
1. Is every quantity in Protocol §2 to §3 computable from bars at or before its stated time? In particular, is the
   range strictly before k, is the failure known at the close of k+5, and is the entry at o[k+7]?
2. Do the indices match 001-A's `planning.py`: LOOK 30, CHECK 5, LAG 1, DEAD 15, LAST 374, entry k+7, exit k+15, step
   k += 16? Is the "nine minutes held" statement right?
3. Are missing-bar handling, the usable-session rule and the excluded-event rule deterministic? Could they bias C or H
   (for example, through thin minutes clustering near volatile breaks)?
4. Is the clock conversion correct across daylight-saving transitions? Does excluding early closes by an embedded list
   need the list itself pinned before E1?

**Statistics**
5. Is the influence-function clustered SE correct for a mean and for the C − H contrast within shared sessions?
6. Is the random-direction control (B4) informative beyond B2, or redundant? Is the seed and draw specification
   reproducible?
7. Are B1's thresholds (98% usable, n_C ≥ 3,000, SE ≤ 0.5 bp) consistent with 001-A's planning values? Note that
   "sample sessions" excludes early closes.
8. Is t ≥ 2.24, kept from 001-A, appropriate now that MARKET-EDGE-001 is parked?

**Decision structure**
9. Is reordering to gross tests first and declared cost second (Protocol §7.1) a faithful reading of the founder's
   authorization? Can it turn any 001-A STOP into a pass on the economic question? It is meant not to.
10. Is removing the HFX-001 gate (Protocol §6) consistent with "HFX-001 STOP remains binding on its original scope"?
    The ratio sits at 0.103 against a 0.10 limit at 1.0 bp in planning, so this is material.
11. Do the labels in Stopping §B and §C avoid any claim of an economic edge?

**Scope and constraints**
12. Is anything outside one bounded historical investigation (QQQ, quotes, forward, optimization) still reachable?
13. Do the data constraints keep raw prices founder-local, keys away from Claude and expenditure at zero?
14. Are stages E0 to E5 each separately gated, with no stage authorizing the next?

## Known weaknesses, disclosed by the author

- Free SIP access is unproven. The whole study depends on E0.
- The history is not unseen: the period overlaps the published literature.
- There is one rule and one parameter set. A STOP says nothing about other breakout definitions.
- The planning values assume a random walk at constant volatility. Real tails and event counts will differ.
- This is author work. No part of it is independently checked yet.

## Return format

Publish to `codex/g2-selection-001-v`: one verdict (PASS, HOLD or FAIL), the 14 answers, any required corrections, and
checksums. A HOLD or FAIL leads to a corrected version C with new hashes. A PASS makes the protocol eligible for a
separately authorized E0. It authorizes nothing by itself.
