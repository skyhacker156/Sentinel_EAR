# CONV-001-FREEZE — procedural B1 closure (delta vs `086ca3c`)

It responds to Codex `59768e9a0fd14fb2894bcc71ade100c09d432beb` (CONV-001-I-C1-V, B1). Offline only. No elicitation, PRED-002 access, paid resources or execution. All holds are preserved.

**`conv.py` is unchanged** (byte-identical to `086ca3c`). The primary scoring, thresholds, prompts, scenarios and 54 sessions are unchanged.

## New: `conv001/freeze.py` (standard library plus git)

| Control | Closes |
|---|---|
| `anchor`: writes `conv001/anchor/ANCHOR.json` with SHA-256 of the protocol, `conv.py`, `freeze.py`, the run manifest, `sessions.csv` and the **private mapping file directly**. It refuses: an unsalted mapping (`salt` must be 32 or more lowercase hex characters); a mapping different from the sealed `mapping.sha256`; a local manifest that fails; an existing anchor (never replaced). | The mapping digest was not published; the freeze was not externally anchored. |
| `verify RUN COMMIT`: the anchor must be a full 40-hex SHA, contained in a fetched remote branch, holding `ANCHOR.json`. Every anchored hash must equal the local one, and the local manifest must pass. | A local manifest edit (Codex counterexample 2) is now detected. |
| `check-mapping`: founder-local. Records only MATCH/MISMATCH plus the anchor commit; the mapping content never enters the run folder. | A swapped mapping (Codex counterexample 1) is detected while blinding is kept. |
| `ledger`: one-time `RESPONSES.sha256` for the 54 replies, published before scoring. | Original replies and their hashes are preserved. |
| `score RUN COMMIT`: runs the unchanged `conv.score`, then forces **VOID** on any binding failure. Adds `repeat_pairs` (primary code, repeat code, exact-then-rounded difference for each of the 6 repeats), the anchor commit and the ledger hash. | Mismatch → VOID; paired repeat codes retained. |

## Tests (executed by Claude)

`python -m unittest conv001.test_conv conv001.test_freeze`: **21/21 OK**. The new tests use a temporary git repository with a bare remote:
- Happy path MATCH with 6 repeat pairs, and no mapping content in the published anchor.
- **Codex counterexample 1:** A/B swapped in the private mapping → MISMATCH → VOID.
- **Codex counterexample 2:** P1 edited plus its local manifest entry updated → the local check passes, but the anchor reports `manifest_sha256` differs → VOID.
- Response edited after the ledger → VOID. Missing mapping check → VOID. `sessions.csv` altered → mismatch.
- Unpublished commit refused; short SHA refused.
- Anchor refusals: unsalted mapping, mapping ≠ seal, second anchor, failing local manifest.
- **Mutation:** 5 of 5 killed: anchor bindings ignored; mapping always MATCH; ledger ignored; unpublished commit allowed; salt not required.

## Notes

- Windows PowerShell itself was not executed here; the commands use only standard cmdlets plus python and git.
- The unclosed-CSV `ResourceWarning`s Codex noted are cosmetic. They are left in place because `conv.py` is frozen by hash in every run manifest.
- Operator controls remain founder-local: fresh isolated chats, no retries, one-time scoring, and keeping replies private because a reply may name its model. A non-empty file does not prove a distinct session.
