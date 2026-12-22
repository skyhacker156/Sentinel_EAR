# SENTINEL-METHODS-001 R3 — Change ledger (R2 to R3)

- **Base:** R2 `dfb41d738aafde823e54aef6597f53e99c391ec0`, preserved in history.
- **Basis:** SENTINEL-METHODS-001-R2-V, verdict REVISE, `bb126e92ae66ac30bee058b5ffaa52379a13bafa` (branch `codex/methods-r2-v`).
- **Dispatch:** SUBUTAI — SENTINEL-METHODS-001-R3, 21 December 2026.
- **Exact text:** `R2_TO_R3.diff` holds every changed line in the four revised files. The table below explains it.
- Author revision, not self-certified. No experiments, simulation or literature work. Activation NONE.

**F1–F4** are the reviewer's material findings. **D1–D5** are the dispatch requirements.

## METHODS_NOTE.md

| # | Place | R2 said | R3 says | Basis |
|---|---|---|---|---|
| 1 | Status block | 16 checks, none by a third party | 18 checks; V11 closed earlier; eight examined on R2, with results; nine open; none by an outside party | F3, D3 |
| 2 | Abstract | Artifact controls "largely mechanical" | Some had mechanical support, confirmed only where inspected | F4, D4 |
| 3 | §1.2 | False proposition and empty population, "late, at the fifth review round" | False certification claim by counterexample; eligibility underspecified and empty under one reading; four named revisions | F1, F2, D1, D2 |
| 4 | §3.3 | Timestamps as trustworthy as the host | Timestamps are set by the committing client | F3, D3 |
| 5 | §4.1 table | "single launch; code-enforced pins and budgets" | Release for one launch; pin checks and computation cutoffs in the code inspected | F4, D4 |
| 6 | §5 | Bounds "enforced by the study code … from `a36005b2` onward" | Bounds as specified; mechanisms found in two files; three things not established (total wall time, global single launch, other files or past runs) | F4, D4 |
| 7 | §6.3 table, C1 | C1 corrections at `2873d9a1` | C1 corrections at `6f186671`; `2873d9a1` adds the field check | F2, D2 |
| 8 | §6.3 table, C2-V and C3.1-V | Checksum commits given as the reviews; eligibility "vacuous as defined" | Report and checksum commits separated; terms undefined, conditional example | F1, F2, D1, D2 |
| 9 | §6.3 note on times | Commit time is filing time | Adds that some commits are snapshot anchors | F2, D2 |
| 10 | §6.3 "What the sequence shows" | "independent verifier"; population "empty as defined" | "non-author reviewer (Codex role)"; new separate bullet on conditional eligibility; "later stopped on foundational grounds" | F1, F4, D1, D5 |
| 11 | §6.3 late-detection passage | Both defects present from the start; four rounds each correct; four contributing causes | Inherited inputs, later design text, first diagnosis found, filing and later interpretation separated; no reason offered; "fifth" attributed to the closeout and not relied on | F2, D2 |
| 12 | §6.3 "What it does not show" | "catching foundational errors, but late" | One review identified them after several revisions | F2, D2 |
| 13 | §7.1 | Record establishes when a commit was filed; each return "sits on its own branch" | Names and times are client-supplied; returns are reachable from role-named branches; the re-derivation was not checked at R2-V | F3, D3 |
| 14 | §7.2 | — | New bullet: reachability, author names and linked accounts do not show origin, identity or independence | F3, D3 |
| 15 | §7.3 | "independent assessment"; quarantine described as active | "non-author assessment"; quarantine status: lifted, narrowly | F3, F4, D3, D5 |
| 16 | §8.1 | Independence means uncorrelated errors, "so agreement is informative" | Zero correlation is insufficient; informative agreement also depends on accuracy | F4, D5 |
| 17 | §8.2 | No error correlation measured; "uncorrelated reviewers" | No estimate of error dependence; "reviewers with independent errors" | F4, D5 |
| 18 | §8.3 | "Enforced where implemented"; artifact controls "largely mechanical" | Names the two files and what is not shown; pattern marked as the author's reading | F4, D4 |
| 19 | §8.4 items 3 and 4 | "independent verification"; late detection | "a step reserved for a non-author"; problems recorded after several revisions, reason unknown | F2, F4, D2, D5 |
| 20 | §9 | Tally pending V13 | Four cited verdicts checked by a non-author; tally still not compiled | F3, D3 |
| 21 | §10.2 | "refused to start"; "detected late, at the fifth review round" | "did not start"; stopped after four named revisions | F2, F4, D2, D4 |
| 22 | §10.3, §10.4 | Measured error correlation; V7 still to be done | Joint error rates or error dependence; V7 read the mechanisms but did not test them | F4, D4, D5 |
| 23 | §11 items 2, 3, 4, 10, 12 | Correlated reviewers; only artifact controls mechanical; three items missing; late detection; index unchecked | Unmeasured dependence; mechanical support for some; two items missing or outside Git; no timing reason; index checked in part | F2, F3, F4, D2–D5 |

## Supporting files

| # | File | Change | Basis |
|---|---|---|---|
| 24 | CLAIMS_LEDGER | Checking rule and status wording updated to the `bb126e92` results; L15 marked as the assessor's own statement; L24 marked as author interpretation | F3, D3 |
| 25 | CLAIMS_LEDGER | L9 and L16 use error dependence, not correlation | F4, D5 |
| 26 | CLAIMS_LEDGER | L28 limited to two inspected files, with line references | F4, D4 |
| 27 | CLAIMS_LEDGER | L36 split: the counterexample stays in L36; conditional eligibility moves to new row **L38**; L37 rewritten without ordinal, causes or first discovery | F1, F2, D1, D2 |
| 28 | EVIDENCE_INDEX A1 | Limits of names, times and branches stated; `33535168` and `cc2ceeb3` described by what those commits change, with first filings | F3, D3 |
| 29 | EVIDENCE_INDEX A1-S | **New:** direct source file for all 26 outcome labels, marked stated or interpretation | F3, D3 |
| 30 | EVIDENCE_INDEX A.1 | Item 2 corrected: two implementations and one design drew a HOLD, and MINI-011-I passed first time; "independent" becomes "non-author" | F3, F4, D3, D5 |
| 31 | EVIDENCE_INDEX A2 | Rebuilt with first filings separated from checksums, additions and snapshots. The R2 table still listed the C1 return as missing and the Codex review as pending | F2, D2 |
| 32 | EVIDENCE_INDEX A6 | **New:** references added at R3 | Consistency |
| 33 | VERIFICATION_REQUIREMENTS | Status table for all 18 items; V1 open in part; V18 split; delta checks requested | F3, D3 |

## Found while checking sources, within the same findings
The reviewer did not itemize these. Each is an inaccurate statement of the kind
the findings describe:
- the stale quarantine sentence in §7.3 and the count of three missing items in §11 (item 15, item 23);
- host-trusted timestamps in §3.3 (item 4);
- "each implementation passed through a verifier HOLD" (item 30).

## Unchanged
- §10.1 (all scientific numbers and limits), §4.2–4.3 and Appendix B are byte-identical to R2.
- No numerical finding was altered in any file.
- L10 and L11 stay Unverified. No novelty, reliability, acceleration or generality claim was added.
- The BRIDGE STOP stands. Source records, including closeout `a469d7cb`, were not edited.
- AR-MINI is not discussed beyond the existing AR-MINI-001 reference. Its foundational STOP is preserved.
