# BEDROCK BD-002C: within-run BREACH gate (Claude return, FD-BEDROCK-2C)

2026-12-06. Offline only. No operational use before BD-003. Track A HOLD. Activation NONE. **Codex: do not dispatch until the founder confirms capacity.** Unaffected acceptance carries forward.

| Item | Value |
|---|---|
| Candidate | `076ad7ec1becc50a41eb29e18fdaa3952a4315d6` (branch `claude/bedrock`; replaces `0d7b4fd`) |
| Tree | `6d0583e99a19954766159a491d972d2b2a7c3ac0` |
| `harness/sl_pt_001i/p21_paper.py` | `3084b0bd4f6b9586c01f69b4ceff2b30c18c1aa4fd8e98839087b28d4dc34645` |
| `harness/sl_pt_001i/reality.py` | `d5e9a2ef457e4fedce554a3e8f81bf56259fc38d6ef7b18e354c851e859f1df6` (unchanged) |
| `bedrock/test_bd002.py` | `7b0784666c505523672089ca8f507f4ab57c70e65c4b99eaf32a85f7c377985c` |
| Production diff | `p21_paper.py` +7 -7; net zero |

**Issue.** A BREACH that cleared itself within one run let the exit go out.
**Reproduced on `0d7b4fd`:** the venue shows pre-BUY balances for one comparison, then the truth. Sends: 1 BUY, **1 SELL**.
**Now:** 1 BUY, **0 SELL**. Any BREACH in the journal blocks every native BUY or EXIT, checked before the proposal and again just before the intent. Nothing in this slice clears it. UNKNOWN still clears on a good re-read.

**Controls:** a BREACH after the last order sends nothing further; agreement after BREACH still refuses both sides at both checks; runs without a BREACH still exit natively.
**Tests:** BD-002 33/33; ofc164 31, ofc199 11, ofc218 16, ofc237 11, ofc240 15, RT04-X 41: all pass.

**Budget:** kernel unchanged at 175. `p21_paper.py` is now 47 lines added against the original (V1 reported 46): one existing line was edited in place, so the file is no longer. Tests 469 lines (V1 reported 423).

**Consequence to weigh in BD-003.** One slow balance update after a BUY now strands the position until a separate founder release. The 120-second hold before the exit check makes that less likely, not impossible. "Broker has not shown my trade yet" and "broker disagrees with my trade" are both BREACH today; BD-003 should tell them apart
before any operational use, along with a durable disposition.

**Codex check, when refreshed:** I1, H5, I2, the U3 edit, and this gate. No broad regression.
