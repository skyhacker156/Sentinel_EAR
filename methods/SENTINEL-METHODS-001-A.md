# Bounded Multi-Model Research: A Provenance-Controlled Framework for AI-Assisted Scientific Investigation

**SENTINEL-METHODS-001-A — Outline and opening section (draft)**
Charter: SL-CHARTER-90D, goal G3. Dispatch: SUBUTAI — SENTINEL-METHODS-001-A (founder, 2026-12-19).
Author of this draft: Claude. Author review only; not independently verified.
Status: DRAFT. Documentary only: no new experiments, data acquisition, external
communication or research lines. All holds preserved (HFX-001 STOP; AR-MINI-002
HOLD; LCBench HOLD; AR line parked; MARKET sequence closed; DSM-001 STOP).
Activation NONE.

Target length of the finished note: 6–10 pages. This file holds the outline
(Part I), the opening section (Part II) and the evidence reconstruction the note
rests on (Appendix A).

---

## Part I — Outline

Each section lists its purpose, the evidence it draws on, and the claim limit it
must respect. Estimated length in pages.

**1. Introduction and scope (≈1 p)** — drafted in Part II.
What the note describes, what it does not claim, and the worked example.

**2. The working arrangement (≈0.75 p)**
- Actors: founder (authorization), an orchestrating model (dispatches), an
  implementing model, a methodological reviewer, a verifying/executing model.
- One account, one Git repository, founder-relayed coordination.
- Claim limit: describe roles as practised in the record; no claim that the
  arrangement is optimal or general.

**3. Preregistration and frozen definitions (≈1 p)** — emphasis 1
- Pre-execution declarations pushed before any run (MINI-008 `d840e92`
  before `9d2a521`); predictions, verdict rules and practical margins written
  first.
- Freezing beyond the plan: pinned interpreter and packages, fit/apply
  separation, serialized transforms, seed namespaces bound to code digests.
- Amendment discipline: design changes as dated, reviewed deltas (MINI-009-P →
  P-C1; MINI-010-P → P-C1).
- Claim limit: preregistration was internal (a Git commit), not a public
  registry; timestamps are as trustworthy as the repository host.

**4. Separation of functions (≈1 p)** — emphasis 2
- Implementation, methodological review, verification, execution and
  authorization as distinct steps with distinct commits.
- Worked instances: MINI-009-I HOLD by verifier (`8277fb4`) → correction
  (`a36005b`) → closure (`3c2c522`); MINI-010-I HOLD (`2c6d36d`) → `89f1898` →
  `a1b0bc7`.
- Self-review rule: no actor confirms its own work; author reviews are labelled
  as such (MINI-010-R, MINI-011-R).
- Claim limit: separation of *steps*, not proof of *independence* (see §8).

**5. Finite budgets and computational constraints (≈0.5 p)** — emphasis 4
- Fixed wall-clock budgets (1,200 s), single launch, one solver thread, last-start
  and cutoff boundaries; reduced coverage declared in advance (MINI-008).
- A run that cannot meet its pins does not run (Claude's MINI-010-E HOLD,
  `a8e5dbd`: pinned CPython unavailable; no seeds consumed).
- Claim limit: budgets bound cost and forking paths; they do not make small
  samples adequate.

**6. Stopping rules and sequence closure (≈0.75 p)** — emphasis 5
- Gates that withhold interpretation (MINI-010 source gate → SOURCE-WEAK; no
  mechanism class reported).
- Terminal rule fixed before the final run (MINI-011-P `250d983`: one launch,
  no retries, series closes whatever the outcome).
- Claim limit: closure was decided *after* MINI-010 was seen; MINI-011 is a
  second attempt at the same classification (§9).

**7. Preservation of negative, weak and contradictory evidence (≈0.75 p)** — emphasis 3
- MINI-008 scorecard: 2 SUPPORTED, 8 MIXED (one containing a term opposite
  in sign to prediction), all reported.
- MINI-010 SOURCE-WEAK retained unchanged; never pooled with or replaced by
  MINI-011.
- Failed preflight and HOLDs kept in the record.
- Claim limit: the record shows retention within this sequence; it cannot show
  that no other runs or ideas were discarded outside Git.

**8. Git-based provenance and reproducibility (≈0.75 p)** — emphasis 6
- Branch per return, full commit SHAs, `SHA256SUMS`, environment files, ledgers,
  launch bindings (entry, report, config and protocol digests).
- Authorship vs submission identity: verifier/executor commits appear under the
  founder's Git identity; model authorship is asserted by branch convention, not
  established by the platform.
- What is reproducible (re-derivation of every verdict from published
  aggregates) and what is not (raw arrays not committed for every run; no
  second implementation).

**9. Separation is not independence (≈1 p)** — emphasis 7 and 8
- Reviewer separation ≠ statistical independence ≠ institutional independence.
- Shared account; founder-mediated relay; one generator, one fold, three paired
  seeds; within-world bootstrap only.
- Potentially correlated model errors: models trained on overlapping corpora may
  share blind spots; agreement between them is weaker evidence than agreement
  between independent teams.
- Retrospective layers (s*, which uses destination test labels) vs prospective
  decisions.
- Selection after viewing (MINI-009 designed after MINI-008; MINI-011 after
  MINI-010).

**10. What the worked example does and does not show (≈0.5 p)**
- Scientific content: a replicated instance of concept shift in one synthetic
  generator; a known phenomenon (MINI-011-R).
- Method content: the process caught implementation defects before execution,
  withheld a weak classification and closed the line.
- No claim of novelty, superior reliability or research acceleration: no
  comparative evidence exists (no control arm of conventional practice, no
  external replication).

**11. Limitations and open questions (≈0.5 p)**
Consolidated from §§3–10; what evidence would be needed to support stronger
claims (external replication, separate implementation, comparison against a
conventional workflow, outside reviewers).

**Appendix A — Evidence index** (in this file, below).
**Appendix B — Glossary of verdict labels** (SUPPORTED / MIXED / NOT SUPPORTED;
CONFIRMED / WEAK / UNCONFIRMED; SOURCE-WEAK; practical labels). To draft.

---

## Part II — Section 1: Introduction and scope

### 1.1 What this note describes

This note describes how one small research operation used several large language
models, a single human founder and a Git repository to run a bounded sequence of
synthetic experiments. It sets out the controls the operation relied on, shows
them working in one complete sequence, and states plainly where those controls
stop short of what their names might suggest.

The arrangement has four kinds of participant. The founder authorizes work and
holds every decision that commits resources. One model drafts dispatches that
define each step. Other models implement code, review designs and verify
implementations; one of them also executes the frozen code. Every substantive
step ends as a commit on its own branch, and the repository, not any chat
transcript or dashboard, is treated as the record of what was done.

The note is descriptive. It reports practice as it appears in the commit history.
It does not propose the arrangement as a standard, and it does not compare it
with other ways of doing research.

### 1.2 The worked example

The example is the MINI-008 to MINI-011 sequence of the TRX-001 line, committed
between 01:05 and 23:53 (UTC−5) on 15 December 2026 and closed by a terminal rule
fixed before its last run. All four studies used one synthetic generator in which
an adaptive observer learns from delayed feedback while the environment switches
between two states at irregular intervals ("persistence").

- **MINI-008** (exploratory) asked whether persistence moves the boundary between
  helpful and harmful adaptation. Its ten directional predictions were committed
  before execution (`d840e92`); the run (`9d2a521`) supported two and gave mixed results for eight; within one
  of the mixed predictions, a three-way interaction term came out opposite in
  sign to the prediction. It also surfaced an unplanned observation: at intermediate
  persistence the raw observer signal was inverted, yet the fitted model still
  helped.
- **MINI-009** turned that observation into a prospective test: freeze a pipeline
  trained at one persistence and score it at another. All four predictions were
  SUPPORTED; transfer to the most persistent world increased error by
  0.18–0.23 min across three seeds, an effect inside the preregistered practical
  equivalence margin of ±0.5 min (`28c7313`).
- **MINI-010** tried to decompose the transfer cost into mechanisms. The run was
  clean, and the mechanism predictions behaved as expected, but a preregistered
  source gate failed in one seed, so the protocol withheld any mechanism class.
  The result was recorded as SOURCE-WEAK and left unchanged (`70cf092`).
- **MINI-011**, selected after MINI-010 had been seen, repeated the
  classification once on fresh seeds under a frozen terminal rule. It met its
  single target, SIGN-MISMATCH DOMINANT, with all nine controls passing
  (`45cb8f8`). The series then closed as the rule required.

The final assessment describes the scientific result as a clean, replicated
instance of concept shift, a known phenomenon, shown in one synthetic generator
(MINI-011-R, `cc2ceeb`). The sequence is used here for its process, not its
finding. It is suitable because it is complete: it has preregistrations,
amendments, holds raised by a verifier and later closed, a run that refused to
start, a weak result kept as weak, and a closing rule that was obeyed.

### 1.3 The eight features the note examines

1. Preregistration and frozen experimental definitions.
2. Separation of implementation, methodological review, verification and
   authorization.
3. Preservation of negative, weak and contradictory evidence.
4. Computational constraints and finite experimental budgets.
5. Explicit stopping rules and sequence closure.
6. Git-based provenance and reproducibility.
7. The difference between separating reviewers and achieving genuine statistical
   or institutional independence.
8. Limitations arising from a shared account, potentially correlated model errors
   and coordination that runs through one person.

The first six are controls. The last two are the conditions under which those
controls should be read.

### 1.4 What the note does not claim

- **No novelty.** Preregistration, separation of duties, version-controlled
  provenance and stopping rules are established practices in their own fields.
  The note documents their use in one setting; it does not claim to have
  invented them or their combination.
- **No superior reliability.** There is no comparison with conventional
  practice, no external replication and no second implementation of the
  worked example. Nothing here shows that the arrangement produces more
  reliable results than a careful single researcher would.
- **No research acceleration.** The sequence took about 23 hours of elapsed time.
  There is no baseline for how long the same work would take otherwise, so no
  speed claim is made.
- **No independence beyond what the record shows.** The participating models
  operated under one account, and their exchanges were relayed by the founder.
  Several verification and execution commits carry the founder's Git identity
  even where a model is recorded as the author of the work. The repository can
  establish what was committed and when; it cannot establish who or what
  produced each commit.
- **No general validity of the example's finding.** The scientific result
  concerns one synthetic generator, one fold and three paired seeds per study.

### 1.5 Prospective decisions and retrospective interpretation

Throughout, the note separates two kinds of statement. A **prospective decision**
is one fixed in a commit before the observations it governs: a prediction, a
verdict rule, a budget, a stopping rule. A **retrospective interpretation** is
anything formed after results were seen: a reading of why an effect occurred, a
quantity estimated from test labels, or the choice of which study to run next.
Both are legitimate, but only the first carries the evidential weight of
preregistration. Where the sequence moved from one study to the next because of
what the previous study showed, as it did at every step, the note says so.

---

## Appendix A — Evidence index: MINI-008 to MINI-011

Reconstructed from the repository record on 2026-12-19. Times are commit
timestamps (UTC−5, 15 Dec 2026). "Git identity" is the commit author field; it
records submission identity, not model authorship. Role is taken from the branch
prefix and commit text. **P** = prospective (fixed before the observations it
governs); **R** = retrospective (formed after results were seen).

| Time | Step | Role (branch) | Git identity | Commit | Outcome | P/R |
|---|---|---|---|---|---|---|
| 01:05 | MINI-008 pre-execution declaration (P1–P10) | implementer (claude/) | Claude | `d840e920186e4c1106fa311cdd2e21e105e9515c` | predictions frozen | P |
| 01:20 | MINI-008 results | implementer + executor (claude/) | Claude | `9d2a52114d83551e6bd7fb94e134843b7de5176a` | 2 SUPPORTED, 8 MIXED (P8 term opposite in sign) | — |
| 20:46 | MINI-009-P design, chosen after MINI-008 | designer (codex/) | Gosu_Thunder | `39aed15b6ee0ef9bed5e164e2e4c7eb9140bef07` | proposed | R (selection) / P (rules) |
| 20:50 | MINI-009-P design review | reviewer (claude/) | Claude | `06331a95cff69da7c8cff3192aaff403e1ae3be7` | HOLD (narrow): leak undetectable | — |
| 20:52 | MINI-009-P-C1 amendment | designer (codex/) | Gosu_Thunder | `51c8c48e1ad769687d00de15226289dd0782c463` | transforms frozen, controls added | P |
| 20:53 | MINI-009-P-C1 verification | reviewer (claude/) | Claude | `20e9ba1a378c46bcb09dec778d72de2104da2ca9` | PASS | — |
| 21:09 | MINI-009-I implementation | implementer (claude/) | Claude | `76a6bb902f7aa50de614a70aa69b94782e5eb2fc` | candidate, no execution | — |
| 21:12 | MINI-009-I verification | verifier (codex/) | Gosu_Thunder | `8277fb4813eafcbedfde68a4cdc0c4e4f2ff5453` | HOLD: B1–B3 | — |
| 21:22 | MINI-009-I-C1 correction | implementer (claude/) | Claude | `a36005b2851ee8e0b8f21f87fe3fdf3ca04c190b` | B1–B3 addressed | — |
| 21:24 | MINI-009-I-C1 verification | verifier (codex/) | Gosu_Thunder | `3c2c5224bd04d63735557085cfe738c0115d14c3` | B1–B3 closed | — |
| 21:36 | MINI-009-E execution | executor (codex/) | Gosu_Thunder | `28c73138f0c0b8d30e17a02c8a83d25e23132ad5` | 4/4 SUPPORTED; source CONFIRMED | — |
| 21:41 | MINI-009-R assessment | assessor, author (claude/) | Claude | `86180df30d5dfe8e4fffc5ef9d20f39a93861005` | documentary | R |
| 21:52 | MINI-010-P design | designer (claude/) | Claude | `ba38f677d975d28e090185463bdaa2727e3db912` | design only | R (selection) / P (rules) |
| 21:58 | MINI-010-P-C1 amendment | designer (claude/) | Claude | `194c17066cc6991d4f6f69a8fccfecdf4d0a5121` | controls, gates | P |
| 22:27 | MINI-010-I implementation | implementer (claude/) | Claude | `055125775a12d54629ad6dfe3593749382d3bc4f` | candidate | — |
| 22:30 | MINI-010-I verification | verifier (codex/) | Gosu_Thunder | `2c6d36dd80ec4e4139155d7f73b907b677a5de36` | HOLD: fixtures, report integrity | — |
| 22:42 | MINI-010-I-C1 correction | implementer (claude/) | Claude | `89f18985a8761cd9a53d8492b5317b1d257d19a0` | corrective candidate | — |
| 22:45 | MINI-010-I-C1 verification | verifier (codex/) | Gosu_Thunder | `a1b0bc72d4164ce2dc7f8fcea87e6805503ff43d` | B1, B2 closed | — |
| 22:46 | MINI-010-E attempt | executor (claude/) | Claude | `a8e5dbdb6244a35bf3facecb46b9b4d28c6bd8fb` | HOLD: pinned CPython unavailable; no seeds consumed | — |
| 22:54 | MINI-010-E execution | executor (codex/) | Gosu_Thunder | `70cf092eab2b3c3cd060c6f0b9862d10c4fb006f` | SOURCE-WEAK; no mechanism class | — |
| 23:01 | MINI-010-R assessment | assessor, author (claude/) | Claude | `33535168363a0f4f68441ff2d6bc2664f480d309` | SOURCE-WEAK stands | R |
| 23:05 | MINI-011-P final replication and terminal rule, chosen after MINI-010 | orchestrator (gpt/) | Gosu_Thunder | `250d9838561869f3cb022cf247c543d7a229a694` | one launch; series closes | R (selection) / P (rules) |
| 23:17 | MINI-011-I implementation | implementer (claude/) | Claude | `3f2cb4cd5ef7112a1b438bbe529f8e2ef92a2b26` | candidate | — |
| 23:20 | MINI-011-I verification | verifier (codex/) | Gosu_Thunder | `527c7d9afe2539805f495cd35b8880b006cbc4eb` | PASS | — |
| 23:28 | MINI-011-E execution | executor (codex/) | Gosu_Thunder | `45cb8f82449c4b17fb0ac99e790789fb10e7f39b` | SIGN-MISMATCH DOMINANT; 9/9 controls; sequence CLOSED | — |
| 23:53 | MINI-011-R final assessment (+ note review) | assessor, author (claude/) | Claude | `cc2ceeb3dbd8e5145161b75a7fdafcb8e2e6213b` | formally valid; known phenomenon | R |

### A.1 Observations from the reconstruction

1. **Every study after MINI-008 was chosen after seeing the one before it.** The
   rules inside each study were frozen first; the decision to run it was not.
2. **Each implementation passed through a verifier HOLD before execution**
   (MINI-009-I, MINI-010-I) or a design HOLD (MINI-009-P). Each HOLD was closed
   by a separate correction commit and a separate closure commit.
3. **Submission identity differs from recorded role.** Eleven of the 26 commits
   carry the founder's Git identity (`Gosu_Thunder`) while their branch prefixes
   assign them to the codex or gpt roles. The record establishes that the
   commits exist and when; it does not establish which model, if any, produced
   them.
4. **The assessor of MINI-010 and MINI-011 also implemented them.** Those
   assessments are author reviews and say so. The independent elements are the
   verifier's checks and the separately performed pinned executions; there is no
   second implementation and no third-party re-derivation.
5. **One run refused to start** because its pinned interpreter was unavailable,
   and one later preflight refused because four inherited inputs were missing
   (MINI-011-R §1). Neither consumed seeds; both are in the record.
6. **The elapsed time was about 23 hours.** This is reported as a fact of the
   record, not as evidence of speed: there is no comparison baseline.
7. **Grading.** The knowledge consolidation graded MINI-009 as E2 (systematic,
   limited; not independently reviewed) on branch `claude/sl-k-0002`
   (`955bacdf838a5184dd194e72d68c6b47721fb992`); that grade is itself an
   unreviewed draft.

### A.2 Not checked for this draft
- No rerun, re-hash of raw arrays or audit of any run host.
- Verifier and orchestrator branch contents were read only where cited above.
- The draft research note on MINI-008–011 reviewed in `cc2ceeb` was not re-read
  for this outline beyond its review file.
