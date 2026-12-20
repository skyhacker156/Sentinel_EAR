# SENTINEL-METHODS-001-B — Sections 2–3, secondary case study, and claims ledger (draft)

Continues `SENTINEL-METHODS-001-A.md` (`8e37b079…`) on branch
`claude/sentinel-methods-001`. Dispatch: SUBUTAI — CLAUDE-CAMPAIGN-001-RESUME
(founder, 2026-12-19), item 1. Author: Claude; author review only, not
independently verified. Documentary only. All holds preserved. Activation NONE.

**Outline change.** A secondary case study is added: the BRIDGE-001-B design
review sequence (new §10A below, about 0.75 page). It shows the review loop
acting on a *design* with no execution, where MINI-008–011 shows it acting on a
complete experimental sequence. The target length stays within 10 pages.

---

## 2. The working arrangement

### 2.1 Participants and roles

| Participant | Role in the record | What it may do | What it may not do |
|---|---|---|---|
| Founder | Authorizer and relay | Issue dispatches; approve execution, acquisition, holds and closures; relay text between models | — |
| Orchestrating model (GPT) | Drafts dispatches and some protocols | Propose work and frozen rules | Execute or verify |
| Implementing model (Claude) | Designs, implements, assesses | Write designs, code, fixtures and documentary assessments | Verify or confirm its own work |
| Verifying model (Codex) | Verifies implementations; performs pinned executions | Issue HOLD/PASS; run frozen code once under release | Change the design under review |
| Methodological reviewer (Gemini) | Reviews designs and statistical claims | Return REVISE / HOLD / PASS with findings | Write to the repository (its returns are filed by others) |

The roles are a convention set by the founder's dispatches, not something the
tools enforce. Any participant could, technically, act outside its role. What
makes role violations visible is the record: every substantive step is a commit
on a branch named for the role and dispatch.

### 2.2 Coordination path

All models operate under one account. None of them communicates with another
directly; every exchange passes through the founder, who pastes dispatches and
returns between sessions. Gemini has no write access, so its returns enter Git
only when another participant files them verbatim at the founder's instruction.
The coordination path is therefore a single person, and the record of who said
what depends on that person's relay being faithful.

### 2.3 The two records

The operation keeps two records and has written down which wins (governance
record SL-KNOW-001-E, `f2b10654…`):

- **Git** is the authoritative research and evidence record.
- **The assignment board** (a private web application) is the authoritative
  operational review queue and decision log.

Other pages (registry, overview, dispatch index) are informational and may go
stale; they never override either record. This split was adopted after three
status surfaces drifted apart in one day. It is reported here as a corrective
step, not as a design that was planned from the start.

---

## 3. Preregistration and frozen experimental definitions

### 3.1 What is frozen, and when

In the worked example, a study's decision-relevant content was committed before
the observations it governs. Three layers can be distinguished.

1. **The question and predictions.** MINI-008's ten directional predictions
   were committed at `d840e920` (01:05) before its single execution, whose
   results are at `9d2a5211` (01:20). MINI-009 to MINI-011 each opened with a
   design commit stating predictions, verdict rules and practical margins.
2. **The decision machinery.** Verdict rules were written as explicit
   conditions on interval endpoints, for example "SUPPORTED requires all three
   seed lower bounds > 0; any upper bound < 0 gives NOT SUPPORTED", so a
   verdict can be re-derived mechanically from a published aggregate. MINI-010-R
   and MINI-011-R re-derived every recorded verdict this way.
3. **The computational definition.** Freezing extended below the plan:
   - pinned interpreter and packages;
   - separation of fitting from applying, with fitted transforms serialized,
     hashed and reloaded;
   - fresh seed namespaces derived from literal strings and bound by digest to
     the code that consumes them;
   - a launch record that binds entry point, report, configuration and
     protocol digests (MINI-011-E).

### 3.2 Amendments

Designs changed after review, but only by dated, separately committed deltas
that cite the review they answer.

- MINI-009-P (`39aed15b`) drew a narrow HOLD from Claude's design review
  (`06331a95`) because a leak in the frozen transform would have been
  undetectable by the proposed check.
- The amendment (`51c8c48e`) froze the transforms and added a leakage challenge
  and a fidelity reference.
- A targeted verification (`20e9ba1a`) passed it.
- MINI-010-P likewise moved to P-C1 before implementation.
- No design changed after its execution.

### 3.3 What preregistration did and did not secure here

- **Secured.** Within each study, the predictions and decision rules could not
  be tuned to the observed outcome. The record shows this through commit order:
  each declaration precedes the execution it governs.
- **Not secured.**
  - Preregistration was internal: a commit in a repository the operation
    controls, not a public registry. Its timestamps are as trustworthy as the
    repository host, and history can in principle be rewritten by whoever
    controls the repository.
  - It governed the rules inside each study, not the choice of the next study.
    Each of MINI-009 to MINI-011 was selected after the previous result had
    been seen (Appendix A, observation 1).
  - It does not protect against a well-specified test of a poorly chosen
    question.

---

## 10A. Secondary case study: the BRIDGE-001-B design review sequence

### 10A.1 Sequence

All commits on 19 December 2026 (UTC−5). Times are commit times, which record
when a step was filed, not when a review was written.

| Time | Step | Commit | Outcome |
|---|---|---|---|
| 18:21 | Scoping note | `98829cc981ab7b4c56b38d08132d464df724c5b1` | question framed; no acquisition |
| 18:34 | Literature review and design candidate | `de5b2ead71de1785a28f064fbee8084a519ccf7f` | narrow distinction survives prior art |
| 18:37 | Gemini review of design, filed verbatim by Claude | `7d3b926d20cb829972d318818ce1a3e7983b9c09` | **REVISE** (six findings; the main defect: risk-control target mismatched with the endpoint) |
| 18:40 | C1 adjudication and corrections C1-1 to C1-7, plus field check | `2873d9a109bd66257b60a821f695959ea89a4174` | all findings accepted |
| — | Gemini review of C1 | **not in the repository** (summarised in a founder dispatch; placeholder filed) | **METHODOLOGICAL HOLD**: the C1 confidence bound did not give the finite-sample control C1 claimed |
| 20:02 | C2 targeted correction of C1-2 | `f367c7b31c0105c09ef721ca9a32e323b2169f6b` | claim withdrawn; finite-sample control assessed impractical (~150 to ~15,000 days needed vs ~30); asymptotic test adopted and labelled as such |
| 20:05 | Gemini review of C2, filed verbatim by Claude | `eb1c935ab362c865187b3126b2c9dd84045d7d8b` | **PASS**, with serial dependence between days noted as a disclosed boundary condition |
| — | Codex design verification | **pending** | the implementer declined the verification dispatch as self-review (§10A.2) |

### 10A.2 What it illustrates

1. **The reviewer caught an overclaim the author made.** C1-2 described an
   asymptotic day-clustered bound as "a high-probability selective-risk bound of
   the learn-then-test type". The claim was wrong, and the author accepted the
   correction. The review loop's value here was in withdrawing a guarantee, not
   in adding one.
2. **The correction narrowed the claim instead of enlarging the study.** The
   finite-sample route was assessed and rejected as impractical at the design's
   scale. The adopted procedure is weaker and says so.
3. **Separation was enforced against a dispatch.** The founder dispatched the
   C2 verification to the implementing model. It declined because it had
   authored C2 and the output branch belonged to another model, and prepared a
   handoff instead. The founder accepted the refusal. A role convention held
   because a participant applied it, not because the tooling prevented the
   alternative.
4. **The audit trail has a gap.** One of the three review returns exists only
   as a summary in a dispatch. Every conclusion that depends on it should be
   re-checked when the verbatim text is filed.

### 10A.3 What it does not illustrate

- No execution or data: nothing here shows the method producing a correct
  empirical result.
- A design that passes review can still fail in execution or yield
  INCONCLUSIVE. The C2 adjudication expects low power.
- One reviewer's PASS is one model's judgement. It is not independent in the
  institutional sense (§9).

---

## 10B. Claims ledger: demonstrated behaviour versus unverified claims

The ledger separates what the record shows the operation **did** from claims
that would need comparative or external evidence it does not have.

| Statement | Status | Evidence or what would be needed |
|---|---|---|
| Predictions and verdict rules were committed before the executions they govern | **Demonstrated** (within the repository) | commit order, e.g. `d840e920` → `9d2a5211` |
| Verifiers raised holds that were closed by separate corrections before execution | **Demonstrated** | MINI-009-I `8277fb48` → `a36005b2` → `3c2c5224`; MINI-010-I `2c6d36dd` → `89f18985` → `a1b0bc72` |
| A weak result was kept weak and not pooled or replaced | **Demonstrated** | MINI-010-E `70cf092e` SOURCE-WEAK, preserved in MINI-011's terminal record |
| A run that could not meet its pins did not run | **Demonstrated** | `a8e5dbdb` (no seeds consumed) |
| A terminal rule closed a sequence as declared | **Demonstrated** | MINI-011-P `250d9838` → MINI-011-E `45cb8f82` |
| A reviewer corrected an author's statistical overclaim | **Demonstrated** | BRIDGE C1 → Gemini HOLD (summary only) → C2 `f367c7b3` → PASS `eb1c935a` |
| Every verdict can be re-derived from published aggregates | **Demonstrated by author re-derivation**; not third-party checked | MINI-010-R, MINI-011-R |
| Roles were performed by the models the branches name | **Not established** | 11 of 26 MINI commits carry the founder's Git identity; would need platform-level attestation |
| Reviewers were statistically or institutionally independent | **Not established, and unlikely** | one account, founder relay, models with overlapping training; would need outside reviewers |
| The arrangement yields more reliable results than conventional practice | **Unverified** | would need a controlled comparison with a conventional workflow on matched questions |
| The arrangement accelerates research | **Unverified** | ~23 h elapsed for MINI-008–011 is a fact without a baseline; would need matched timing comparisons |
| The worked example's finding generalises | **Not claimed** | one synthetic generator, fold, seed set; would need external replication and other generators |
| Nothing was discarded outside Git | **Not establishable from the record** | the record can show what was kept, not what was never committed |

---

## Next drafting steps

§4 (separation of functions) and §7 (preservation of negative evidence) are next.
Their evidence is already indexed in Appendix A and the ledger above. §9
(separation is not independence) should be drafted before the note goes to any
reader, because every other section leans on it.
