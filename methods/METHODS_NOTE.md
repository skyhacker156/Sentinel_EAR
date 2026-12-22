# Bounded Multi-Model Research: A Provenance-Controlled Framework for AI-Assisted Scientific Investigation

**Sentinel Labs — methods note, assembled draft (SENTINEL-METHODS-001-D)**
19 December 2026 · Author of the draft: Claude, at the direction of the founder.
**Status:** author draft, revision **R4** (the eight corrections required by the
publication review `4e70ccab`; R3 is preserved at `77390f5a`, and its delta was
passed at `9fa6772f`). Changes are listed in `R4_CHANGES.md`. Not submitted
anywhere.

**Checks.** `VERIFICATION_REQUIREMENTS.md` lists 18 factual checks: V1–V16 from
R1, and V17–V18 added at R2.
- **Ten are supported by a non-author check, within stated bounds:** V2–V7, V11,
  V13, V17 and V18.
- **Seven keep open evidence limits,** and the text is worded to match: V1, V8,
  V9, V10, V12, V14 and V15.
- **One does not apply:** V16. The note cites none of the sources it names.

"Non-author" means the Codex role, a participant in the operation with prior
exposure to this work. No outside party has checked anything. R4 had not been
checked when it was frozen.

**Kinds of evidence.** The note separates four:
- **checked record:** a filed artifact examined by a non-author participant;
- **author's reading:** a filed artifact examined only by the author;
- **participant testimony:** a statement by the author, an executor or the
  founder. Filing it shows that it was made, not that it is true;
- **unavailable:** nothing on file.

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
MINI-011) and in one design-review sequence (BRIDGE-001-B), which ended in a
design STOP. It then states their
limits. Some controls that protect artifacts had mechanical support, confirmed
here only for the mechanisms inspected; controls that protect roles were
voluntary. Reviewers were separated but not shown to be independent.
Attribution of work to particular models cannot be established from the record. The scientific finding of the worked example is a known phenomenon in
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
    passing (`45cb8f82`). This is the protocol's **operational**
    classification, obtained once, on a second attempt. It is not a causal
    attribution (§10.1) [L33].
  - The series then closed.

**What replicated.** The transfer harm replicated across nine fresh seeds
(MINI-009 to MINI-011; descriptive, not pooled). The mechanism classification
did not replicate: it was obtained once [L34].
- The final assessment describes the phenomenon as a known form of concept
  shift, shown in one synthetic generator (`cc2ceeb3`) [L24].
- The split of the harm between the learned response and baseline drift is
  unidentified. A preregistered exploratory consistency check (P8) failed in
  every seed [L35].

The **secondary example** is the design review of BRIDGE-001-B on 19 December
2026 (§6.3). It has no execution. After four named revisions (C1, C2, C3 and
C3.1) it ended in a **design STOP**. A counterexample showed that its central
certification claim was false [L36]. Its eligibility rule was also underspecified,
and admits no records under one simple reading of the undefined terms [L38].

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
controls, not a public registry. Commit timestamps are set by the committing
client, not certified by the repository host, and whoever controls the repository
can rewrite history.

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
| Execution | Consumes seeds once | Separate release for one launch; pin checks and computation cutoffs in the code inspected (§5) |
| Acquisition, communication, financial or legal action | Commitments outside the repository | Founder authorization only; currently withheld or deferred |

### 4.2 Instances

- **MINI-009-I:** implementation `76a6bb90` → verifier HOLD on frozen-transform
  drift, incomplete aggregation and deadline coverage (`8277fb48`) → correction
  `a36005b2` → closure `3c2c5224` → execution `28c73138`.
- **MINI-010-I:** implementation `05512577` → HOLD on fixture acceptance and
  report integrity (`2c6d36dd`) → correction `89f18985` → closure `a1b0bc72` →
  execution `70cf092e`.

### 4.3 Overhead and its cost

**Commit count.** Of the 26 *indexed* MINI commits:
- 6 are designs or protocols;
- 5 are implementations or corrections;
- 10 are reviews, verifications or assessments;
- 5 are executions, one of which halted before starting [L27].

A non-author classification agreed on all 26, with prior exposure to this table.
The tally describes selected records only. At least six more MINI commits were
filed that day and are not in it (`EVIDENCE_INDEX.md` A4).

In the index, MINI-008, with no external review, has 2 commits. MINI-009 has 10:
nine through execution, and one later assessment. The record holds commit
timestamps, not effort, so overhead can be counted in steps but not in hours.

**What gets least checking.** Documentary assessments, which shape how results
are read, received only author review. By the assessor's own statement, the same
participant implemented and assessed MINI-010 and MINI-011 [L15].

---

## 5. Budgets, stopping rules and bounded termination

**Per-run bounds, as specified.** The protocols and run records state:
- a declared budget of 1,200 s;
- authorization for a single launch;
- one solver thread;
- last-start and cutoff boundaries;
- coverage reduced in advance where the budget required it (MINI-008).

**Mechanisms found in code.** Two files have been read by a non-author (static
reading, `bb126e92`, V7) [L28]:
- **`mini009.py` at `a36005b2`.** The supervisor starts no further world run
  after 1,080 s, and kills the running process group once its poll finds 1,170 s
  elapsed. Verdicts are withheld unless all 12 records verify across three seeds.
- **`mini011.py` at `3f2cb4cd`.** The entry point checks the code digest, report
  digest, pins and limits before it claims a run directory. It refuses if that
  directory already exists.

**What this does not establish.**
- *Total wall time.* The cutoff applies to computation and is polled. The last
  30 s are reserved for writing the summary, and no mechanism found stops the
  supervisor itself at 1,200 s.
- *One launch globally.* The directory check is local. It cannot detect a launch
  from another copy or host.
- *Other files or past runs.* The MINI-008 and MINI-010 drivers were not part of
  this reading, and reading code does not show how a past run behaved.

**Runs that did not start.** The executor's record says that a run was not
started because its pinned interpreter was unavailable (`a8e5dbdb`) [L4]. A later
preflight refused. Its log (`45cb8f82`) names four inputs that differed from their
pinned digests: the plan and three fixture-parameter files. That they had been
omitted from the checkout, and that the refusal came before launch, is stated in
the execution README [L14]. That no seed was consumed in either case is
participant testimony. The log does not show it.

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
  classification. Its thinnest gate, the forward source gate, passed with lower
  bounds of +0.024, +0.010 and +0.007 minutes. That gate failed in one of the
  three recorded studies, MINI-010, where one of the nine seed bounds across the
  studies was not positive (seed 1, −0.024) [L23]. These are observed counts, not
  a failure rate.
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
| 18:38 | Corrections C1-1 to C1-7 | `6f186671` | findings accepted, with partial acceptance on seasonality |
| 18:40 | Field check added to the C1 record | `2873d9a1` | time zone and terms of use unconfirmed |
| (recovered 20:38) | Gemini review of C1, filed verbatim later | `db647ce1` | METHODOLOGICAL HOLD: C1 claimed at best asymptotic control while describing it in finite-sample terms [L19] |
| 20:02 | Correction C2 | `f367c7b3` | claim withdrawn; finite-sample control assessed impractical; asymptotic test adopted and labelled |
| 20:05 | Gemini review of C2, filed by Claude | `eb1c935a` | PASS, with serial dependence as a disclosed boundary condition |
| 22:03 | Codex-role design verification of C2 (blind-first, two-stage) | `2dd27d81` (checksum; report at `e286660f`) | HOLD: undefined primary comparison, incomplete decision table, unfrozen fitting |
| 22:09–22:17 | Repairs C3 and C3.1 | `52b241a6`, `980125b2` | comparator, decision table and fitting sequence specified |
| 22:13 | Gemini review of C3, filed verbatim | `0c6c404d` | REVISE. **Non-blinded**: both stages were received at once |
| 22:20 | Codex-role verification of C3.1, Stage 1 sealed | `70d9df69` (checksum; report at `a2c08cd6`) | HOLD: counterexample to the central optimality claim; exact delay bound and turn slack undefined, with a conditional example in which no record is eligible. Stage 2 unopened |
| 22:24–22:26 | Author mathematical assessment; terminal closeout | `a5616a62`, `a469d7cb` | **STOP**, a negative design assessment |

The times are commit times: they record when a step was filed, not when a review
was written. Some commits are snapshot anchors, not first filings: they add a
checksum or a later file to work already committed. `EVIDENCE_INDEX.md` A2
separates the two.

**What the sequence shows, and how far.**
- **Reviewers caught author errors.** At C1, an overstated guarantee was
  withdrawn. The recovered review supports this narrowly, under the V11
  qualifications in §7.3 [L6]. At C3.1, a counterexample from a non-author
  reviewer (Codex role) showed that the B2 certification rule did not establish
  expected-loss optimality [L36].
- **Eligibility was underspecified.** The same review recorded that the exact
  arrival-delay lower bound and turn slack were undefined. *If* both are taken as
  simple clock differences (cutoff minus scheduled arrival, and scheduled
  departure minus scheduled arrival), then z = 0 for every departure scheduled
  after the cutoff. C3 requires z > 0, so no record is eligible. The author's
  later assessment (`a5616a62` §4) adopted that reading. The protocol did not
  require it, and other definitions could admit records [L38].
- **The PASS at C2 and the REVISE at C3** reviewed versions of a design that was
  later stopped on foundational grounds. Passing a review was not evidence of a sound
  foundation.

**When the foundational problems entered the record** [L37].
- **Inherited inputs.** The first design (`de5b2ead`) already contained the
  propagation formula z = max(0, ℓ_T − s), without exact formulas for ℓ_T or s.
  It also used a margin taken from unverified earlier work (DSM-001-A).
- **Later explicit design text.** C3 (`52b241a6`) added the requirement z > 0 and
  the statement that an action is optimal exactly when the median lies in its
  cell. Neither appears in the first design.
- **First explicit diagnosis found.** Among the reviews cited here, the C3.1
  Stage 1 report is the first that states both problems. This concerns filed
  documents. It does not show when anyone first noticed them.
- **Why not earlier.** The timeline does not establish a reason, and this note
  offers none. The closeout (`a469d7cb` §4) records the author's own account of
  contributing causes and calls this the "fifth" round. Both are author
  interpretation and are not relied on here.
- **Afterwards,** a prospective foundation-challenge requirement was adopted
  (SL-GOV-FOUNDATION-001, `87a0d74f`). It is a proposed safeguard, not a
  validated one.

**What it does not show.** There was no execution. The sequence shows review
acting on designs, including one review that identified foundational problems
after several revisions. It says nothing about the method producing correct empirical results.

### 6.4 Limits

**Absence.** The record shows what was kept. It cannot show ideas abandoned
before a design commit, runs outside the repository, or drafts discarded in chat
[L13].

**Weight.** Keeping a weak result is not the same as giving it weight. This
note therefore reports SOURCE-WEAK beside the positive MINI-011 result.

---

## 7. Provenance, persistence and attribution

### 7.1 What the record establishes

For each commit, the record establishes its content and parent, and carries the
author name and timestamp that the committing client supplied:
- each return can be reached from a role-named branch by its full SHA;
- files carry checksums (`SHA256SUMS`, `.sha256`);
- executions carry environment records, ledgers and launch bindings.

Every verdict in MINI-010 and MINI-011 was re-derived from published aggregates,
but only by the author [L7]. The R2 review checked the recorded outcomes, not the
re-derivation.

### 7.2 What it does not establish

- **Who produced a commit.**
  - 11 of the 26 indexed MINI commits carry the founder's Git identity under
    branch names that assign them to other models [L8].
  - Gemini's returns enter Git only as Claude's commits [L17].
  - The author observed that board labels are chosen by whoever acts
    (`95c54742`). No one else has repeated that observation [L18].
  - Model attribution rests on branch convention and dispatch text.
- **Where a commit originated, or who is behind it.** Being reachable from a
  branch does not show that the commit was first made there. An author name or
  linked account does not identify a model or a person, or show that two
  participants acted independently.
- **That checksums were checked.** Checksums detect alteration only when someone
  re-hashes. The author reports matching 264 listed entries for MINI-008 to
  MINI-011 and BRIDGE C1 and C2 (`8e793062`). A non-author matched four of the
  MINI-011 entries (`4e70ccab`). A match shows that a file is unchanged since it
  was listed, not that its contents are right [L29].
- **That the raw arrays are all available or valid.** MINI-008's results list
  hashes for 15 error arrays, but the arrays are not in that commit. No one has
  validated raw arrays [L29].
- **Reproduction by a second implementation.** There is none. Raw world arrays
  are not committed for every run.

### 7.3 Missing evidence

Gaps known at the R1 freeze, and their status since R2:
- **Verbatim Gemini C1 return: recovered and filed** (`db647ce1`). A non-author
  assessment (Codex role, `2dd27d81`, item V11) lifted the narrow evidence
  quarantine. The record supports a reviewer identifying the overclaim
  and the author responding. It does not establish exclusive causation, a
  measured effect, or design readiness. Qualifications:
  - C1 had at best asymptotic justification;
  - its absence was historical, at the R1 freeze only;
  - provenance rests on the verbatim Git filing and the founder's upload
    attestation [L19].
- **Unavailable:** the AR-MINI-001 E1 outputs, which the founder reports holding
  on a local machine. Any conclusion resting on them should be re-checked when
  they are filed.
- **Participant testimony: two self-verification refusals** (§8.4). An
  author-written record (`249ef2e7`) reports both. The dispatch wording, the
  conduct and the founder's acceptance are not corroborated [L20].

**Quarantine status:** lifted for the documented C1 finding and its withdrawal
only (L6, §6.3). Those statements do not support any other row.

---

## 8. Separation is not independence

### 8.1 Four properties

| Property | Meaning | What would establish it |
|---|---|---|
| **Role separation** | Different participants take different steps; none confirms its own work | Role assignments, and a record that each step was taken by its assignee |
| **Procedural independence** | The reviewer judges from the artifact, not the author's account; the review path bypasses the author; the reviewer's veto takes effect | Pinned-artifact access, an author-free review path, holds that block |
| **Statistical independence** | One participant's errors carry no information about another's. Zero correlation alone does not establish this. Nor does independence alone make agreement informative: that also depends on each reviewer's accuracy | Joint error rates measured against known answers. Differences in training, information and incentives make it more plausible but do not establish it |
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
  prior, not two checks. The record contains no estimate of error dependence, so
  its direction and size are unknown [L16].
- **Statistical independence would not give provenance.** Reviewers with
  independent errors whose work cannot be attributed still leave "who did what"
  open.
- **Provenance would not give role separation.** Attribution records a violation
  but does not prevent it.

### 8.3 Enforced and voluntary controls

| Control | Enforced by | Strength |
|---|---|---|
| Content hash of shared commits | Git | Enforced. History rewrite by the repository owner is detectable only against an independent copy. On 21 December 2026 the author reported no protected branch among 336, no rulesets and an unprotected `main`. No administrator response is on file, and the settings on 15–19 December are unknown [L31] |
| File checksums | Authors record; reviewers check | Recorded, not enforced (§7.2) |
| Pins, input preflight, computation cutoffs, evidence gates | Study code | Present in the two files inspected: `mini009.py` at `a36005b2` (cutoffs, evidence gate) and `mini011.py` at `3f2cb4cd` (pins and preflight). Not shown for other files, total wall time or global single launch (§5) [L28] |
| Role separation; no self-review | Participants | Voluntary |
| Role-named branches | Participants | Voluntary by convention. Whether access rules would have stopped a cross-prefix push was not tested [L31] |
| Verbatim filing of returns | Participants | Voluntary. The author reports a byte comparison for the Gemini C2 return; no upload digest or comparison record is on file |
| Holds on execution, acquisition, email and financial action | Founder; participants | Voluntary, except where a tool itself refuses |
| Board lifecycle states | Application | Author's observation only (`95c54742`): states logged; actor labels self-selected [L18] |

**Pattern** (author's reading of the table). Some controls that protect
**artifacts** have mechanical support. Controls that protect **roles and
process** are largely voluntary.

### 8.4 Bounded examples

1. **BRIDGE review (§6.3).** Procedural review with an effective veto acted on a
   design. It does not show statistical independence: author and reviewer are
   both language models, and the reviewer saw the author's adjudication beside
   the specification.
2. **The recovered C1 artifact.** Before recovery, the correction rested on a
   one-sentence dispatch summary, and that gap was disclosed. The verbatim
   return was later filed, and a non-author assessment cleared the narrow
   quarantine with qualifications (§7.3) [L19].
3. **Two reported self-verification refusals.** This example is participant
   testimony. An author-written record (`249ef2e7`, filed 19 December, 21:06)
   reports that the author was twice sent the verification of C2, at about 20:06
   and 21:05, and declined both times.
   - Its stated reasons are self-review, misattribution and, for the second,
     prior exposure to material a blind review must withhold.
   - A second author-written document (`95c54742`) records that the founder
     accepted the earlier refusal. No acceptance of the later one is recorded
     there.
   - These documents show what was filed. They do not corroborate the dispatch
     wording, the conduct or the acceptance. Whether access rules would have
     refused the push is unknown [L20, L31].
4. **Foundational problems recorded after several revisions.** In BRIDGE-001-B,
   the cited reviews of the original design, C1, C2 and C3 do not state the two
   problems recorded at C3.1 (§6.3) [L37]. The record does not show why.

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
the ones cited here ended without a positive finding. The four cited verdicts
were checked by a non-author (V13). No full portfolio tally has been compiled, so
no claim is made about the share. In the record:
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

**Directly measured** (deployable arms; one synthetic generator, fold 0, three
fresh paired seeds per study; within-world bootstrap):
- A frozen pipeline transferred from P120 to P480 had 0.20–0.24 min higher error
  (MINI-011). This harm **replicated** on nine fresh seeds across MINI-009 to
  MINI-011.
- Removing the learned response reduced the cost.
- Reversing it reduced the cost further, by 0.19–0.20 min, with every interval
  above zero.
- Refitting only the four response coefficients recovered more than half of the
  total transfer cost.
- Matching the input marginal recovered little.

**Measured recovery is not causal attribution.**
- The refit's recovery cannot be apportioned between the learned response and
  baseline drift. In every seed, the preregistered exploratory consistency check
  P8 failed: the remainder was 0.04–0.06 min against a baseline shift of
  0.23–0.27 min (`c85160a0`) [L35].
- Retrospective diagnostics indicate a destination relationship opposite in sign
  to the learned one, and larger, which favours concept over covariate shift
  within the design. They do not separate the response from correlated drift.
- SIGN-MISMATCH DOMINANT is an operational classification, obtained once [L33].

The phenomenon is known. The effects are inside the practical-equivalence
margin. Nothing here bears on real data or any applied domain [L12, L24].

### 10.2 Method content, as demonstrated behaviour

The process:
- committed predictions before executions [L1];
- caught implementation defects before seeds were consumed [L2];
- did not start runs that could not meet their pins or inputs [L4, L14];
- withheld a weak classification and kept it weak [L3];
- closed a sequence by rule [L5];
- withdrew a statistical claim the author had overstated, after a review
  finding now recovered and narrowly cleared (§7.3) [L6];
- stopped a design on foundational grounds, after four named revisions
  [L36–L38].

### 10.3 What would be needed for stronger claims

| Claim | Missing evidence |
|---|---|
| More reliable than conventional practice | A controlled comparison on matched questions, with outcome checks against ground truth |
| Faster | Matched timing against a conventional workflow, including verification overhead |
| Independent review | Outside reviewers with separate incentives; joint error rates measured against known answers |
| Attributable roles | Signed commits with separately held keys, or platform attestation |
| General finding | External replication, a second implementation, other generators, real data |

---

### 10.4 Falsification, resolution of uncertainty, and framework effectiveness

Three kinds of finding would bear on this note. They are kept separate.

**(a) Claim-specific falsification** would show a particular ledger row false:
1. Evidence that, on 15–19 December, access rules tied each role prefix to a
   distinct account or key (V14). This falsifies "role controls were voluntary"
   for branches. A signature requirement alone would not show it.
2. Platform logs or signatures attribute the founder-identity commits to
   specific models (L8).
3. A test or run record shows that the mechanisms described in §5 do not operate
   as read, or were bypassed (L28). The static reading (V7) found them present;
   it did not test them.
4. A further check finds errors in the evidence index or headline numbers
   (V1, V3–V5).

**(b) Resolution of uncertainty** would turn a recorded unknown into a known
without refuting anything stated:
- a measurement of error dependence between models, which bears on §8.2 (L16);
- a full portfolio tally, which bears on §9 (L32);
- an identified split between response and drift in MINI (L35).

**(c) Framework-level effectiveness.** Whether the arrangement improves research
outcomes, reliability or speed **is not claimed** (L10, L11). It could be
assessed only by a comparative design against a conventional workflow on
matched questions. Re-checking this record cannot establish it.

## 11. Limitations

1. **Single coordinator.** All coordination passes through the founder. This
   bounds throughput, frames reviews and is an unmonitored point of failure for
   relay fidelity [L30].
2. **Unmeasured dependence among reviewers.** Participating models may share
   blind spots. Their agreement is not independent confirmation [L9, L16].
3. **Voluntary role controls.** Role separation, no self-review, branch naming,
   verbatim filing and holds depend on participants observing them. Mechanical
   support was found only for some artifact-level controls [§8.3].
4. **Incomplete attribution and missing evidence.** Model authorship cannot be
   established from Git identity, branch names or board labels. One known item is
   outside Git, and the reported refusals rest on participant testimony (§7.3)
   [L8, L17, L18, L20].
5. **Selection.** Each study after MINI-008, and each research direction, was
   chosen after seeing results; the worked example is the most complete line
   [L25, L32].
6. **Verification overhead.** Among the 26 indexed commits, 10 are reviews,
   verifications or assessments and 5 are executions, one of which did not
   start. That tally includes author assessments. It measures neither labour nor
   the full sequence. The least-checked documents are the interpretive ones
   [L27, L15].
7. **No comparative measurements.** No evidence supports superior reliability or
   acceleration [L10, L11].
8. **Narrow findings.** One synthetic generator, small seed counts, within-world
   resampling only. The finding is a known phenomenon [L12, L24].
9. **Internal preregistration.** Commit timestamps in a repository the operation
   controls, not a public registry (§3.3).
10. **Foundational problems recorded after several revisions.** In the secondary
    example, the first cited review to state them is that of C3.1. The record does
    not show why [L37].
11. **Recovery is not attribution.** In MINI-011, measured recoveries could not
    be apportioned between response and drift (P8) [L35].
12. **Author-written note.** This note was drafted by a participant in the
    sequences it describes. It has not been read by an outside reviewer. Its
    evidence index has been checked only in part, by a non-author participant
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
| **SIGN-MISMATCH DOMINANT** | MINI-010/011 operational mechanism class. Assigned when, under the protocol's interval rule, five predictions are SUPPORTED and no other class qualifies: P1 (realised response scale negative); P2 (reversing the learned response helps); P3 (removing it helps); P4a (refitting the response coefficients recovers more than half of the total transfer cost; this is the meaning of "dominant"); P5 (marginal matching does not remove the harm). Reversal beating removal is reported but is not a class condition. The class is not a causal attribution (P8) |
| **P8 (MINI-010/011)** | Exploratory consistency check, never used by any verdict: the remainder after the response refit should approximately equal the baseline's own transfer shift. It failed in all seeds |
| **Design STOP** | A founder decision ending a design before any data, on foundational grounds (e.g. BRIDGE-001-B) |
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
