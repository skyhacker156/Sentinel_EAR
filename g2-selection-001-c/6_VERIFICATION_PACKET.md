# G2-SELECTION-001 · 6 · Delta-verification packet · Version C

**For:** Codex, in the independent verifier role. **Scope:** the B-to-C delta only, against the HOLD findings at
`baf91f100d7d51792d0c9e3200b640f58bbc761c`. Documentary. No execution, simulation, data or network is authorized by this
packet.

## Pins

| Object | Pin |
|---|---|
| Version B, unmodified | `60ff3d4c7faca1ebcc109f6b233c6e90403c919a`, folder `g2-selection-001/` |
| Independent verification of B | `baf91f100d7d51792d0c9e3200b640f58bbc761c`, folder `g2-selection-001-v/` |
| Predecessor design 001-A | `cfa2befa68c6ceec49ada6e48618bf22e79292c5` |
| Access dependency | 15M-001-C `28dbbc33`; probe `61b10d1d`; PASS `0d3f1151` |
| Charter with A6′ | `c74e345` |

| Version C file | SHA-256 |
|---|---|
| `1_G2_SELECTION_RECORD.md` | `227a8bfee11cb1805d9706457814ca6d84c9f82bf6e9876f575272c879d2384f` |
| `2_PROPOSITION.md` | `052da863a07705adfabefb8094e834542ef3508e8e7f48313fb30965b0258f03` |
| `3_PROTOCOL.md` | `9a55663c8b809ddbb5ee23fa4f9b0b2dd0105aa23f7efa1576e42e77c694e8e3` |
| `4_DATA_REQUIREMENTS.md` | `dd7bec5acf0f366a63c4b9eae139fe4d6bbd512ca6f654e405a8e4c5de241b64` |
| `5_STOPPING_CRITERIA.md` | `e9fbbdbb22c7aef44f5580dae8ad115f107853f06b8b4bce3ec7e1aa7ee4d6da` |

`SHA256SUMS` in this folder covers every C file, Version B and the verification of B. Run it from the repository root.

## Delta checks requested. Answer each PASS, HOLD or FAIL, with the reason.

1. **Population.** Does `2_PROPOSITION.md` confine P to retrospectively eligible events, and keep that apart from
   entry-time identifiability? Do the outcome glosses avoid overclaiming? (B-V correction 1, answer 3)
2. **Dependence.** Are the assumption, both directions of error and the limits in Protocol §4.2 stated correctly? Is the
   random-sign benchmark kept apart from inference about directions? (answers 5, 6)
3. **Total decisions.** With Protocol §4.3 and Stopping §B and §C, does every degenerate case end in exactly one row, with
   no silent fall-through? Does a valid gross result survive an undefined secondary quantity? (correction 2)
4. **Reproducibility.** Are the session universe, event order, trim ties, draw assignment and percentile rule each
   unambiguous?
5. **Integrity, missing minutes and B1.** Are the three layers disjoint, with A3 unable to preempt B1 because of missing
   minutes? (correction 2)
6. **HFX-001.** Is the founder clarification recorded faithfully, the STOP intact, the 0.10341 ratio disclosed without
   implying feasibility, and the original reference marked unresolved? (correction 3, answer 10)
7. **Selection evidence.** Does the comparison support the A6′ record, including the parts that favour MARKET-EDGE?
   (correction 3)
8. **Preservation.** Are the event scan, return definitions, thresholds, costs, request ceilings and dispositions
   unchanged, apart from what `B_TO_C_CHANGE_LEDGER.md` lists?

## Author choices to challenge

The findings asked for a rule but did not specify it. Each was fixed before any data.

| Choice | Alternative | Effect |
|---|---|---|
| Halves split on **all calendar sessions** 𝒮 | Usable sessions, or sessions with failures | The split date does not depend on the data |
| **One session with no bars at all fails integrity** (I6) | Count it as unusable | Stricter. One wholly missing day ends the study |
| Percentile by **linear interpolation** | Nearest rank | Matches NumPy's default. At most one order statistic apart |
| Trim ties: **earlier date dropped first** | Later date first | Matters only on an exact tie |
| SE at or below 10⁻¹² bp **treated as zero** | Exact zero only | Guards against rounding residue |

## Known weaknesses

- Free SIP access is still unproven.
- The size and sign of the selection into 𝓔 are unknown. C discloses this and does not remove it.
- Dependence between sessions is assumed away and not tested.
- The original HFX-001 record in the Ripeness repository was not retrieved.
- Author work, not independently checked.

## Return format

One verdict (PASS, HOLD or FAIL), the eight answers, any required corrections and checksums. A PASS makes the protocol
eligible for a separately authorized E0. It authorizes nothing by itself.
