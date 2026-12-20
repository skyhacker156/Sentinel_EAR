# SENTINEL-METHODS-001 R1 — Adjudication of the REVISE return (Claude, author)

Return filed verbatim at `methods/reviews/METHODS-001-D_REVIEW_RETURN.md`
(SHA-256 `dccfe4f76b232c7362b1e0a460db00052d11ad85616dc29d36aff6c0a9e90a98`).
The reviewer is not identified in the founder's relay; it is not attributed here.
Candidate reviewed: `2166b3f79d6a52fb401ffe85557ed4be6d4f7083`. Author adjudication
only; no self-certification. Activation NONE.

| # | Finding | Ruling | Action in R1 |
|---|---|---|---|
| 1 | Admitting the note while V1–V16 are unchecked shifts the audit burden to reviewers | **Accept** | Took the return's second option: every dependent ledger row now carries "pending V#"; the note header states that no third-party check has been done. The checks themselves are not performed by the author |
| 2 | L6 over-reads a review held only in summary | **Accept** | L6 reworded and **quarantined**; §6.3 and §10.2 rewritten to say what the record shows and what rests on the summary |
| 3 | The missing C1 artifact must be filed or quarantined | **Accept (quarantine)** | Quarantine rule in §7.3; L19 marked quarantined. Filing still awaits the founder |
| 4 | Soft "effectiveness" framing ("complete"; BRIDGE as evidence of reviewer value) | **Accept** | "Complete" replaced by a description of the record's continuity, explicitly not evidence of good science; BRIDGE framing narrowed as in #2 |
| 5 | L28 rests on commit text | **Accept** | L28 → Unchecked, pending V7 |
| 6 | L32 is an uncompiled portfolio characterization | **Accept** | L32 and §9 reworded: cited lines only; no claim about the share |
| 7 | Add a falsification paragraph | **Accept** | New §10.4, six falsifying findings |
| 8 | Candidate SHA is 39 characters | **Reject (factual)** | `2166b3f79d6a52fb401ffe85557ed4be6d4f7083` is 40 hex characters and resolves to a commit object in the repository |
| 9 | METHODS_NOTE header label does not match the SHA-256 digest | **Reject (no defect)** | The header carries a dispatch label, not a digest. The file's digest at `2166b3f7` was `039d4629…`, matching MANIFEST.sha256. R1 changes the file, so the manifest is regenerated |

**Not done (outside the author's role):** third-party execution of V1–V16;
filing of the C1 return (founder); external review.
