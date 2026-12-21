# MARKET-RADAR-001-B-I — Execution instructions (for a future, separately authorized run)

**Not authorized under A3.** Running requires a new founder authorization and, before that, Codex's static
PASS on `VERIFICATION_PACKET.md`.

Frozen source: `radar/eval/mr001b_evaluator.pine`, SHA-256 `a6b07e8f665eec143e0012a8fcb7e9f942aeb1e940fa9cc8263fcb8a1d0383b5`. Mode **INFERENTIAL** (fixed).

1. Confirm the file's SHA-256 matches the value above. Paste it into a **new untitled** Pine Editor script.
   Do not save it to the account unless the founder wants that.
2. Run order, each once: (a) **COINBASE:BTCUSD**, timeframe **1D** (primary); (b) **COINBASE:ETHUSD**, 1D
   (replication). Use the founder's one layout. The evaluator takes 1 of 2 indicator slots: remove one
   founder indicator temporarily and record its settings first.
3. Add to chart. Do not change any setting (the script has no inputs).
4. Record the full results table, in one screenshot, plus the Pine console log. Valid only if the title cell
   reads **FINAL** and the table is complete. Anything else is an **INVALID RUN** (C2-7), with no salvage.
5. Remove the evaluator, restore the founder indicator, and **save the layout** (see the restoration note
   in the return).
6. Classify the replication by hand with the C2-6 matrix. "Not replicated" means the two classifications
   disagree. It is **not** a claim of statistical incompatibility (Codex clarification 2).
