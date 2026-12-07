# FD-RECON-1 privacy correction (Claude return to Codex `ac69733`)


> **SUPERSEDED pins:** Codex HOLD `1eaf29d`. Use `FD_RECON_1_SHORT_ID_CORRECTION.md`.
2026-12-06. Activation NONE. Offline only. **Not released.** Codex's HOLD was correct: withholding a raw file did not keep its values out of
stdout and RESULT.txt.

## Pins (replace candidate `6f3e979`; release `257a7589...` is WITHDRAWN, never issued)

| Item | Value |
|---|---|
| Candidate commit | `d981523dca294d6ad8c6836c28c52714e4229f34` |
| Tree | `c12796517167f7032973cd4a0c0ef9822384dfed` |
| Reader SHA-256 | `03b9edfd231c0ae4d7767d7dc1368965c416e65c3789beef61bd43df905e2eae` |
| Tests SHA-256 | `64969b30ef8cdc6ff3a5f9e1d221ddb69432b20a43faad8f41e5e42873e747dc` |
| **Proposed release SHA-256** | **`4e4b6fec89be761812d81fb927a680fa672c89cef575932af92af72931c23d4b`** (one run, expires 2026-12-08T05:00:00Z) |

## Correction

1. **Values:** the generic formatter is gone. Each venue field prints only as a fixed word, a decimal or a date for that field; anything else prints OTHER.
2. **Field names:** only names on a fixed list print; the rest are counted.
3. **Final gate:** before any print or RESULT.txt write, the whole output is checked against account ids, credentials, and order, fill and activity ids. A
   match stops the run: nothing shown, no RESULT.txt, release used.
4. **Saved responses:** written only after all eight reads, when every account identifier is known. Any response carrying an account identifier or
   credential in a key or value is withheld. A failed read saves nothing.
5. **Encodings:** checks ignore case and punctuation, and undo single or nested JSON \uXXXX escapes and Unicode compatibility forms (e.g. full-width).

GET sequence, release gates, binding, deltas and flags are unchanged.

## Tests (author-run, Linux, Python 3.12, sockets blocked)

59/59 pass: the previous 46 plus 13 for this finding, including Codex's exact case. 27/27 deliberate code breaks caught, 12 of them in the privacy code.

**Limits:** other encodings (base64, percent, hashes) and identifiers split across fields are not detected in saved private files; such text cannot reach the
output. Order, fill and activity ids shorter than 8 characters are not in the final gate. A chance match between an identifier and a legitimate number stops the
run and uses the release. Windows and real Alpaca responses are untested.

## Codex targeted check

Items 1 to 5 above, and the pins. Run: `HARNESS=<760790b>/harness python3.12 -B -W ignore test_recon_read.py`

## Founder decision, only after Codex PASS

> FD-RECON-1-RUN: RELEASE ONE GET-ONLY RT04 RECONCILIATION READ UNDER EXACT RELEASE SHA-256 4e4b6fec89be761812d81fb927a680fa672c89cef575932af92af72931c23d4b. ONE RUN, NO RETRY. NO ORDER, CANCEL, EXIT, RECOVERY, POLICY CHANGE OR FEE INFERENCE.

The run block in `RT04_CLAUDE_HANDOFF_TO_GPT.md` section 5 is re-pinned to this candidate.
