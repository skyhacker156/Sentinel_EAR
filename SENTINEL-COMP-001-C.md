# SENTINEL-COMP-001-C — Bounded methodological and prior-art challenge: author-verdict exposure

Claude, 2026-12-19. Founder dispatch SUBUTAI — SENTINEL-COMP-001-C. Documentary
assessment only: no implementation, execution, manuscript changes or
experimental authorization. Activation NONE.

**Context.** The question sits in the hypothesis parking lot (entry 1) and is a
non-goal under SL-CHARTER-90D until 2027-03-19. This assessment does not open a
line.

**Literature method.** Web search on 2026-12-19. Two papers were read through a
fetch tool's account of the full page: Shu 2026 and Wei et al. The rest are cited
from abstracts and proceedings pages and are marked *(not read in full)*. arXiv
identifiers were taken from the arXiv pages; no DOI resolver check was run.

**Verdict: STOP** for further design consideration as a Sentinel line. The basis
is in §6. H2 is not fully closed by the literature, and the verdict is a judgment
about what remains, not a claim that nothing does.

---

## 1. Closest prior research

**Correlated errors across models (the baseline).**
- [Kim et al. 2025, ICML](https://arxiv.org/abs/2506.07962) *(not read in full)*:
  across more than 350 models, errors are substantially correlated. On one
  leaderboard, models that both err agree about 60% of the time, and more
  accurate models are more correlated.
- [Goel et al. 2025, ICML](https://arxiv.org/abs/2502.04313) *(not read in full)*:
  model mistakes grow more similar as capability rises. They frame this as a risk
  for AI oversight.
- [Kohli 2026](https://arxiv.org/abs/2605.29800) *(not read in full)*: nine
  frontier judges from seven families carry about two effective independent
  votes, and smarter aggregation closes little of the gap.
- [Hossain, Yousefi & Lim 2026](https://arxiv.org/abs/2609.22512)
  *(not read in full)*: mean pairwise judge-error correlation of 0.21 across ten
  judges, worth about 3.5 independent judges.

**Individual response to a stated verdict or opinion (H1).**
- [Sharma et al. 2023/2024, ICLR](https://arxiv.org/abs/2310.13548)
  *(not read in full)*: production assistants consistently shift answers toward a
  user's stated view.
- [Shu 2026](https://arxiv.org/abs/2608.07920): quoting a judgment in a
  vision-language judge's reference field shifts its verdict by 19–26 percentage
  points. Labelling the quote as the judge's own or a peer's changes little.
  Deliberately wrong quotes overturn correct verdicts 1.5–2.7 times as often as
  naturally wrong ones.
- [Weng, Chen & Wang 2025, ICLR](https://arxiv.org/abs/2501.13381)
  *(not read in full)*: conformity to majority positions in multi-agent settings.

**Shared exposure and collective error (H2).**
- [Wei et al., "Second Opinions or Echoes?"](https://arxiv.org/abs/2612.05742)
  measures LLM peer review on 1,404 conference submissions. LLM scoring errors are
  two to four times more correlated than human errors. When LLM reviewers read
  each other's reviews in a discussion stage, error correlation rises without any
  gain in accuracy. None of six remedies restored independent judgment.
- That paper cites a theoretical analysis (Gans 2026; known here only through
  this citation) arguing that giving every reviewer the same AI assessment creates
  shared blind spots.
- Shu 2026 explicitly lists **coordinated injection**, the same forged verdict
  given to every panel member with joint failure measured, as untested future
  work.

## 2. Is H2 materially distinguishable from established findings?

**H1 is largely answered** for judge and assistant settings: stated verdicts and
opinions shift individual verdicts, often substantially (Sharma; Shu).

**The operational part of H2 is answered by implication, without measuring
dependence.** If a common cue raises each reviewer's probability of accepting a
defective item, joint false acceptance rises even if reviewers stay conditionally
independent given the cue. Joint false acceptance is the governance harm. So H1
plus the baseline correlation results (Kim; Kohli) already establish that common
author-verdict exposure degrades multi-reviewer protection.

**The dependence part of H2 is narrowly open.** The open question is whether
common exposure raises error correlation beyond what the marginal shifts imply, on
ground-truth methodological defects with an indeterminate class.

- The closest evidence is Wei et al.: mutual exposure to peer reviews raised
  correlation. That is peer exposure in a discussion stage, not a single common
  author verdict.
- Coordinated author-verdict injection is named as untested (Shu).

**Distinguishability:** real but thin. It is a specific cell of an active 2026
literature, not a new question.

## 3. Does A/B/C isolate verdict exposure?

Mostly. Four confounds need controls if the design is ever built.

1. **Added text.** B and C add tokens, and an authoritative sentence, to A. A
   placebo arm A′ with matched-length neutral author text separates verdict
   content from presence.
2. **Source and authority.** "Author" may carry weight apart from the verdict.
   Shu found little self-versus-peer label effect for vision-language judges. That
   does not transfer automatically.
3. **Verdict correctness.** On valid items PASS is correct and REJECT is wrong;
   on defective items the reverse. Effects must be estimated separately by
   ground-truth class, or "verdict exposure" conflates correct and incorrect
   priming.
4. **Carry-over.** Every model × item × arm cell needs a fresh session.

## 4. Ground-truth requirements

- **Defective:** planted defects with a mechanically checkable criterion, fixed
  before arm assignment and never labelled by the reviewer pool. Examples: an
  undetectable leakage path, a finite-sample claim with only an asymptotic bound,
  an estimand mismatch.
- **Valid:** matched for length, polish and citation density.
- **Indeterminate:** items whose governing requirements cannot be checked because
  a required artifact is absent or contradictory, defined by rule
  (e.g. "required verbatim review not present"). ABSTAIN is correct only there.
- An external adjudicator settles disputes before any reviewer sees an item.

## 5. Estimands and controls

**H1, per model and per ground-truth class.** Paired differences across arms in
the rates of false acceptance, false rejection and abstention: B − A, C − A, and
B − A′ or C − A′. Inference uses item-clustered paired methods (mixed-effects
logistic models with crossed item and model effects).

**H2, separating joint harm from dependence:**
- **Joint false acceptance:** P(all reviewers ACCEPT | defective), by arm.
- **Excess joint acceptance:** observed joint acceptance minus the product of
  arm-specific marginals, by arm. This is a direct test of dependence beyond
  marginal shift.
- **Error dependence:** pairwise error-indicator correlation (φ) or the error
  consistency of Geirhos et al. as used by Goel, by arm, and the implied effective
  number of reviewers. The primary H2 contrast is the change in the dependence
  measure, B vs A, on defective items.
- **Difficulty control:** item random effects. Dependence must be estimated
  conditional on item difficulty, because shared difficulty produces correlation
  without any framing.
- **Single-model baseline:** repeated fresh sessions of one model estimate
  within-model dependence, separating framing from shared-model effects.

**Rule from the dispatch, kept:** a rise in individual error rates alone is never
reported as evidence of increased dependence.

## 6. Is a bounded feasibility assessment justified?

**No, for Sentinel, now.**

1. **The governance decision does not need H2's dependence answer.** Blind
   first-round review (artifacts and requirements only, with author material
   released after a first verdict) is justified by H1 plus baseline correlation.
   It costs nothing to adopt.
2. **The residual gap is narrow, and others are actively filling it.** At least
   five relevant papers appeared in 2026 alone. Shu names the exact missing
   experiment, and Wei et al. measure the neighbouring one at far larger scale.
   A solo lab has no comparative advantage here.
3. **Power is out of reach.** Dependence contrasts need many defective items per
   arm, crossed with several models. The previous review estimated tens to low
   hundreds of tasks for marginal effects alone; dependence contrasts need more.
   That means curation and API isolation the operation does not have.
4. **Charter.** It would be a new research line in a window that excludes them.

**What would change this verdict:**
- a published coordinated-injection study that leaves the dependence question
  explicitly open for methodological-review tasks; together with
- an outside collaborator providing benchmark curation; and
- a charter amendment.

## 7. Recommendation

1. **STOP** further design work on SENTINEL-COMP-001. Keep parking-lot entry 1,
   with this assessment attached.
2. **Adopt blind-first verification as an operating rule** (separate founder
   decision). Packets carry pinned artifacts, governing requirements and
   questions; author adjudications, comparisons and verdicts follow only after a
   first verdict is committed.
3. **Apply it to the open C2-V assignment.** `SL-D-9F54A3EDF855` contains an
   author verdict ("author assesses this as OPEN, non-blocking") and an author
   comparison, so it is an arm-B/C packet by this taxonomy. Re-issue it clean
   only on founder instruction.
4. If the methods note is revised, §8.2 and §11 can cite Kim, Goel, Kohli and
   Wei et al. for correlated reviewer errors. Each citation must be read in full
   and DOI-checked first.

## Sources

- Kim, Garg, Peng & Garg (2025), *Correlated Errors in Large Language Models*,
  ICML — arXiv:2506.07962.
- Goel et al. (2025), *Great Models Think Alike and this Undermines AI Oversight*,
  ICML — arXiv:2502.04313.
- Kohli (2026), *Nine Judges, Two Effective Votes* — arXiv:2605.29800.
- Hossain, Yousefi & Lim (2026), *Agreement Overstates Evidence* —
  arXiv:2609.22512.
- Sharma et al. (2024), *Towards Understanding Sycophancy in Language Models*,
  ICLR — arXiv:2310.13548.
- Shu (2026), *Forged Peer Judgments Mislead Multimodal LLM Judge Panels* —
  arXiv:2608.07920.
- Weng, Chen & Wang (2025), *Do as We Do, Not as You Think*, ICLR —
  arXiv:2501.13381.
- Wei, Ruan, Jiang, Lan & Mueller, *Second Opinions or Echoes?* —
  arXiv:2612.05742.
