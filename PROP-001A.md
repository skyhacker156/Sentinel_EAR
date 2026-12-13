# PROP-001A | Grant record and pre-data amendments | Claude

Activation NONE. All holds preserved. No data opened. Parent: PROP-001.md on claude/prop-001 @ 6023560642bdd1648aa7fd339c1bca92ab7c9265.

## Grant (founder, chat, 2026-12-13 17:45 ET: "i grant usage")
- **Recorded scope:** PROP-001 offline reuse of OP01 `raw(10).jsonl`, SHA-256 d5076ef34e28b2ae092a45d00ec59c2fe27ab6b8101eec0e7aa195d5cd7f2c4f. The duplicate `raw(10)(1).jsonl` is excluded.
- **Products:** BTC-USD, ETH-USD and SOL-USD only.
- **Oracle R2:** not included. Its hash and duration are unpublished, so it would need a separate, explicit grant.
- **No broadening:** the grant does not extend PRED-002, any other archive, redistribution, new collection or any later study.
- **Execution route:** founder-local. Claude still has no access to the archive.

## Amendments to PROP-001, fixed before any data is opened
1. **Disturbance threshold (§4).** The threshold is the 95th percentile of BTC 1 s turnover over the whole analysis window. That uses later BTC data but never any responder data. This corrects §4's "no later BTC data", which a whole-session percentile cannot satisfy. A trailing threshold would discard about 300 s of an 897 s session. The study is descriptive, not predictive. If the 95th percentile is 0, the smallest positive BTC bin is used instead.
2. **Merge (§4).** Merging chains across exceedances: a new onset requires at least 10 s since the previous above-threshold bin. A sustained burst is therefore one onset.
3. **Window.** Whole exchange seconds from the latest first heartbeat to the earliest last heartbeat of the three products. Onsets must have room for the full −5…+5 s offset range. Circular shifts are all integers with 60 ≤ |k| ≤ 300, 482 in total. If the window is shorter than 660 s, the run STOPs.
4. **Turnover.** USD notional per match is price × size, binned on floor(exchange time / 1 s). Initialization records are excluded. Tickers are not used.
5. **Integrity STOPs** (any one; no outputs written):
   - MRS-001C identity checks: hash, counts, key reconciliation, explicit-UTC timestamps, receipt order, BTC consecutive trade IDs.
   - Nonconsecutive ETH or SOL trade IDs in file order.
   - Median receipt − exchange lag differing across the three products by more than 1 s.
6. **Reporting.**
   - `integrity.json`: M1 to M3, written first, plus the window.
   - `behavior.json` and `profiles.csv`, per direction:
     - onset count and threshold;
     - aligned mean responder turnover at each offset, and as a ratio to the session mean;
     - shifted minimum, median and maximum;
     - rank of the aligned value from the top among 482 shifts, with ties.
   - Directions: BTC → ETH, BTC → SOL, and both reversed (B4).
   - STOP_COVERAGE if fewer than 20 onsets in a direction.
   - No significance claim. Offset 0 cannot separate propagation from common shocks or batching.

## Implementation
- **`prop001/replay.py`:** stdlib only. It loads MRS-001C `mrs001c/replay.py` unchanged for the identity checks.
- **`prop001/test_replay.py`:** Claude ran it, PASS 8/8, on a generated fixture only:
  - a planted BTC → ETH +2 s pattern recovered at rank 1/482, with the independent SOL series not ranked top;
  - hash STOP;
  - ETH ID-gap STOP with no outputs;
  - cross-product lag STOP;
  - chained merge;
  - coverage STOP;
  - circular-shift identity;
  - fixed constants.
- **Not executed:** anything on OP01.
- **Run instructions:** `prop001/FOUNDER_COMMANDS.md`.
