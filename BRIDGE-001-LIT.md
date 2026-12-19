# BRIDGE-001-LIT — Prior art for decision certification under delayed, possibly informative outcome availability (Claude)

Sentinel Labs / Subutai / BRIDGE-001 · 19 December 2026 · Documentary only. No data, acquisition, execution or email. Holds preserved; financial markets kept as a downstream application only. Activation NONE.

## Verdict

A narrow distinction survives. Every ingredient of the bridge problem is established on its own: informative-censoring sensitivity analysis, reporting-delay (nowcasting) models, conformal inference for censored survival times, conformal inference beyond exchangeability, sensitivity-model conformal inference, and conformal risk control with delayed feedback. What the search did not find is their composition: a finite-sample guarantee for a **discrete decision** (retain, remove, reverse) about **pending, partially observed** outcomes, where pending and released outcomes share an unobserved **common shock** and so are informative about each other but not exchangeable. That gap is modest and methodological. It justifies a design-only BRIDGE-001-B, not a claim of new theory.

## Three kinds of incompleteness

The bridge problem mixes three things that the literature treats separately, and BRIDGE-001-B must keep them apart.

### Pending outcomes and censoring

A unit that has started but not finished at the decision cutoff has an outcome known only to exceed its current age: right-censoring. Censoring at a fixed calendar cutoff is administrative, so given the unit's start time it is independent of the outcome. Informativeness enters through other routes: competing events that end follow-up for reasons linked to the outcome, or covariates that drive both. The classical answer when censoring may depend on the outcome is to index the dependence by an interpretable, unidentified parameter and report inference across its range ([Scharfstein 1999](https://doi.org/10.1080/01621459.1999.10473862); [Rotnitzky 2001](https://doi.org/10.1111/j.0006-341X.2001.00103.x)). This is the same move as the shift radius in DSM-001-A: the assumption is declared, not estimated.

### Not-yet-reported units and truncation

Delayed reporting is a different problem. A unit that has occurred but whose record has not yet arrived is missing entirely, not partially observed. Estimation from reported cases is then right-truncated, and the actuarial and epidemiological "occurred but not reported" literature models the delay distribution under that truncation ([Lawless 1994](https://doi.org/10.2307/3315826.n1); [Höhle 2014](https://doi.org/10.1111/biom.12194)). Delay distributions can themselves shift during an episode, which the nowcasting literature handles with time-varying delay models ([Höhle 2014](https://doi.org/10.1111/biom.12194)).

### Retrospective availability

A dataset published after the fact contains final values. A real-time decision can only be studied by reconstructing, from event timestamps, what would have been known at each cutoff. That reconstruction recovers censoring exactly, because start and end times are both recorded, but it cannot recover truncation or later revisions unless the original release times were archived. Monthly BTS on-time files are of this retrospective kind, so BRIDGE-001 can study censoring and common shocks faithfully and **cannot** study reporting delay or data revision.

## Guarantees available today

### Conformal inference with censoring

Distribution-free lower prediction bounds for censored survival times exist. They hold in finite samples under completely independent (Type I) censoring, and are approximately valid under conditionally independent censoring if either the censoring mechanism or the survival function is estimated well ([Candès 2023](https://doi.org/10.1093/jrsssb/qkac004)). Later work sharpens the cut-off choice ([Gui 2023](https://doi.org/10.1093/biomet/asad076)) and extends the approach to general right-censoring by imputing unobserved censoring times ([Sesia 2024](https://doi.org/10.48550/arXiv.2412.09729)). All of these keep a conditional-independence assumption on censoring. None indexes outcome-dependent censoring by a sensitivity parameter.

### Beyond exchangeability, and sensitivity models

Conformal coverage degrades gracefully when data are not exchangeable: the loss is bounded by weighted total-variation distances between the data and their swapped versions, and down-weighting older points controls it under drift ([Barber 2023](https://doi.org/10.1214/23-AOS2276)) (not read in full). Adaptive conformal inference gives long-run coverage under arbitrary distribution shift in online streams ([Gibbs 2021](https://doi.org/10.48550/arXiv.2106.00170)) (not read in full). Separately, robust weighted conformal inference achieves coverage for every distribution in a marginal-sensitivity set Γ around the observed one ([Jin 2023](https://doi.org/10.1073/pnas.2214889120); [Yin 2022](https://doi.org/10.1080/01621459.2022.2102503)), but it was built for unmeasured confounding of a treatment, not for censoring.

### From prediction sets to decisions, with delayed feedback

Conformal risk control extends the guarantee from coverage to the expected value of any monotone loss ([Angelopoulos 2022](https://doi.org/10.48550/arXiv.2208.02814)) (not read in full), and conformal decision theory controls the risk of decisions directly rather than through prediction sets ([Lekeufack 2023](https://doi.org/10.48550/arXiv.2310.05921)) (not read in full). Online conformal risk control with delayed and capacity-constrained feedback is a 2026 preprint ([Wang 2026](https://doi.org/10.48550/arXiv.2611.17059)) (not read in full); in it labels arrive late but complete. Learning-theoretic and bandit work treats labels that arrive after random delays and are censored beyond a window ([Chapelle 2014](https://doi.org/10.1145/2623330.2623634); [Vernade 2017](https://doi.org/10.48550/arXiv.1706.09186); [Gaikwad 2026](https://doi.org/10.48550/arXiv.2610.18935); [Shikuri 2025](https://doi.org/10.48550/arXiv.2510.04421)) (all not read in full), but it targets learning rates and regret, not certification of individual decisions.

## What remains open

The search found no method that does all four of the following at once:
1. certifies a discrete action rather than an interval or an average loss;
2. treats pending outcomes as censored (partially informative), not merely delayed;
3. bounds outcome-dependent censoring or competing events with a declared sensitivity parameter;
4. uses same-period released outcomes that share a common shock with the pending ones.

Item 4 carries the substance. Same-day released outcomes carry the shock's information but break exchangeability with the pending units. Earlier-day outcomes are exchangeable across days but miss the shock. Weighted and adaptive conformal methods trade recency for exchangeability in time series; whether that trade can be made, and audited, for certifying decisions on censored pending units within a shocked cluster is the open methodological question. It is the BTS-specific form of the question left by SL-KNOW-001-C and DSM-001-A-C1.

**Bound on novelty.** Each axis has close prior art, and absence from a targeted search is not proof of absence. The defensible framing is an applied-methods study: does any declared bridge certify more decisions than the remove-default at a fixed error ceiling, on real non-financial data?

Coverage: Methods for Barber 2023, Gibbs 2021, Angelopoulos 2022, Lekeufack 2023, Wang 2026 and the delayed-label learning papers were read from abstracts or introductions only, and the open-gap claim rests on targeted web searches, not a systematic review. Candès 2023, Sesia 2024 and Jin 2023 were read through automatic summaries of their full text, so check an exact condition against the paper before reusing it. Retraction status was not checked for the arXiv preprints.
