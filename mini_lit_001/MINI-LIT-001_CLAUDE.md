# MINI-LIT-001 (Claude part): technical comparison of TRX-001 MINI-008 to 011 with prior literature

Bounded review, 16 Dec 2026. No experiments. HFX-001 STOP. Activation NONE. This covers Claude's assignment only. The independent search for competing explanations (Gemini), the synthesis and significance call (GPT) and the decision on further attention (founder) are left open.

## Bottom line

Every component of the MINI-008 to 011 result is established science, and the combination follows from elementary principles. A learned compensation that reverses under a change in the input–target relationship is concept shift. Transfer that leaves a model worse than it would be without the transferred part is negative transfer. Repairing it by refitting the small part of a model where the shift lives is standard in econometric forecasting, clinical prediction and deep learning.

The bounded search found no paper that reports the specific combination: a delayed-feedback observer whose learned anti-phase compensation flips sign and overshoots when regime persistence lengthens, tested with deployable remove, reverse and refit interventions. Because the mechanism is close to a textbook consequence of least squares and lagged correlation, I would not claim it as a discovery. What the campaign shows is that the team's process independently reproduced known science, quantitatively and under strict controls. That is real evidence of research capability, but it is not novelty.

## Where the findings sit

### Prior demonstrations of the combination (question 1)

The phenomenon has a standard name. The dataset-shift taxonomy separates covariate shift (inputs move), prior-probability shift and concept shift (the input–output relationship changes) ([Moreno-Torres 2012](https://doi.org/10.1016/j.patcog.2011.06.019) (not read in full)). MINI-009 to 011 sit squarely in concept shift: the RH marginal barely moved (SD ratio 1.04 to 1.08) while ρ(RH, u) went from about −0.17 to +0.38. Adapting to such changes is the subject of a large concept-drift literature ([Gama 2014](https://doi.org/10.1145/2523813) (not read in full)).

Two neighbouring literatures supply the other ingredients:
- **Delay.** Stream-learning work treats labels that arrive late ("verification latency") as a distinct setting ([Grzenda 2019](https://doi.org/10.1007/s10618-019-00654-y) (not read in full)). There, though, the delay limits when a model can be updated. In our design, the delayed residual is itself a feature, which is a different role.
- **Harmful transfer.** When knowledge carried from a source domain makes target performance worse than learning without it, that is negative transfer, which has been formalized and studied ([Wang 2019](https://doi.org/10.1109/cvpr.2019.01155) (not read in full)).

Finance offers the closest real-world analogue of a predictor whose sign depends on regime and horizon:
- Time-series momentum persists for one to twelve months and partially reverses over longer horizons ([Moskowitz 2012](https://doi.org/10.1016/j.jfineco.2011.11.003) (not read in full)).
- Momentum strategies suffer infrequent, partly forecastable crashes in panic states ([Daniel 2016](https://doi.org/10.1016/j.jfineco.2015.12.002) (not read in full)).

These are empirical market findings, not mechanism experiments, and they carry no implication for HFX-001.

The searches found no paper combining all four elements: a delayed observer, anti-phase exploitation at one persistence, a sign flip with overshoot at another, and intervention-level comparison. That is the result of a bounded search across two engines and an ML corpus, not proof of absence. Given how directly the effect follows from first principles (question 4), it has very probably been noticed before in forecasting or control under other names. That is why Gemini's independent search matters.

### Reversal versus removal (question 2)

No study surfaced that compares, as two interventions, inverting a learned component against deleting it. The closest framework is model updating in clinical prediction. There, a transported model's linear predictor is recalibrated by re-estimating its intercept or slope, and parsimonious recalibration is generally preferred over fuller re-estimation unless validation samples are large ([Steyerberg 2004](https://doi.org/10.1002/sim.1844) (not read in full)). Simple recalibration improved calibration about as much as more extensive revision ([Janssen 2008](https://doi.org/10.1016/j.jclinepi.2007.04.018) (not read in full)).

Seen through that lens, our three arms are slope recalibrations of one sub-predictor at fixed values:
- removal is slope 0;
- reversal is slope −1;
- the retrospective s* is the slope estimated on test data;
- arm D re-estimates the sub-predictor's four coefficients on training rows.

That reframing explains the result rather than adding to it. With s* near −2.4 to −2.9 and an error curve that rises on either side of s*, slope −1 lies closer to the optimum than slope 0. Reversal must therefore beat removal, as the MINI-010 design already noted when it declined to treat the ordering C < B < A as an independent prediction. The ladder bears this out: MAE falls monotonically all the way to the grid edge at s = −2. The reversal-versus-removal comparison is a clean, well-measured consequence of s* being strongly negative. It is not a separate finding.

### Localized recalibration (question 3)

Refitting a small, well-chosen part of a model after a shift is established practice in at least three fields, and our 91 to 94% recovery fits that pattern:
- **Econometric forecasting.** Intercept corrections offset deterministic structural breaks. A correction is unbiased for a one-off intercept shift that predates the forecast origin, and it is paid for with higher forecast-error variance when nothing has changed ([Clements 1996](https://doi.org/10.1002/%28sici%291099-1255%28199609%2911:5%3C475::aid-jae409%3E3.0.co;2-9)).
- **Clinical prediction.** Recalibration and limited revision are the default responses to poor transport (question 2).
- **Deep learning: last layer.** Retraining only the last layer of an ERM-trained network on a small group-balanced set reached 92.9% worst-group accuracy on Waterbirds, matching methods that retrain the whole model ([Kirichenko 2023](https://doi.org/10.48550/arXiv.2204.02937)). Last-layer retraining on target data can be very effective because the needed features are often already learned ([Rosenfeld 2022](https://doi.org/10.48550/arXiv.2202.06856) (not read in full)).
- **Deep learning: chosen layers.** The best layers to tune depend on where the shift lives. For output-level shifts, tuning only the last layer beat full fine-tuning on CelebA by about 4 points ([Lee 2023](https://doi.org/10.48550/arXiv.2210.11466)).

Our case is the low-dimensional version of Lee's principle. The shift lives in the RH-to-residual relationship, so refitting the four RH coefficients recovers nearly all of the retraining gain.

The one feature here that these papers describe less directly is the attribution trap. Our refit also absorbed most of the baseline drift: P8 failed, with a remainder of 0.04 to 0.06 min against a baseline shift of 0.23 to 0.27. Clements and Hendry's intercept corrections likewise offset breaks whatever their source. Their bias-for-variance trade is the forecasting analogue of "recovery is not attribution". The MINI-011 note already handles this correctly.

## Explanations and method

### Governing mathematical principles (question 4)

Two standard principles appear to account for the whole pattern. Their application here is my own reasoning, not taken from a cited source.

**The learned coefficient tracks the association it was trained on.** A one-regressor least-squares slope is the covariance divided by the regressor's variance; LAD behaves analogously. If the variance of RH stays roughly constant (it did) and its correlation with the target residual changes from negative to positive, the optimal coefficient changes sign, and its magnitude scales with the ratio of the correlations. MINI-011's recorded correlations of RH with the latent state were about −0.18 at P120 and +0.36 to +0.38 at P480. That predicts a realised-to-learned response ratio of about −2.0 to −2.2. The observed s* is −2.4 to −2.9: the same sign and order, 10 to 40% larger. Three things can explain the gap:
- the correlations are against the latent state, not the model residual;
- the fit is LAD, not least squares;
- the RH block was fitted jointly with other terms (recorded coupling −0.07).

That consistency check costs nothing and ties MINI-008's mechanism to MINI-011's outcome. It has not been tested formally.

**The correlation flip follows from the dynamics of a delayed observation of an alternating state.** For a two-state process with memoryless (exponential) dwell times, the autocorrelation decays monotonically and never turns negative. MINI-008 used gamma(4) dwells, which make switching more regular. A state observed about one dwell earlier then tends to be the opposite state. That gives a negative correlation when delay plus memory is comparable to the dwell (P120) and a positive one when dwells are much longer (P480). Renewal theory gives the autocovariance of such non-exponential alternating processes. A closed-form check against the MINI-008 settings would confirm or refute this account without any experiment.

**The decomposition itself has a modern formal treatment.** DISDE splits a performance drop into three parts:
- harder examples becoming more frequent;
- a change in the label-given-features relationship on shared support;
- examples rare or unseen in training.

It estimates these by reweighting with a domain classifier ([Cai 2026](https://doi.org/10.1287/opre.2023.0217)). One of its case studies found that a domain-adversarial method shrank the covariate part but inflated the relationship part. Our permutation null (Z) and marginal-matching arm (Q) are intervention-based, single-feature analogues of the same idea. They are not a new decomposition.

### Methodological distinctiveness (question 5)

The individual safeguards are established:
- **Planted-mechanism fixtures.** These are parameter and model recovery. Simulate with known truth, refit, and check that the truth comes back; for competing models, build a confusion matrix of which model fits data generated by which. Do this before trusting fits to real data ([Wilson 2019](https://doi.org/10.7554/eLife.49547)). Our fixtures F1 to F8 and the 38,016-case truth table are model recovery applied to a classifier of mechanisms.
- **Preregistration.** It exists in machine learning but is rare. NeurIPS ran pre-registration workshops in 2020 and 2021 ([workshop page](https://neurips.cc/virtual/2021/workshop/21885)), and a lightweight pre-registration template for predictive modeling has been proposed ([Hofman 2023](https://doi.org/10.48550/arXiv.2311.18807) (not read in full)).

What looks uncommon is the combination applied to a small synthetic mechanism study:
- deployable interventions kept separate from retrospective diagnostics by information set;
- control-gated precedence that blocks any class when a control fails;
- a single-attempt validation ledger published before evaluation;
- digest-bound reports;
- pinned environments;
- verification by a different model before a single launch.

I found no published protocol that bundles these. Each element is standard somewhere, though, so the contribution is a worked process example, not a methodological invention.

## Significance and open items

### What this means

The campaign independently reproduced established results:
- concept shift reversing a learned compensation;
- negative transfer;
- targeted recalibration recovering most of the loss.

It did so quantitatively, replicated on fresh seeds, under preregistered rules. That supports GPT's point that reproducing known science validates the team's research capability. The defensible novelty is narrow:
- a clean synthetic case that ties a persistence-dependent sign flip to delayed feedback;
- a simple quantitative regularity (s* ≈ the ratio of correlations);
- the verification process itself.

None of this is a new phenomenon.

### Reserved for others

- **Gemini (independent search).** The most useful targets, where the effect may already be described under other names:
  - delay-induced phase inversion in feedback control;
  - aliasing in signal processing;
  - forecasting under structural breaks and with stale predictors;
  - tracking behaviour of adaptive filters.
- **GPT.** Synthesis and significance call.
- **Founder.** Whether this deserves further attention.

### Open checks needing no experiment

- A closed-form autocorrelation calculation for the MINI-008 gamma(4) alternating process at the configured delay and memory, to confirm the sign-flip account.
- Formal comparison of s* with the correlation ratio, using residual (not latent-state) correlations from the published evidence.

Coverage: No general paper index was connected (OpenAlex, Consensus and Elicit were not), so the search used web search and the Lacuna ML corpus, and the econometrics and control literatures were searched only lightly. Cai 2026, Kirichenko 2023 and Lee 2023 came to me as Lacuna's summary of their full text, and Clements 1996 and Wilson 2019 as a fetch tool's account of theirs, not the papers' own text, so check an exact number against the paper before reusing it. Preprints from the last few weeks may be missing; I can search arXiv directly if you need them.
