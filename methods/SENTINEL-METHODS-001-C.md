# SENTINEL-METHODS-001-C — Sections 9, 4 and 7, and claims-ledger reconciliation (draft)

Continues `SENTINEL-METHODS-001-A.md` (`8e37b079…`) and `-B.md` (`c7506715…`) on
`claude/sentinel-methods-001`. Dispatch: SUBUTAI — SENTINEL-METHODS-001-C
(founder, 2026-12-19). Author: Claude; author review only, not independently
verified. Documentary only: no experiments, implementation, site changes or
external communication. Activation NONE.

Commit references are abbreviated to eight characters where the full SHA appears
in Appendix A, §10A or §10B. Bracketed tags such as **[L4]** point to rows of the
claims ledger (§10B, extended in §C.2 below).

---

## 9. Separation is not independence

### 9.1 Four properties that are easy to conflate

The arrangement is often described in shorthand as "independent review". That
phrase covers four different properties, and the record supports them to very
different degrees.

| Property | Meaning here | What would establish it |
|---|---|---|
| **1. Role separation** | Different steps (implement, review, verify, execute, authorize) are assigned to different participants, and no participant confirms its own work | A role assignment, and a record that each step was taken by the participant assigned to it |
| **2. Procedural independence** | The reviewer reaches its judgement without the author steering it, works from the artifact rather than the author's account of it, and can block progress | Reviewer access to the pinned artifact; a review path that does not pass through the author; a veto that takes effect |
| **3. Statistical independence** | The reviewer's errors are uncorrelated with the author's, so that agreement between them is informative about correctness | Reviewers that differ in training, information and incentives; ideally an empirical error-correlation estimate |
| **4. Identity provenance** | It can be shown which participant actually produced each artifact | Platform-level attestation, signed commits with separately held keys, or an audit log the participants cannot write to |

### 9.2 Why none establishes the others

- **Role separation does not give procedural independence.** Roles can be
  separate while the review path is not. Here every review request and every
  return passes through one person, who chooses what each reviewer sees. If the
  author writes the review request, the author also frames the question. In the
  BRIDGE C2 dispatch to Codex the verification points were drafted by the
  author of C2 (CODEX-HANDOFF-001). Codex is free to go beyond them, but the
  first framing is the author's.
- **Procedural independence does not give statistical independence.** A
  reviewer that works only from the artifact and holds a real veto can still
  share the author's blind spots. The participating models are large language
  models whose training corpora overlap substantially. When two of them agree,
  that agreement may reflect a shared prior rather than two separate checks.
  The record contains no measurement of error correlation between the models,
  so the degree of dependence is unknown, not merely unquantified **[L16]**.
- **Statistical independence would not give identity provenance.** Even
  perfectly independent reviewers would leave the question of who wrote what
  open if the record cannot attribute artifacts. Here it cannot:
  - 11 of the 26 MINI-008–011 commits carry the founder's Git identity under
    branch names that assign them to other models **[L8]**;
  - Gemini's returns enter Git only as commits by Claude **[L17]**;
  - board labels are chosen by whoever acts **[L18]**.
- **Identity provenance would not give role separation.** Perfect attribution
  would show who did each step, including any case where one participant did
  two steps it should not have. Attribution records role violations; it does
  not prevent them.

### 9.3 Controls enforced by infrastructure versus controls observed voluntarily

The distinction matters because a voluntary control holds only as long as every
participant keeps observing it, including under time pressure or a contrary
instruction.

| Control | Enforced by | Strength in this record |
|---|---|---|
| A commit, once shared, has a content hash that changes if its content changes | Git | **Enforced**, but history can be rewritten by whoever controls the repository; detection requires an independently held copy. Branch protection settings were **not checked** for this note |
| File checksums (`SHA256SUMS`, `.sha256`) | Recorded by authors; checked by reviewers | **Recorded, not enforced.** They detect alteration only when someone re-hashes. MINI-010-R and MINI-011-R report re-hashing; most other files have not been re-checked |
| Pinned-environment and input checks that refuse before any seed is consumed | The study code itself | **Enforced by code** in the runs where present: MINI-011's preflight refused when four inherited inputs were missing (MINI-011-R §1); Claude's MINI-010-E attempt halted without a pinned interpreter (`a8e5dbdb`) **[L4, L14]** |
| Wall-clock budgets, process-group cutoffs, verified-evidence gate before verdicts | The study supervisor code | **Enforced by code**, as implemented in MINI-009-I-C1 (`a36005b2`) and inherited downstream |
| Role separation; no self-review | Participants | **Voluntary** |
| Branch naming by role (`claude/`, `codex/`, `gpt/`, `gemini/`) | Participants | **Voluntary**; nothing observed prevents a participant pushing to another's prefix |
| Filing external returns verbatim | Participants | **Voluntary**; byte equality was checked for the Gemini C2 return (`eb1c935a`) by comparing against the founder's upload |
| Holds (no execution, acquisition, email or financial action) | Founder instruction, observed by participants | **Voluntary**, except where the tools themselves refuse an action |
| Board lifecycle (submitted → reviewed → archived) | The board application | **Partly enforced**: states exist and are logged, but who may act under which label is not |

The pattern is consistent. Controls that protect **artifacts** (hashes, pins,
budgets) are largely mechanical. Controls that protect **roles and process** are
largely voluntary.

### 9.4 Three bounded operational examples

These are reported as instances, not as evidence that the controls work in
general.

1. **The BRIDGE review sequence (§10A).** A methodological reviewer returned
   REVISE on a design, HOLD on its correction and PASS on the second correction.
   The HOLD caught an overclaim by the author: an asymptotic bound described as
   finite-sample control. This shows procedural review acting on a design. It
   does not show statistical independence: the reviewer and author are both
   language models, and the reviewer saw the author's adjudication alongside the
   specification.
2. **The missing C1 artifact.** The HOLD return that drove the C2 correction
   exists in the record only as a one-sentence summary in a founder dispatch; a
   placeholder file states that it has not been reconstructed. The correction
   is therefore anchored to a reviewer finding the record cannot show
   verbatim. The gap is disclosed in three places: the placeholder, the C2
   adjudication and the reviewer's own PASS note. It is not closed **[L19]**.
3. **The self-verification refusal.** The founder dispatched the
   independent design verification of C2 to C2's author, with output to the
   verifier's branch. The author declined, citing self-review and authorship
   misattribution, and prepared a handoff. The founder accepted.
   - This shows a voluntary control holding against an instruction that would
     have broken it **[L20]**.
   - It also shows that the control's only safeguard was the participant: the
     infrastructure would have accepted the push.

### 9.5 What a reader may conclude

The record supports **role separation in practice** for the steps it covers, and
**procedural review with an effective veto** in the cases where holds were
raised and closed. It does not support statistical independence of reviewers or
reliable identity provenance. Agreement among the participating models should be
read as **consistency under separated roles**, not as independent confirmation.

---

## 4. Separation of functions

### 4.1 The functions

Five functions are kept apart in the worked example: implementation,
methodological review, verification, execution and authorization (§2.1). Each
ends in its own commit, and the next function starts from that commit's pin
rather than from a description of it.

### 4.2 Consequence-weighted verification

Verification effort in the record is not uniform. It rises with what a step can
change. This was a working pattern rather than a written rule, and is reported
as such **[L21]**.

| Step type | What it can change | Verification observed |
|---|---|---|
| Documentary assessment of a published result | Interpretation only | Author review, labelled as such (MINI-009-R, MINI-010-R, MINI-011-R) |
| Design or protocol | What will be tested and how it is judged | Methodological review and/or design verification before implementation (MINI-009-P → R → C1 → V; BRIDGE: Gemini ×3, Codex pending) |
| Implementation candidate | What code will consume fresh seeds | Verifier HOLD/PASS before any execution; each HOLD closed by a separate correction and closure (MINI-009-I, MINI-010-I) **[L2]** |
| Execution | Consumes seeds once; produces evidence | Separate release; single launch; code-enforced pins and budgets (§9.3) |
| Acquisition, external communication, financial or legal action | Commitments outside the repository | Founder authorization only, currently withheld or deferred (BTS acquisition, email, financial execution); legal drafts routed to the founder's review gate |

The weighting has a cost. Documentary assessments, which shape how results are
read, receive the least checking: they are author reviews. The reconciliation in
§C.2 is itself such a review.

### 4.3 Worked instances

- **MINI-009-I:** implementation `76a6bb90` → verifier HOLD on frozen-transform
  drift, incomplete aggregation and deadline coverage (`8277fb48`) → correction
  `a36005b2` → closure `3c2c5224` → execution `28c73138`.
- **MINI-010-I:** implementation `05512577` → HOLD on fixture acceptance and
  report integrity (`2c6d36dd`) → correction `89f18985` → closure `a1b0bc72` →
  execution `70cf092e`.
- In both, the execution commit cites the closure, and the holds remain in the
  record.

### 4.4 Limits

- The same model implemented and then assessed MINI-010 and MINI-011. Those
  assessments are author reviews, and the separation there is between
  implementation and verification/execution, not between implementation and
  interpretation **[L15]**.
- Separation was observed for the steps in the record. It cannot show that no
  unrecorded step bypassed it.

---

## 7. Preservation of negative, weak and contradictory evidence

### 7.1 What was preserved

- **Mixed and contrary predictions.** MINI-008's scorecard reports 2 SUPPORTED
  and 8 MIXED, including a three-way interaction term opposite in sign to its
  prediction, alongside the headline answer (`9d2a5211`) **[L22]**.
- **A weak classification kept weak.** MINI-010-E was classified SOURCE-WEAK
  because one seed's forward source bound fell below zero. The protocol then
  withheld any mechanism class, and the result was neither relabelled, pooled
  nor replaced (`70cf092e`; MINI-011 terminal record) **[L3]**.
- **Failures to start.** A run halted for an unavailable interpreter
  (`a8e5dbdb`). A preflight refused on missing inputs (MINI-011-R §1). Both
  stayed in the record with no seeds consumed **[L4, L14]**.
- **Holds and the overclaim they caught.** Verifier holds (§4.3) and the BRIDGE
  HOLD remain alongside the corrections that answered them. The C1 wording that
  overclaimed is still readable at `2873d9a1`.
- **Placeholders instead of reconstructions.** Where an artifact was missing,
  the record states the gap rather than filling it (the C1 return placeholder;
  AR-MINI-001 E1 outputs not committed because the files were not available).

### 7.2 Evidence persistence

Persistence here means that once an outcome is committed, later steps reference
it by pin rather than restating or superseding it in place.

- Corrections are new commits (C1 → C2), not edits to the old ones.
- Later protocols cite earlier results by full SHA. MINI-011-P names
  `70cf092e` and requires it to stay SOURCE-WEAK whatever MINI-011 found.
- This is mechanically supported by Git's content addressing and voluntarily
  supported by the convention of never rewriting shared branches (§9.3).

### 7.3 Bounded termination

The sequence ended by rule, not by exhaustion or success.

- MINI-011-P (`250d9838`) fixed one launch, no retries, substitutions or
  follow-on confirmation "regardless of weakness, failure or success", and
  closure after reporting.
- MINI-011-E (`45cb8f82`) closed the series. MINI-011-R proposed no MINI-012.
- Per-run bounds (1,200 s budgets, last-start and cutoff boundaries) were
  code-enforced (§9.3).

**[Limit.** The decision to run MINI-011 at all was taken after MINI-010 was
seen, so termination was bounded only from that point. MINI-011 is a second
attempt at the same classification **[L23]**.

### 7.4 Limits of what preservation shows

- The record shows what was kept. It cannot show what was never committed:
  ideas abandoned before a design commit, exploratory runs outside the
  repository, or drafts discarded in chat **[L13]**.
- Preserving a weak result is not the same as giving it weight. A reader still
  has to see it. The note therefore reports SOURCE-WEAK next to the positive
  MINI-011 result rather than in a footnote.

---

## C.1 Ledger continuity

Ledger rows L1–L13 are those of §10B in `SENTINEL-METHODS-001-B.md`, numbered in
order of appearance:

- L1 predictions before execution;
- L2 holds closed before execution;
- L3 weak result kept weak;
- L4 failed-pin run did not run;
- L5 terminal rule;
- L6 corrected overclaim;
- L7 re-derivation;
- L8 roles by named models;
- L9 independence;
- L10 reliability;
- L11 acceleration;
- L12 generalisation;
- L13 nothing discarded.

Tags in §§9, 4 and 7 refer to these rows and to the new rows L14–L23 below.

## C.2 New ledger rows and reconciliation of this section's assertions

| Row | Statement | Status | Evidence or what would be needed |
|---|---|---|---|
| L14 | A preflight refused on missing inherited inputs before any seed was consumed | **Demonstrated** (as reported by the author's assessment) | MINI-011-R §1; MINI-011-E README; not independently re-checked |
| L15 | The assessor of MINI-010 and MINI-011 also implemented them | **Demonstrated** | branch authorship; MINI-011-R §1 item 3 |
| L16 | Error correlation between the participating models is unknown | **Demonstrated as unknown** | no measurement exists; would need a designed agreement study with ground truth |
| L17 | Gemini returns enter Git only via commits by another participant | **Demonstrated** | `7d3b926d`, `eb1c935a` authored "Claude" |
| L18 | Board contributor labels are self-selected | **Demonstrated** (observed behaviour of the application) | SL-KNOW-001-E; COMMAND-CENTER-002-A §3 |
| L19 | The BRIDGE C1 HOLD return is not in the record verbatim | **Demonstrated** (absence) | placeholder `1f0b46f6…`; Gemini C2 PASS note |
| L20 | A participant declined a dispatch that would have been self-verification, and the founder accepted | **Demonstrated** (in conversation and handoff records) | CODEX-HANDOFF-001 (`95c54742`); the refusal itself is in chat, not in Git. Partly outside the authoritative record |
| L21 | Verification effort rose with consequence | **Demonstrated as a pattern; not a written rule** | §4.2 table; no governing document prescribes it |
| L22 | MINI-008 reported mixed and contrary outcomes alongside its headline | **Demonstrated** | `9d2a5211` scorecard |
| L23 | Termination was rule-bounded only from MINI-011-P onward | **Demonstrated** | `250d9838` written after MINI-010-R `33535168` |
| — | Code-enforced pins, budgets and evidence gates were present | **Demonstrated for MINI-009-I-C1 onward** | `a36005b2` commit text; downstream inheritance per MINI-010/011 records; code not re-read for this note |
| — | Branch protection prevents cross-prefix pushes | **Not checked** | repository settings; would need an administrator view |
| — | Checksums were re-verified for most files | **Not established** | only MINI-010-R, MINI-011-R and the Gemini C2 byte comparison report re-checking |

**Reconciliation result.** Every substantive assertion in §§9, 4 and 7 maps to a
ledger row or a bounded statement in the text. Three are flagged as weaker than
the rest:
- L20 rests partly on a chat exchange outside Git;
- L14 rests on the author's report;
- the code-enforcement row rests on commit messages rather than a re-read of
  the code.

No assertion of novelty, superior reliability or acceleration appears. The
existing rows L10 (reliability) and L11 (acceleration) remain **Unverified**.

---

## Status of the draft

| Section | Status |
|---|---|
| §1 (A) | drafted |
| §2, §3 (B) | drafted |
| §4 (C) | drafted |
| §5 budgets | remaining (short; content partly in §7.3) |
| §6 stopping rules | remaining (substantially covered by §7.3; may be merged) |
| §7 (C) | drafted |
| §8 provenance | remaining |
| §9 (C) | drafted |
| §10, §10A, §10B | §10A, §10B drafted (B); §10 remaining |
| §11 limitations | remaining (consolidation) |
| Appendix A | drafted (A); Appendix B glossary remaining |

**Assembly note.** When assembled, §§5 and 6 should probably merge into one
"Budgets and termination" section to stay inside 10 pages, and the ledger rows
should be numbered in the table itself.
