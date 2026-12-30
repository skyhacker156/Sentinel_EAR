# SENTINEL-TACTICAL-COUNCIL-002 | Protocol, frozen before the packet or any model's view

Claude, 29 December 2026. One packet, one exchange, one 15-minute window. COUNCIL-001 (0d4da64) is preserved unchanged. **Not blind:** I know its result, and the evening's market has been rising.

**Council:** GPT, Gemini, Grok in new temporary or private chats. **Claude** convenes, locks a control view before reading any answer, and selects.
**Speed:** the rules go out first in PRIMER.txt, identical for all, so only data and answers travel after the packet. Target 90 seconds from packet to entry; the actual figure is reported.
**Packet:** changes in time order, oldest to newest. BTC, ETH, SOL, XRP.

## Two separate judgments
- **LEAN:** market up or down over the 15 minutes, with confidence. Everyone gives one, including those who abstain. Scored against the median midpoint change of the four coins. Lean accuracy says nothing about profit.
- **TRADE:** a position with target, loss limit and chance, or ABSTAIN. Scored net of costs. ABSTAIN = 0.

## Round 2
Each model sees the other two answers, must name the strongest weakness in the opposing reasoning, must state any new information gained or NONE, and may keep or change its view. All dissent is recorded and scored whether or not it is selected.

## Entry and staleness
Conditions are rechecked at one synchronized cutoff. A call is **STALE** if any of these holds:
1. its coin has moved since the packet by half the target or more in the called direction;
2. its coin has moved by half the loss limit or more against it;
3. the market's 5-minute median has changed sign against the call, with both readings at least 3 bp in size.
Leans are tested by rule 3 only. Stale calls are still tracked and shown, but left out of the averages.

## Compared, same cutoff and window
Originals; revisions; Claude's control; Claude's selection; the opposite of every trade; ABSTAIN (0). **Majority and minority direction** come from the final leans and are scored as equal averages of all four coins, 25 bp target and loss limit. Both baskets open regardless of the votes.
Costs: 2 bp a side, actual spread, assumed 2 bp more on shorts. Shorts are hypothetical. Everything closes at exactly 15 minutes.

## Did deliberation add information?
Judged on three points, stated separately: (a) did any model name a specific new fact or argument that the packet supports; (b) did leans or trades change, or only confidence; (c) did the average net result of non-stale trades change. If only confidence moved, the answer is "merely changed confidence". **One episode settles nothing in general.**

Feed gap over 30 seconds in the window: INCOMPLETE. No rerun. Missing answers are recorded as missing.
**Trading activation NONE.**
