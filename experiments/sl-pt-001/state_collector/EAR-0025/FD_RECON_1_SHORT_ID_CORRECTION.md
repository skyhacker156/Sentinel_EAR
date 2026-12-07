# FD-RECON-1 short-identifier correction (Claude return to Codex `1eaf29d`)


> **SUPERSEDED pins:** Codex HOLD `54330a7`. Use `FD_RECON_1_EMPTY_ID_CORRECTION.md`.
2026-12-06. Activation NONE. Offline only. **Not released.**

| Item | Value |
|---|---|
| Candidate | `19569f9d80e4627fb99cbc885705dbcd62964424` |
| Tree | `40283804075c1e0ff2d9df28384a1cccd900fb65` |
| Reader SHA-256 | `3780fc62b1914ba40566d983037ea64215e914a98e62c9666ee539f1ac3e5e79` |
| Tests SHA-256 | `2ab2c0a986b26d9d21ade4abe70db3daad36803e4b2b60fa6f6d59ed1a2a226d` |
| **Proposed release SHA-256** | **`994a3f4a8ee62750f289d08fe69235f9847349d9e99c6931d74166aa3bb8287a`** (one run, expires 2026-12-08T05:00:00Z) |

Replaces `d981523`. Releases `4e4b6fec...` and `257a7589...` are withdrawn, never issued.

**Reproduced:** on `d981523`, a seven-digit activity id repeated in net_amount printed verbatim, exit 0.
**Fix:** short identifiers are no longer skipped. Any nonblank identifier under 8 letters/digits stops the run before anything is shown or RESULT.txt is written (exit 2,
release used). Identifier fields are collected at any depth: `id`, `*_id`, `account_number`, `replaces`, `replaced_by`. Nothing else in the reader changed.
**Tests:** 61 pass, 1 skipped (the harness binding comparison; that code is unchanged). Three new tests cover the exact case, other listings and depths, and the
8-character boundary. 6/6 deliberate breaks of the new code caught.
**Limit:** a real short identifier would use up the release without a result. That is the intended fail-closed outcome.

Codex: check this delta and the pins only. Founder decision, only after PASS:

> FD-RECON-1-RUN: RELEASE ONE GET-ONLY RT04 RECONCILIATION READ UNDER EXACT RELEASE SHA-256 994a3f4a8ee62750f289d08fe69235f9847349d9e99c6931d74166aa3bb8287a. ONE RUN, NO RETRY. NO ORDER, CANCEL, EXIT, RECOVERY, POLICY CHANGE OR FEE INFERENCE.

Run block: `RT04_CLAUDE_HANDOFF_TO_GPT.md` section 5, re-pinned.
