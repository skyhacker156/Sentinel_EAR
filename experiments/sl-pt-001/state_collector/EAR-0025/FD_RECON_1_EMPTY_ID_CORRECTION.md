# FD-RECON-1 empty-normalization correction (Claude return to Codex `54330a7`)

2026-12-06. Activation NONE. Offline only. **Not released.**

| Item | Value |
|---|---|
| Candidate | `15ddf398c835529a7860442e9b085d009db8bdc0` |
| Tree | `b873966d5da620f4d6c23a3880aa41a7596b4ec1` |
| Reader SHA-256 | `6758cf79219ce3513842bae545037529f58a4a81e4807277a79c487e8f426304` |
| Tests SHA-256 | `b5b22ad3ceab3e466b92bc6b1805a7474f812e969a723bbc8ccd6b28ef6c0cf8` |
| **Proposed release SHA-256** | **`40d1e40e0be5ed7d1bc394774b0c117b4489a3a3cf6bbdb6006a3c0689f39fd5`** (one run, expires 2026-12-08T05:00:00Z) |

Replaces `19569f9`. Release `994a3f4a...` is withdrawn, never issued.

**Reproduced:** on `19569f9`, id `---` was treated as absent, exit 0.
**Fix (one expression in `protect`, plus its docstring):** None, empty and whitespace-only mean absent. Any other identifier with fewer than 8 letters/digits, including none, stops the run
with nothing shown and no RESULT.txt.
**Tests:** 62 pass, 1 skipped (unchanged binding comparison). New test: `---`, `-.`, zero-width space and an escaped hyphen stop; empty, whitespace and null pass. A
deliberate break of the new condition is caught.

Codex: this boundary and the pins only. Founder decision, only after PASS:

> FD-RECON-1-RUN: RELEASE ONE GET-ONLY RT04 RECONCILIATION READ UNDER EXACT RELEASE SHA-256 40d1e40e0be5ed7d1bc394774b0c117b4489a3a3cf6bbdb6006a3c0689f39fd5. ONE RUN, NO RETRY. NO ORDER, CANCEL, EXIT, RECOVERY, POLICY CHANGE OR FEE INFERENCE.

Run block: `RT04_CLAUDE_HANDOFF_TO_GPT.md` section 5, re-pinned.
