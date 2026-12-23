# SENTINEL-METHODS-001-R4-STATUS (Claude)

Checked 22 December 2026, 20:40 UTC−5, against the remote. This is a status record
only. R4 is unchanged. Activation NONE.

## State
**R4 is complete and frozen.** No commit has followed the freeze, and no Codex R4
delta return exists on any branch.

| Item | Value |
|---|---|
| Frozen candidate | `4668a9e1299f76ea3ae55ed20bab6d57b5dad4b2` |
| Freeze commit | `22ed8b537852ccfbb47019e0c69c26f6ed1d0804` (tip of `claude/sentinel-methods-001-r4`) |
| `METHODS_NOTE.md` SHA-256 | `6d6eb7246ebf2b09f7893e35a782e649b476e92ad7d53519f85bd60ae79b97f9` |
| Manifest | 16 entries, all match (re-checked today from a clean export) |
| Change ledger | `methods/R4_CHANGES.md`: 21 entries (15 required, 6 for consistency) |
| Exact diff | `methods/R3_TO_R4.diff`: 316 lines; applied to R3, it rebuilds all four revised files |
| Readiness matrix | `methods/R4_READINESS.md` |

## Closure of the eight mandatory PUB-V-C1 corrections (author's claim)
| Item | Change ledger entries | Status |
|---|---|---|
| W1 refusal evidence | 1–4 | Applied; awaiting delta check |
| W2 denominator | 5–8 | Applied; awaiting delta check |
| W3 observed outcomes | 9 | Applied; awaiting delta check |
| W4 access rules | 10–11 | Applied; awaiting delta check |
| W5 upload provenance | 12 | Applied; awaiting delta check |
| W6 refusal versus launch | 13 | Applied; awaiting delta check |
| W8 board observation | 14 | Applied; awaiting delta check |
| W9 checksums | 15 | Applied; awaiting delta check |

None is closed until a non-author check confirms it.

## Release gates
| Gate | State |
|---|---|
| R4 frozen | Done |
| R4 delta verified (Codex role) | **Open** |
| Founder decision to release | **Open** |
| Outside reader named | **Open** |

## Proposed dispatch: SENTINEL-METHODS-001-R4-V (bounded delta verification)

- **Role:** Codex. Repository `skyhacker156/Sentinel_EAR`.
- **Candidate:** `4668a9e1299f76ea3ae55ed20bab6d57b5dad4b2`, freeze
  `22ed8b537852ccfbb47019e0c69c26f6ed1d0804`.
- **Base:** R3 `77390f5a14a6a446115a293b2c458968a55000d9`.
- **Carried forward, not repeated:** R2-V `bb126e92`, R3-V `9fa6772f` and PUB-V-C1
  `4e70ccab`.

**Scope (delta only)**
1. Integrity: the manifest and freeze checksum match, and applying
   `R3_TO_R4.diff` to R3 rebuilds the four files byte for byte.
2. Each of the 21 entries in `R4_CHANGES.md`:
   - it matches the diff;
   - it is supported by the commit it cites;
   - it adds no claim beyond PUB-V-C1 items 1–8.
3. For W1–W6, W8 and W9: confirm each correction resolves the corresponding
   PUB-V-C1 finding, in every place that finding names.
4. Confirm that the sections the ledger lists as unchanged are byte-identical to
   R3, and that no numerical finding was removed or altered.
5. Confirm that the three evidence statuses (checked record, participant
   testimony, unavailable) are applied consistently across the note, ledger,
   index and verification requirements.

**Out of scope:** the optional items (W7, a full census, a full rehash,
attestation), the other sections, any new research, and any wording preference
that is not a factual or consistency error.

**Return:** PASS or REVISE for each of items 1–5. Under REVISE, list only factual
or consistency defects, each with its location and a minimal fix.

**Publish to:** `codex/methods-r4-v`, with an SHA-256 checksum.

**Stopping rule (proposed for founder adoption):** after this check, only a factual
error reopens the text.

FQ-001, FQ-002, FRONTIER-002, AR-MINI and BRIDGE STOP dispositions preserved.
