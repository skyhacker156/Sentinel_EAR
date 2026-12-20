# Bounded Multi-Model Research: A Provenance-Controlled Framework for AI-Assisted Scientific Investigation

**Sentinel Labs — methods note, assembled draft (SENTINEL-METHODS-001-D)**
19 December 2026 · Author of the draft: Claude, at the direction of the founder.
**Status:** author draft, revision R1 (answers the REVISE return filed at
`methods/reviews/METHODS-001-D_REVIEW_RETURN.md`). Not independently verified;
not submitted anywhere. **None of the 16 factual checks in
`VERIFICATION_REQUIREMENTS.md` has been performed by a third party.** Ledger
rows that depend on them are marked "pending third-party check".
Claims are tied to the claims ledger (`CLAIMS_LEDGER.md`, rows cited as [Ln]);
commits are cited by their first eight characters, with full SHAs in
`EVIDENCE_INDEX.md`.

---

## Abstract

This note describes how a one-person research operation used several large
language models, a founder who authorizes and relays every step, and a Git
repository to run bounded synthetic experiments. It sets out the controls the
operation relied on:
- preregistration and frozen definitions;
- separated roles;
- finite budgets and stopping rules;
- preservation of adverse evidence;
- Git-based provenance.

It shows these controls in one complete four-study sequence (MINI-008 to
MINI-011) and in one design-review sequence (BRIDGE-001-B). It then states their
limits. Controls that protect artifacts were largely mechanical; controls that
protect roles were voluntary. Reviewers were separated but not shown to be
independent. Attribution of work to particular models cannot be established from
the record. The scientific finding of the worked example is a known phenomenon in
one synthetic generator. The note makes no claim of novelty, superior
reliability or research acceleration, because no comparative evidence exists.

---

## 1. Introduction and scope

### 1.1 What is described

**Participants.** The founder authorizes work and holds every decision that
commits resources. One model drafts dispatches. Other models implement code,
review designs, verify implementations and execute frozen code.

**The record.** Every substantive step ends as a commit on its own branch. The
repository, not any chat transcript or dashboard, is the record. The note
reports practice as it appears in that record. It does not propose the
arrangement as a standard or compare it with other ways of working.

### 1.2 The worked examples

The **primary example** is the MINI-008 to MINI-011 sequence of the TRX-001 line,
committed between 01:05 and 23:53 (UTC−5) on 15 December 2026. All four studies
used one synthetic generator in which an adaptive observer learns from delayed
feedback while the environment switches between two states at irregular
intervals ("persistence").

- **MINI-008**, exploratory, asked whether persistence moves the boundary
  between helpful and harmful adaptation.
  - Ten directional predictions were committed before execution (`d840e920`).
  - The run (`9d2a5211`) supported two and gave mixed results for eight. Within
    one of the mixed predictions, an interaction term came out opposite in sign.
  - It also surfaced an unplanned observation: at intermediate persistence the
    raw observer signal was inverted, yet the fitted model still helped.
- **MINI-009** tested that observation prospectively by freezing a pipeline
  trained at one persistence and scoring it at another.
  - All four predictions were SUPPORTED (`28c73138`).
  - Transfer to the most persistent world raised error by 0.18–0.23 minutes
    across three seeds. This is inside the preregistered practical-equivalence
    margin of ±0.5 minutes.
- **MINI-010** tried to decompose that cost into mechanisms. A preregistered
  source gate failed in one seed, so the protocol withheld any mechanism class.
  The result was recorded as SOURCE-WEAK and left unchanged (`70cf092e`).
- **MINI-011**, chosen after MINI-010 had been seen, repeated the classification
  once on fresh seeds under a terminal rule fixed in advance.
  - It met its single target, SIGN-MISMATCH DOMINANT, with all nine controls
    passing (`45cb8f82`).
  - The series then closed.

The final assessment describes the result as a replicated instance of concept
shift, a known phenomenon, shown in one synthetic generator (`cc2ceeb3`) [L24].

The **secondary example** is the design review of BRIDGE-001-B on 19 December
2026 (§6.3). It has no execution, and its key review return is quarantined
because it is not in the record verbatim (§7.3).

### 1.3 What the note does not claim

- **No novelty.** Preregistration, separation of duties, version-controlled
  provenance and stopping rules are established practices.
- **No superior reliability** [L10] and **no acceleration** [L11]. There is no
  comparison with conventional practice, no external replication and no second
  implementation. The MINI sequence took about 23 hours, but that figure has no
  baseline.
- **No independence beyond what the record shows** [L8, L9]; see §8.
- **No general validity of the example's finding** [L12].

### 1.4 Prospective and retrospective

A **prospective decision** is fixed in a commit before the observations it
governs: a prediction, verdict rule, budget or stopping rule.

A **retrospective interpretation** is formed after results are seen: an
explanation, a quantity estimated from test labels, or the choice of the next
study.

Only prospective decisions carry the weight of preregistration. In this record,
every study after MINI-008 was chosen retrospectively, even though its internal
rules were fixed prospectively [L25].

---

## 2. The working arrangement

| Participant | Role | May | May not |
|---|---|---|---|
| Founder | Authorizer and relay | Issue dispatches; approve execution, acquisition, holds and closures; relay text | — |
| Orchestrating model (GPT) | Drafts dispatches, some protocols | Propose work and frozen rules | Execute or verify |
| Implementing model (Claude) | Designs, implements, assesses | Write designs, code and documentary assessments | Verify its own work |
| Verifying model (Codex) | Verifies; performs pinned executions | Return HOLD/PASS; run frozen code once under release | Change the design under review |
| Methodological reviewer (Gemini) | Reviews designs and statistical claims | Return REVISE/HOLD/PASS | Write to the repository: its returns are filed by others |

**Coordination.** All models operate under one account. None communicates
directly with another: every dispatch and return passes through the founder.

**Two records.** The operation keeps two records with a written precedence
(governance record SL-KNOW-001-E, `f2b10654`):
- **Git** is authoritative for research and evidence;
- **a private assignment board** is authoritative for the review queue and
  decisions.

Other dashboard pages are informational. This precedence was adopted after
several status surfaces drifted apart in a single day. It was a correction, not
part of the original design [L26].

---

## 3. Preregistration and frozen definitions

### 3.1 What is frozen

Three layers were committed before the observations they govern [L1].

1. **Questions and predictions.** For example, MINI-008's predictions
   (`d840e920`) precede its run (`9d2a5211`).
2. **Decision rules**, written as conditions on interval endpoints. For example,
   SUPPORTED requires all three seed lower bounds above zero, and any upper bound
   below zero gives NOT SUPPORTED. This lets a verdict be re-derived
   mechanically; the assessments of MINI-010 and MINI-011 did so for every
   verdict [L7].
3. **Computational definitions:**
   - pinned interpreter and packages;
   - fitting separated from applying, with fitted transforms serialized, hashed
     and reloaded;
   - fresh seed namespaces bound by digest to the consuming code;
   - a launch record binding entry point, report, configuration and protocol
     digests (MINI-011-E).

### 3.2 Amendments

Designs changed after review only by dated, separate commits citing the review.
MINI-009's design (`39aed15b`) drew a narrow HOLD (`06331a95`) because a leak in
the frozen transform would have been undetectable. The amendment (`51c8c48e`)
froze the transforms and added a leakage challenge, and a targeted check
(`20e9ba1a`) passed it. No design changed after its execution.

### 3.3 Limits

**Internal preregistration.** It is a commit in a repository the operation
controls, not a public registry. Its timestamps are as trustworthy as the
repository host, and whoever controls the repository can rewrite history.

**It governs the inside of a study, not the choice of study.** It does not
protect against a well-specified test of a poorly chosen question.

---

## 4. Separation of functions and consequence-weighted verification

### 4.1 The pattern

Five functions were kept apart: implementation, methodological review,
verification, execution and authorization. Each ends in its own commit, and the
next function starts from that pin.

Verification effort rose with what a step could change. This was a working
pattern, not a written rule [L21].

| Step | Can change | Verification observed |
|---|---|---|
| Documentary assessment | Interpretation | Author review, labelled as such |
| Design or protocol | What is tested and how it is judged | Methodological review and/or design verification before implementation |
| Implementation | What code consumes fresh seeds | Verifier HOLD/PASS before execution [L2] |
| Execution | Consumes seeds once | Separate release; single launch; code-enforced pins and budgets (§5) |
| Acquisition, communication, financial or legal action | Commitments outside the repository | Founder authorization only; currently withheld or deferred |

### 4.2 Instances

- **MINI-009-I:** implementation `76a6bb90` → verifier HOLD on frozen-transform
  drift, incomplete aggregation and deadline coverage (`8277fb48`) → correction
  `a36005b2` → closure `3c2c5224` → execution `28c73138`.
- **MINI-010-I:** implementation `05512577` → HOLD on fixture acceptance and
  report integrity (`2c6d36dd`) → correction `89f18985` → closure `a1b0bc72` →
  execution `70cf092e`.

### 4.3 Overhead and its cost

**Commit count.** Of the 26 commits in the MINI sequence:
- 6 are designs or protocols;
- 5 are implementations or corrections;
- 10 are reviews, verifications or assessments;
- 5 are executions, one of which halted before starting [L27].

MINI-008, with no external review, took 2 commits. MINI-009 took 9. The record
holds commit timestamps, not effort, so overhead can be counted in steps but not
in hours.

**What gets least checking.** Documentary assessments, which shape how results
are read, received only author review. The same model implemented and assessed
MINI-010 and MINI-011 [L15].

---

## 5. Budgets, stopping rules and bounded termination

**Per-run bounds.** Each execution had:
- a fixed wall-clock budget (1,200 s);
- a single authorized launch;
- one solver thread;
- last-start and cutoff boundaries;
- coverage reduced in advance where the budget required it (MINI-008).

These bounds were enforced by the study code: supervisors with process-group
cutoffs and a verified-evidence gate before verdicts, from `a36005b2` onward
[L28].

**Runs that refused to start.** A run whose pinned interpreter was unavailable
did not start (`a8e5dbdb`) [L4]. A later preflight refused on four missing
inherited inputs (MINI-011-R §1) [L14]. Neither consumed seeds.

**Stopping rules inside studies.** These withheld interpretation when gates
failed. MINI-010's failed source gate left no mechanism class [L3].

**Sequence termination** was rule-bound:
- MINI-011's protocol (`250d9838`) fixed one launch, with no retries,
  substitutions or follow-on confirmation whatever the outcome, and closure
  after reporting [L5];
- MINI-011-E closed the series.

**Limits:**
- Termination was bounded only from the point that rule was written, after
  MINI-010 had been seen. MINI-011 is a second attempt at the same
  classification, and its thinnest gate (forward source lower bounds of +0.024,
  +0.010 and +0.007 minutes) fails in some seed in about one run in three on the
  MINI-009 to MINI-011 record (MINI-011-R §1) [L23].
- Budgets bound cost and forking paths. They do not make three seeds an
  adequate sample.

---

## 6. Preservation of negative, weak and contradictory evidence

### 6.1 What was kept

- **Mixed and contrary outcomes:** MINI-008's two supported and eight mixed
  predictions, including the sign reversal, are reported beside its headline
  answer [L22].
- **A weak result kept weak:** SOURCE-WEAK for MINI-010 was neither relabelled,
  pooled nor replaced. MINI-011's protocol names it and requires it to stay so
  [L3].
- **Failures to start, holds, and the overclaims those holds caught**, kept
  beside their corrections.
- **Placeholders, not reconstructions**, where artifacts were missing (§7.3).

### 6.2 Persistence

Corrections are new commits, not edits. Later steps cite earlier ones by full
SHA. Git's content addressing supports this mechanically; the convention of
never rewriting shared branches supports it voluntarily.

### 6.3 Secondary example: the BRIDGE-001-B review sequence

| Time (19 Dec) | Step | Commit | Outcome |
|---|---|---|---|
| 18:21 | Scoping | `98829cc9` | question framed |
| 18:34 | Literature review and design | `de5b2ead` | narrow distinction survives prior art |
| 18:37 | Gemini review, filed by Claude | `7d3b926d` | REVISE: control target mismatched with endpoint |
| 18:40 | Corrections C1-1 to C1-7 | `2873d9a1` | all findings accepted |
| — | Gemini review of C1 | **not in the record verbatim** | HOLD: the confidence bound gave asymptotic, not finite-sample, control as claimed [L19] |
| 20:02 | Correction C2 | `f367c7b3` | claim withdrawn; finite-sample control assessed impractical (≈150 to ≈15,000 days needed against ≈30 available); asymptotic test adopted and labelled |
| 20:05 | Gemini review of C2, filed by Claude | `eb1c935a` | PASS; serial dependence between days noted as a disclosed boundary condition |
| — | Independent design verification | **pending** | the dispatch went first to C2's author, who declined (§8.4) |

The times are commit times: they record when a step was filed, not when the
review was written.

**What the sequence shows, and how far.**
- The C1 wording that overstated the guarantee is in the record (`2873d9a1`), and
  so is the C2 correction that withdrew it.
- The review finding that prompted the correction is **not** in the record
  verbatim. Its content is known only from a one-sentence dispatch summary and
  the author's adjudication. The claim that "a reviewer caught the overclaim"
  therefore rests on a quarantined artifact [L6, L19].
- The PASS that followed reviewed an unexecuted specification. It shows only
  that the corrected text was judged acceptable.

**What it does not show.** There was no execution, so it says nothing about the
method producing a correct empirical result. A design that passes review can
still be INCONCLUSIVE in execution, and the C2 adjudication expects low power.

### 6.4 Limits

**Absence.** The record shows what was kept. It cannot show ideas abandoned
before a design commit, runs outside the repository, or drafts discarded in chat
[L13].

**Weight.** Keeping a weak result is not the same as giving it weight. This
note therefore reports SOURCE-WEAK beside the positive MINI-011 result.

---

## 7. Provenance, persistence and attribution

### 7.1 What the record establishes

For each commit, the record establishes its content, its parent and when it was
filed:
- each return sits on its own branch with a full SHA;
- files carry checksums (`SHA256SUMS`, `.sha256`);
- executions carry environment records, ledgers and launch bindings.

Every verdict in MINI-010 and MINI-011 was re-derived from published aggregates,
but only by the author [L7].

### 7.2 What it does not establish

- **Who produced a commit.**
  - 11 of the 26 MINI commits carry the founder's Git identity under branch
    names that assign them to other models [L8].
  - Gemini's returns enter Git only as Claude's commits [L17].
  - Board labels are chosen by whoever acts [L18].
  - Model attribution rests on branch convention and dispatch text.
- **That checksums were checked.** Checksums detect alteration only when someone
  re-hashes. Re-hashing is reported for MINI-010-R, MINI-011-R and the Gemini C2
  return, and not for most other files [L29].
- **Reproduction by a second implementation.** There is none. Raw world arrays
  are not committed for every run.

### 7.3 Missing evidence

Three gaps are known and disclosed, not filled. Nothing in this note relies on
the content of a missing artifact beyond what is marked **quarantined**:
- the verbatim Gemini C1 return (§6.3) [L19];
- the AR-MINI-001 E1 outputs, which exist only on the founder's machine;
- the self-verification refusal (§8.4), which is recorded in conversation and in
  a handoff document but not as a commit [L20].

Any conclusion resting on these should be re-checked when they are filed.
**Quarantine:** statements that depend on the C1 return (L6 and §6.3) are
labelled as resting on a summary. They do not support any other row.

---

## 8. Separation is not independence

### 8.1 Four properties

| Property | Meaning | What would establish it |
|---|---|---|
| **Role separation** | Different participants take different steps; none confirms its own work | Role assignments, and a record that each step was taken by its assignee |
| **Procedural independence** | The reviewer judges from the artifact, not the author's account; the review path bypasses the author; the reviewer's veto takes effect | Pinned-artifact access, an author-free review path, holds that block |
| **Statistical independence** | Reviewer errors are uncorrelated with author errors, so agreement is informative | Reviewers differing in training, information and incentives; a measured error correlation |
| **Identity provenance** | It can be shown who produced each artifact | Platform attestation, separately keyed signatures, or an audit log participants cannot write |

### 8.2 Why none implies the others

- **Role separation does not give procedural independence.**
  - Every request and return passes through one person, who chooses what each
    reviewer sees.
  - When the author drafts the review request, the author frames the question.
    The C2 verification points were drafted by C2's author.
  - Founder coordination is therefore both the integrity path and a
    **bottleneck**: one person's attention bounds throughput, and one person's
    relay errors would propagate unseen [L30].
- **Procedural independence does not give statistical independence.** The
  models' training corpora overlap. Agreement between them may reflect a shared
  prior, not two checks. No error correlation has been measured, so the
  dependence is unknown, not merely unquantified [L16].
- **Statistical independence would not give provenance.** Uncorrelated
  reviewers whose work cannot be attributed still leave "who did what" open.
- **Provenance would not give role separation.** Attribution records a violation
  but does not prevent it.

### 8.3 Enforced and voluntary controls

| Control | Enforced by | Strength |
|---|---|---|
| Content hash of shared commits | Git | Enforced. History rewrite by the repository owner is detectable only against an independent copy. Branch protection **not checked** [L31] |
| File checksums | Authors record; reviewers check | Recorded, not enforced (§7.2) |
| Pins, input preflight, budgets, evidence gates | Study code | Enforced where implemented [L28] |
| Role separation; no self-review | Participants | Voluntary |
| Role-named branches | Participants | Voluntary; nothing observed prevents cross-prefix pushes |
| Verbatim filing of returns | Participants | Voluntary; byte equality checked for the Gemini C2 return |
| Holds on execution, acquisition, email and financial action | Founder; participants | Voluntary, except where a tool itself refuses |
| Board lifecycle states | Application | Partly enforced: states logged; actor labels not |

**Pattern.** Controls that protect **artifacts** are largely mechanical.
Controls that protect **roles and process** are largely voluntary.

### 8.4 Bounded examples

1. **BRIDGE review (§6.3).** Procedural review with an effective veto acted on a
   design. It does not show statistical independence: author and reviewer are
   both language models, and the reviewer saw the author's adjudication beside
   the specification.
2. **The missing C1 artifact.** The correction rests on a finding that the
   record shows only as a one-sentence summary in a dispatch. The gap is
   disclosed in three places and is not closed [L19].
3. **The self-verification refusal.** The founder dispatched the independent
   verification of C2 to its author, with output to the verifier's branch.
   - The author declined, citing self-review and misattribution; the founder
     accepted.
   - A voluntary control held against a contrary instruction, and the
     participant was its only safeguard: nothing in the infrastructure would
     have refused the push [L20].

### 8.5 What a reader may conclude

The record supports **role separation in practice** for the steps it covers, and
**procedural review with an effective veto** where holds were raised and closed.

It does not support statistical independence of reviewers or reliable identity
provenance. Agreement among the participating models should be read as
**consistency under separated roles**, not as independent confirmation.

---

## 9. Selection across research directions

**The example was selected.** MINI-008 to MINI-011 was chosen as the worked
example because its record runs without a break from preregistration to a
declared closure. That is a property of the record, not evidence of good
science. The operation ran other lines in the same period, and
the ones cited here ended without a positive finding. No full portfolio tally
has been compiled (V13), so no claim is made about the share. In the record:
- HFX-001 economic STOP (cited at `723bbf01`);
- CCR-002-A STOP (`6c8da5a0`);
- MARKET-012 INCONCLUSIVE (`3ce8d3c1`);
- DSM-001 STOP (`7c7f1ef5`);
- several lines parked [L32].

**Effect on the reader.** A methods note built on the most complete and most
positive sequence will make the process look more productive than the portfolio
was.

**Effect on the findings.** Directions were rotated by founder decision after
results were seen. Across the portfolio, the choice of which questions to pursue
was retrospective. Preregistration inside each study does not correct selection
across studies.

---

## 10. What the worked examples do and do not show

### 10.1 Scientific content

A replicated instance of concept shift (a pipeline trained under one persistence
regime transfers with a reversed relationship to another) in one synthetic
generator, one fold and three paired seeds per study, with within-world
bootstrap only. It is a known phenomenon. The transfer cost is inside the
practical-equivalence margin. Nothing here bears on real data or any applied
domain [L12, L24].

### 10.2 Method content, as demonstrated behaviour

The process:
- committed predictions before executions [L1];
- caught implementation defects before seeds were consumed [L2];
- refused to start runs that could not meet their pins [L4, L14];
- withheld a weak classification and kept it weak [L3];
- closed a sequence by rule [L5];
- withdrew a statistical claim the author had overstated, after a review
  finding that the record holds only in summary [L6, quarantined pending L19].

### 10.3 What would be needed for stronger claims

| Claim | Missing evidence |
|---|---|
| More reliable than conventional practice | A controlled comparison on matched questions, with outcome checks against ground truth |
| Faster | Matched timing against a conventional workflow, including verification overhead |
| Independent review | Outside reviewers with separate incentives; a measured inter-model error correlation |
| Attributable roles | Signed commits with separately held keys, or platform attestation |
| General finding | External replication, a second implementation, other generators, real data |

---

### 10.4 What would falsify this note's governance diagnosis

The note's diagnosis has three parts:
- artifact controls were mechanical, and role and process controls were
  voluntary;
- reviewers were separated but not shown to be independent;
- model attribution cannot be established from the record.

The diagnosis would be wrong, in whole or in part, if any of the following
were found.

1. **Role prefixes or identities were mechanically enforced.** Branch
   protection or required signed commits that restrict each `codex/`, `claude/`,
   `gpt/` or `gemini/` prefix to a distinct key (V14).
2. **Attribution exists after all.** Platform logs or signatures attribute the
   founder-identity commits to specific models (L8).
3. **Reviewer errors are not correlated.** A designed agreement study with
   ground truth shows the participating models' errors to be approximately
   uncorrelated, which would weaken L16 and §8.2.
4. **The code did not enforce what the commits say.** A reading of the
   supervisor and entry-point code (V7) shows pins, budgets or gates were not
   enforced, which would weaken the "artifact controls were mechanical" half.
5. **The record itself is wrong.** A third-party check of the evidence index or
   headline numbers (V1, V3–V5) finds errors.
6. **Selection was not as described.** A full portfolio tally (V13) shows most
   lines in the period produced positive findings, which would overturn §9.

## 11. Limitations

1. **Single coordinator.** All coordination passes through the founder. This
   bounds throughput, frames reviews and is an unmonitored point of failure for
   relay fidelity [L30].
2. **Correlated reviewers.** Participating models may share blind spots. Their
   agreement is not independent confirmation [L9, L16].
3. **Voluntary role controls.** Role separation, no self-review, branch naming,
   verbatim filing and holds depend on participants observing them. Only
   artifact-level controls are mechanical [§8.3].
4. **Incomplete attribution and missing evidence.** Model authorship cannot be
   established from Git identity or board labels. Three known artifacts are
   missing or outside Git [L8, L17–L20].
5. **Selection.** Each study after MINI-008, and each research direction, was
   chosen after seeing results; the worked example is the most complete line
   [L25, L32].
6. **Verification overhead.** Review and verification steps outnumber
   executions by about two to one in the MINI sequence. Effort is unmeasured,
   and the least-checked documents are the interpretive ones [L27, L15].
7. **No comparative measurements.** No evidence supports superior reliability or
   acceleration [L10, L11].
8. **Narrow findings.** One synthetic generator, small seed counts, within-world
   resampling only. The finding is a known phenomenon [L12, L24].
9. **Internal preregistration.** Commit timestamps in a repository the operation
   controls, not a public registry (§3.3).
10. **Author-written note.** This note was drafted by a participant in the
    sequences it describes. It has not been read by an outside reviewer, and its
    evidence index has not been independently checked
    (`VERIFICATION_REQUIREMENTS.md`).

---

## Appendix B — Glossary

| Term | Meaning in this note |
|---|---|
| **SUPPORTED** | A prediction for which every seed's oriented 95% interval has a lower bound above zero |
| **NOT SUPPORTED** | Any seed's oriented interval has an upper bound below zero |
| **MIXED / UNRESOLVED** | Neither of the above, including intervals touching zero |
| **CONFIRMED / WEAK / UNCONFIRMED** (source pattern) | CONFIRMED: all seeds meet the source gate's interval and sign conditions. WEAK: point estimates agree in sign only. UNCONFIRMED: otherwise |
| **SOURCE-WEAK** | MINI-010 classification: a required source gate failed in a seed, so no mechanism class may be reported |
| **SIGN-MISMATCH DOMINANT** | MINI-010/011 mechanism class: reversing the learned response's sign recovers more of the transfer cost than removing it, with the other class conditions met |
| **PRACTICAL BENEFIT / DETERIORATION / EQUIVALENCE / INCONCLUSIVE** | Interval compared with a fixed practical margin (0.5 minutes primary): lower bound ≥ margin; upper bound ≤ −margin; interval inside ±margin; otherwise |
| **HOLD** | A reviewer or verifier finding that blocks the next step until a correction is committed and closed |
| **PASS** | A review or verification finding that clears the next step; not an authorization to execute or acquire |
| **REVISE** | A methodological review requiring corrections before further review |
| **STOP** | A founder decision ending a line of investigation |
| **INCONCLUSIVE** | A protocol outcome where the evidence permits no verdict |
| **Terminal rule** | A preregistered rule fixing the last run of a sequence and its closure, whatever the outcome |
| **Pin** | A full commit SHA identifying the exact artifact a step works from |
| **Prospective / retrospective** | Fixed before / formed after the observations concerned (§1.4) |
| **Activation NONE** | Standing instruction that no work is put into live or financial use |

Appendix A (evidence index) is the separate file `EVIDENCE_INDEX.md`.
