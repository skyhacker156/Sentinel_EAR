# HLX-002 admission: STOP

Authority `053b57e`. No harness was written. Neither arm was run on any case. No case content appears here.

## Pins checked

| Item | Result |
|---|---|
| Private package `65a1e3f1a88f2aaea22cd84eaafd95a71bbac4cce0f7af3a1bf8e59ec9a6767e` | matches |
| Comparator `5fbb8c88`, script `21842a25ec085a2fd5a0b15e109dc1a8e84c0bc606734f73dd197d309115ba4d` | matches; 120 lines |
| Bedrock `076ad7ec1becc50a41eb29e18fdaa3952a4315d6` | unmodified |

## Stop 1: too many cases copy faults Bedrock was already tested on

The protocol allows four. Claude counts **nine of twelve**: the same fault on the same leg or at the same moment is already in Bedrock's tests. Leaving out the three most arguable still gives six. Only a reading that requires identical numbers or timing could get under four, and the protocol says "copy a fault", not "copy a test".

The per-case map is private: SHA-256 `aaf70363316b9d27952cac1e14f3eb9db0906c4e8398e512cd47092adaaddc60`. Claude wrote both Bedrock and this rule, so GPT or Codex should check the count.

## Stop 2: the two arms price the SELL differently

| Arm | SELL limit |
|---|---|
| Bedrock | bid, rounded down |
| Comparator and private binding | bid × 0.998, rounded down |

The protocol requires Bedrock's frozen formulas for both. The binding is wrong: 0.998 belongs to Bedrock's entry sizing and to the separate RT04-X recovery tool, not its exit.

Evidence at `076ad7e`: `lifecycle.py` `marketable_limit` and `propose_exit`; `p21_paper.py` `_proposal_inner` calls `exit_plan(..., 0, ...)`. One ordinary Bedrock test trip, not a case, sent its SELL at 43706.7 with the bid at 43706.7.

Effect: the comparator can refuse a sale Bedrock would make, when the BTC is worth $10.03 to about $10.05 at the bid.

## Other findings

- **Runnability:** one case looks NOT RUNNABLE on native START. The other eleven still meet every minimum.
- **Poll timing:** the comparator first reads balances at the planned exit; the binding says ten seconds later. Not a stop, but should be recorded.
- **Not settled:** whether the harness fits in 200 lines, and how far Bedrock's existing test fixtures can express the private venue rules. Work stopped at the mandatory failures.

## Complexity

Harness 0 lines (not built). Comparator 120. Bedrock `sl_pt_001i` package: 33 files, 9,295 lines.

Operational activation NONE. Track A HOLD.
