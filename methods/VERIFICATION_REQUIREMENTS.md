# Outstanding factual verification requirements — SENTINEL-METHODS-001

**Current status is in "Status at R4" below.** The first two tables keep the
original wording of each check, including wording that later proved wrong.

Before the note is shown to any outside reader, the items below need checking by
someone other than its author. Each is a factual check of the record, not a review
of the argument. Suggested reviewer: Codex (CODEX-HANDOFF-001 item 4) or an
outside reader. Priority: **H** = a conclusion depends on it; **M** = a number or
attribution; **L** = presentation.

| # | Item | Check | Priority |
|---|---|---|---|
| V1 | Evidence index A1 (26 MINI commits) | Each SHA exists; time, Git identity, branch and outcome match the record | H |
| V2 | Commit classification A4 / L27 | Non-author classification of the 26 commits into design, implementation, review, execution | M |
| V3 | MINI-008 scorecard (2 SUPPORTED, 8 MIXED, P8 term opposite) | Against `9d2a5211` `TRX-001-MINI-008.md` | H |
| V4 | MINI-009 effect (0.18–0.23 min; 4/4 SUPPORTED) | Against `28c73138` `VERDICTS.md` | H |
| V5 | MINI-010 SOURCE-WEAK and MINI-011 SIGN-MISMATCH DOMINANT, 9/9 controls | Against `70cf092e`, `45cb8f82` `terminal.json` | H |
| V6 | Forward source bounds (+0.024, +0.010, +0.007) and "≈1 in 3" gate failure rate | Against MINI-011-E aggregate; the rate is an author estimate (MINI-011-R) and should be recomputed or removed | M |
| V7 | Code enforcement (L28) | Read the supervisor code at `a36005b2` and the MINI-011 entry point for cutoffs, gates and the preflight pin check | H |
| V8 | Preflight refusal (L14) | Against `trx001_mini011_e/preflight.log` | M |
| V9 | Checksums | Re-hash all files listed in `SHA256SUMS` for MINI-008–011 and BRIDGE C1/C2 | M |
| V10 | BRIDGE sequence (A2) | Commit times and contents; that `eb1c935a` equals the founder's upload byte for byte | M |
| V11 | Missing C1 HOLD return (L19) | **Done (R2):** filed at `db647ce1`; non-author assessment (Codex `2dd27d81`) cleared the narrow quarantine, with qualifications | closed |
| V12 | Self-verification refusal (L20) | Partly in conversation only. The founder should confirm the account or commit a record of it | M |
| V13 | Other-line outcomes (L32) | HFX-001, CCR-002-A, MARKET-012, DSM-001 verdicts at the cited commits; whether "most other lines" is accurate needs a portfolio tally | H |
| V14 | Branch protection (L31) | Repository settings, by an administrator | L |
| V15 | Board observations (L18) | Repeatable by the founder on the Command Center | L |
| V16 | Literature attributions (learn-then-test; Hoeffding; betting bounds, cited in the BRIDGE C2 adjudication) | DOI-level check if the note cites them directly | L |

At R1, none of these had been performed by anyone other than the author.

## Added at R2

| # | Item | Check | Priority |
|---|---|---|---|
| V17 | P8 values (L35) | Rem, baseline_shift and their difference against `45cb8f82` `trx001_mini011_e/run/terminal.json`; the P8 definition against MINI-010-P-C1 `194c1706` §7.1 | H |
| V18 | BRIDGE STOP facts (L36, L37) | The counterexample arithmetic and the eligibility algebra against Codex Stage 1 `70d9df69` and author assessment `a5616a62`; the timeline against commit times | M |

## Status at R3 (superseded)

There are 18 items: V1–V16 (R1) and V17–V18 (R2). "Non-author" means the Codex
role within this operation, not an outside party.

| Item | Status | Basis |
|---|---|---|
| V11 | Closed before R2, with qualifications | Non-author assessment `2dd27d81`; not reopened at `bb126e92` |
| V3, V4, V5, V13, V17 | Passed on R2 | `bb126e92` |
| V7 | Passed on R2 for the specified mechanisms only | `bb126e92`; static reading of two files |
| V1 | **Open in part** | `bb126e92` matched all 26 hashes, times and ancestry but could not read the raw author names. The author reads 15 `Claude` and 11 `Gosu_Thunder` with `git log -1 --format=%an <sha>`. That is not a non-author check |
| V18 | Counterexample passed. Eligibility passed only conditionally. Chronology failed as stated in R2 | `bb126e92`; L36–L38 rewritten at R3. **Delta check needed** |
| V2, V6, V8, V9, V10, V12, V14, V15, V16 | Open at recorded priority | — |

**Delta check requested for R3:** the rewritten L28, L36, L37 and L38; §5, §6.3,
§7.1–7.3 and §8.1–8.4; index tables A1-S and A2; and the 18-item count above.

## Status at R4

Basis: R2-V `bb126e92`, R3-V `9fa6772f` and PUB-V-C1 `4e70ccab`. "Checked" means by
the Codex role, a non-author participant with prior exposure, not an outside
party. "Limit" states what remains uncorroborated or unavailable. None of the
limits is recorded as completed.

| Item | Disposition at R4 | Limit that remains |
|---|---|---|
| V1 | Hashes, times and ancestry checked; index names match the author's table | Raw author names are read by the author only. Metadata does not authenticate a person or model |
| V2 | Checked: 26 of 26 agree | Indexed commits only; reviewer had prior exposure |
| V3, V4, V5, V13, V17 | Passed on R2 | As stated at `bb126e92` |
| V6 | Bounds checked; the rate is removed | Observed counts only |
| V7 | Passed for the specified mechanisms | Static reading of two files |
| V8 | Log checked: four digest discrepancies | Omission, timing and seed use are participant testimony |
| V9 | Four MINI-011 entries checked; 264 entries are an author count | No full non-author audit. 15 MINI-008 arrays unavailable. No raw array validated |
| V10 | Filing chronology checked | Equality of `eb1c935a` with the founder's upload: no record on file |
| V11 | Closed before R2, with qualifications | As stated at `2dd27d81` |
| V12 | What was filed is checked (`249ef2e7`, `95c54742`) | Dispatch wording, conduct and acceptance are participant testimony |
| V14 | Author's inspection of 21 December 2026 only | No administrator response on file; settings on 15–19 December unknown; permissions untested |
| V15 | Author's observation, attributed as such | Not repeated by anyone else |
| V16 | **Inapplicable:** the note cites none of these sources | Applies only if one is added |
| V18 | Counterexample passed; eligibility passed conditionally; revised chronology wording passed at `9fa6772f` | The eligibility result depends on the stated reading |

**Tally of the 18 items:** ten supported within bounds (V2–V7, V11, V13, V17,
V18); seven with open evidence limits (V1, V8, V9, V10, V12, V14, V15); one
inapplicable (V16).

**Final delta check requested for R4:** the entries in `R4_CHANGES.md`.
