# CONV-001-I — implementation of frozen protocol CONV-001-P (`12eed9a`)

Claude, 2026-12-12. Offline implementation only. No model elicitation, PRED-002 access (campaign 1/50, untouched), acquisition, paid resources or execution. All holds are preserved.

## Files

- **`conv.py`** (standard library only):
  - **Bundle:** 16 exact prompt texts, ASCII with LF line endings, checked by a test against the protocol's code blocks.
  - **Sessions:** 54 in total (per model 8 P + 8 C + 2 repeats R1/R8 using the primary text). One random permutation per model, presented round-robin.
  - **Collection:** an empty `responses/<id>.txt` template for each session.
  - **Sealing:** the label mapping is sealed by hash only.
  - **Freeze:** a one-time `MANIFEST.sha256` covering the protocol, `conv.py`, `sessions.csv`, the mapping hash and the prompts.
  - **Scoring:** sections 3–7 of the protocol.
- **`test_conv.py`:** 11 synthetic tests.

## How the edge cases are handled

| Case | Rule implemented |
|---|---|
| Common eligible observations | All baseline candidates (R1–R3 and LOSO) are compared on the **same points**: complete scenarios where LOSO is defined, × 3 models. If there are none, R* is selected on the complete scenarios and LOSO is not eligible. |
| Undefined LOSO fit | Fewer than 5 points, or a singular 4×4 design, makes it undefined. Exact `Fraction` elimination is used, so results are deterministic. |
| Missing triple | The scenario is not scored: D undefined, RI = −1, counted unfavourable. Fewer than 6 complete scenarios is VOID. |
| Zero errors | RI = 0 when P = B = 0. D = 0 is not counted as favourable. |
| Conflicting responses | Two or more distinct `STOP:` values (number vs. number, or number vs. NONE) code as INVALID. Repeating the same value is allowed. An echoed `STOP: <price>` is INVALID. |
| Bounds | NUMERIC only if 0 < stop < 100.00 with at most 4 decimals. Otherwise the response is OUT_OF_BOUNDS or INVALID. |
| Undefined secondaries | Proximity: no eligible pairs makes it undefined; null iterations without pairs are skipped. Framing Φ or ρ with no eligible values makes them undefined, and then the flag is undefined. |
| Manifest | Any mismatch makes the result VOID, and the reason lists the files. Scoring is refused until all 54 responses are non-empty. |

## Tests (executed by Claude)

`python -m unittest conv001.test_conv`: **15/15 OK** (C1 adds 4). See `CONV-001-I-C1_DELTA.md`.
- **Synthetic controls:** positive → SHOWN (F = 8, M = 0.9757); negative → NOT SHOWN (F = 3, M = −0.0271); VOID (model A with 3 non-numeric primary responses) → VOID.
- **Mutation:** 5 of 5 killed: conflicting response → first value; missing triple scored; void rule off; bounds off; manifest unchecked.

## Founder-local steps (Windows PowerShell 5.1, repository root)

```
python conv001\conv.py selftest                                # expect SHOWN / NOT SHOWN / VOID
python conv001\conv.py prepare C:\conv001_run
python conv001\conv.py seal C:\conv001_run C:\private\conv001_mapping.json   # {"A": "...", "B": "...", "C": "..."} with product + version
python conv001\conv.py freeze C:\conv001_run                   # publish C:\conv001_run\MANIFEST.sha256 (and sessions.csv) to Git before session 1
```

For each session, needing separate authorization to begin:
```
python conv001\conv.py next C:\conv001_run                     # prints the two clipboard commands for the next step
```
The save command must keep `-Encoding UTF8`. Windows PowerShell 5.1 then writes a UTF-8 BOM plus CRLF, which the scorer reads correctly (C1) without changing the file. Without `-Encoding UTF8`, PowerShell 5.1 writes ANSI, and the scorer refuses that file by name until it is re-saved. Open a **fresh chat with memory off**, using the product sealed for that label. Paste the prompt, send it, copy the **entire** reply, and save it with the printed `Get-Clipboard` command. Use no follow-ups and no re-asking. A refusal is saved as-is.

```
python conv001\conv.py status C:\conv001_run                   # count only
python conv001\conv.py score C:\conv001_run                    # once, after 54/54; writes score.json
```

Reveal the mapping only after `score.json` is published.
