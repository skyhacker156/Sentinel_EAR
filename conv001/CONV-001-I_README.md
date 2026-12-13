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

`python -m unittest conv001.test_conv conv001.test_freeze`: **21/21 OK** (15 + 6 FREEZE). See `CONV-001-I-C1_DELTA.md`.
- **Synthetic controls:** positive → SHOWN (F = 8, M = 0.9757); negative → NOT SHOWN (F = 3, M = −0.0271); VOID (model A with 3 non-numeric primary responses) → VOID.
- **Mutation:** 5 of 5 killed: conflicting response → first value; missing triple scored; void rule off; bounds off; manifest unchecked.

## Founder-local steps (Windows PowerShell 5.1, repository root, clean checkout of `claude/conv-001-freeze`)

These steps supersede the earlier sequence; they add the CONV-001-FREEZE binding controls. `RUN` = `C:\conv001_run`. The private mapping stays **outside** the repository and the run folder.

**1. Private mapping (salted, never published).** Fill in the three product + version strings:
```
$salt = -join ((1..32) | ForEach-Object { '{0:x2}' -f (Get-Random -Maximum 256) })
@{A='<product+version>'; B='<product+version>'; C='<product+version>'; salt=$salt} | ConvertTo-Json | Set-Content -Encoding UTF8 C:\private\conv001_mapping.json
```

**2. Prepare, seal, freeze, anchor (no elicitation):**
```
python conv001\conv.py selftest
python conv001\conv.py prepare C:\conv001_run
python conv001\conv.py seal C:\conv001_run C:\private\conv001_mapping.json
python conv001\conv.py freeze C:\conv001_run
python conv001\freeze.py anchor C:\conv001_run C:\private\conv001_mapping.json
git add conv001\anchor\ANCHOR.json
git commit -m "CONV-001 anchor"
git push origin HEAD:founder/conv-001-anchor
git fetch origin
$A = git rev-parse HEAD                      # the immutable reference; record it, never replace it
python conv001\freeze.py verify C:\conv001_run $A          # must print MATCH
```
`ANCHOR.json` publishes the SHA-256 of the protocol, `conv.py`, `freeze.py`, the run `MANIFEST.sha256`, `sessions.csv` and the **private mapping file itself**. The salt prevents the mapping being recovered by guessing product names. The mapping content is never published.

**3. Sessions** (each needs authorization; re-run `verify` first on any day you collect):
```
python conv001\freeze.py verify C:\conv001_run $A
python conv001\conv.py next C:\conv001_run
```
Open a **fresh chat with memory, projects, files and repository access off**, using the product sealed for that label. Paste the prompt, send it, copy the **entire** reply and save it with the printed `Get-Clipboard -Raw | Set-Content -Encoding UTF8 …` command. Use no follow-ups and no re-asking, and save refusals as-is. Replies may name their model: keep `responses\` founder-local and do not show replies to the scorer, who needs only the labels.

**4. Seal the responses, then score once:**
```
python conv001\freeze.py ledger C:\conv001_run                          # after 54/54
Copy-Item C:\conv001_run\RESPONSES.sha256 conv001\anchor\RESPONSES.sha256
git add conv001\anchor\RESPONSES.sha256; git commit -m "CONV-001 responses ledger"; git push origin HEAD:founder/conv-001-anchor
python conv001\freeze.py check-mapping C:\conv001_run C:\private\conv001_mapping.json $A   # prints MATCH or MISMATCH only
python conv001\freeze.py score C:\conv001_run $A
```
`score` runs the unchanged scorer and then forces **VOID** if any binding fails: anchor not a published full SHA; any anchored hash ≠ local; local manifest fails; mapping check not MATCH for this anchor; any response changed after the ledger. `score.json` adds paired repeat codes (`repeat_pairs`), the anchor commit and the ledger hash. Publish `score.json`, then reveal the mapping.
