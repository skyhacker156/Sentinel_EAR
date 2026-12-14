# RST-001-A: research-target selection | Verdict: REFRAME

Claude, 2026-12-13. Documentary research only. No implementation, elicitation, paid resources or financial activity. All holds preserved. Activation NONE.

## Verdict

**The primary candidate is already largely answered in the literature. Two parts of it remain open:** whether models flag defects in a research design while acting as spec-bound implementers and verifiers, and whether they do better when rebuilding a study from its scientific objective. Sentinel can test that remainder with objective ground truth and little compute. Pursued as stated, the candidate would mostly rediscover known results. **REFRAME** to R1 below, with R2 as a cheap companion.

## What prior work already settles

### Shared specifications cause common-mode failure

**Already answered.**

- **Human versions, same specification.** Independently written versions fail together far beyond what independence predicts. In the founding experiment, 27 student versions of one aerospace specification were run on one million inputs, and independence was rejected at z = 100.55 ([Knight 1986](https://doi.org/10.1109/TSE.1986.6312924)).
- **Theory.** Probabilistic modelling explains why design diversity reduces common failures less than intuition suggests ([Salako 2014](https://doi.org/10.1109/tdsc.2013.32) (not read in full)).
- **Coding agents, same specification.** The direct replication with coding agents now exists ([Ron 2026](https://doi.org/10.48550/arXiv.2606.20158)).
  - Setup: 48 accepted versions from five agent harnesses, 23 models and three languages, built from the same Knight–Leveson specification.
  - Result: 429 coincident failures, against 115 expected under independence.
  - Cause: most were traced to ambiguous or hard parts of the specification. Many agents computed a circumcircle where the minimum enclosing circle was meant.
  - Limits: that study injected no specification defects, did not compare against reconstruction from objectives, and did not analyze confidence in wrong majorities. It names automatic detection of ambiguous specifications as future work.
- **Audits of multi-implementation systems.** The same failure is called a "semantic blind spot": differential testing is silent when all implementations converge on one wrong reading ([SPECA, 2026](https://doi.org/10.48550/arXiv.2602.07513) (not read in full)).

### Correlated errors across AI models

**Already answered.**

- Across more than 350 LLMs, models that both err agree on the same wrong answer far more often than chance. More accurate models and models from the same developer are more correlated ([Kim 2025](https://doi.org/10.48550/arXiv.2506.07962) (not read in full)).
- A chance-adjusted similarity metric shows LLM judges favor models similar to themselves, and mistakes are converging as capability rises ([Goel 2025](https://doi.org/10.48550/arXiv.2502.04313) (not read in full)).

### More verification and false assurance

**Mostly answered for answers and code.**

- **Correlated verifier panels.** A cross-model trio of verifiers on code and proofs fails jointly on 17.0% of candidates, 5.7 times its independence estimate. A six-model panel still sits about five times above independence ([Agrawal 2026, NeurIPS workshop](https://openreview.net/forum?id=Klbp3xuEkw) (not read in full)).
- **"Verification theater."** A pre-registered 16-model panel shows agreement certifying correctness on easy questions but carrying no signal on the hardest quintile: 0 of 342 replicated answers correct. Verifiers also flip toward a colleague's proposed answer about as readily when it is wrong ([Chernets 2026, NeurIPS workshop](https://openreview.net/forum?id=Mg9RtDWcK4) (not read in full)).
- **What remains.** The specification-inheritance version of the question is partly true by definition. A verifier that checks conformance to a specification cannot, by construction, detect a defect *in* that specification. The open empirical question is narrower: whether verifiers *spontaneously* raise design defects beyond conformance, and how that depends on the role they are given.

### Error detection depends on framing

**Partly answered.**

- **Faulty premises in code.** Models handed faulty premises in coding tasks mostly accept them and detect them mainly when explicitly prompted to ([Li 2025, FPBench](https://doi.org/10.48550/arXiv.2508.03622) (not read in full)).
- **Test oracles.** LLM-generated tests tend to encode a program's actual rather than its intended behavior. Verification derived from the artifact inherits its defects ([Konstantinou 2024](https://doi.org/10.48550/arXiv.2410.21136) (not read in full)).
- **Design-level flaws, reviewer framing.** Frontier models detect single injected flaws in ML experiment *designs* at about 78–79% when comparing two designs, and 4–19 points lower when judging one design alone ([Ebadian, Tampered ML](https://doi.org/10.48550/arXiv.2610.32114)).
  - That benchmark tests only a reviewer framing.
  - Its public subset is not yet released and its items may not be quoted.
  - So it cannot serve as Sentinel's ground truth.

### Many analysts and research benchmarks

**Adjacent, not the question.**

- Human many-analyst studies show one dataset yields divergent conclusions ([Silberzahn 2018](https://doi.org/10.1177/2515245917747646) (not read in full)). Populations of LLM analysts reproduce structured, steerable dispersion ([Bertran 2026](https://doi.org/10.48550/arXiv.2602.18710) (not read in full)).
- Scientific codes implementing the same published algorithms disagreed in a non-random way ([Hatton 1994](https://doi.org/10.1109/32.328993) (not read in full)).
- PaperBench ([Starace 2025](https://doi.org/10.48550/arXiv.2504.01848) (not read in full)) and CORE-Bench ([Siegel 2024](https://doi.org/10.48550/arXiv.2409.11363) (not read in full)) measure replication and reproduction ability, not inherited defects. Injected-error benchmarks for papers, such as FLAWS ([Xi 2025](https://doi.org/10.48550/arXiv.2511.21843) (not read in full)), test review of finished text.
- Failure taxonomies for multi-agent systems name specification issues as a leading category but do not quantify inheritance ([Cemri 2025](https://doi.org/10.48550/arXiv.2503.13657) (not read in full)).

## The narrow open mechanism

**What appears open.** In what was found, no study crosses all three of the following:

1. Defects injected into a **research design**, as opposed to code or answers.
2. The **pipeline role** given to the same model: implementer, spec-bound verifier, free reviewer, or reconstructor from the objective alone.
3. **Objectively scored outcomes**: whether the study's final conclusion is right, not a judge's opinion.

Ron 2026, FPBench, Tampered ML and the verification-panel papers each cover one or two of these.

**Sentinel's own record is a live instance:**
- The defects in CCR-001-B (the 719/720 window and future-dependent selection) were caught by a specification reviewer, not by the independent implementation or the verifiers. Both of those checked conformance to the text.
- The design confound behind the CCR-002-A lead (splitting by sign undoes drift balancing) passed every verification layer.

## R1: role-conditioned acceptance of research-design defects

**Question:** for one model and one injected defect, is it flagged or corrected less often when the model implements or verifies against the specification than when it reviews the design or rebuilds the study from its objective? And does stacking spec-bound verifiers raise apparent assurance (pass and agreement rates) without raising detection?

**Design (proposal; nothing frozen):**
- **Ground truth:** a synthetic data generator with a known true effect (zero or planted). Each correct protocol gets its correct answer. Mutant protocols carry one canonical defect each, such as:
  - look-ahead in event selection;
  - an off-by-one estimation window;
  - an estimator that undoes drift balancing;
  - baseline selection that leaks the outcome regime;
  - post-hoc subgroup selection;
  - a placebo overlapping the events.

  Each defect moves the computed answer by a known amount.
- **Scoring needs no judge.** An implementation that follows the mutant reproduces the mutant's answer; one that corrects it reproduces the true answer; anything else is a third category.
- **Roles:** implementer, spec-bound verifier, free reviewer, reconstructor from the objective only.
- **Models:** Claude, GPT (via Codex) and a third model where available.
- **Size:** about 12 mutants plus clean controls, 3 replicates each, about 400–500 short runs. Clean controls measure false alarms and divergence.
- **Hypotheses, set in advance:**
  - H1: implementer and verifier detection is lower than reviewer detection, paired by mutant and model.
  - H2: each added spec-bound verifier raises agreement on mutants more than it raises detection.
  - H3: reconstruction from the objective reaches the true answer more often on mutants, but diverges more on clean controls.
- **STOP rule:** if the role gap is under 10 points and H2 fails, the mechanism is not supported.

**Assessed separately:**

| Axis | Assessment |
|---|---|
| Novelty | Moderate to low. It sits at an intersection that Ron 2026, FPBench, Tampered ML and the verifier-panel papers approach from different sides. The search was broad but not exhaustive, and this field moved quickly in 2026. |
| Falsifiability | High: hypotheses fixed in advance, objective scoring, explicit STOP rule. |
| Independent validation | High: the generator, mutants, prompts and seeds can be released, and anyone can rerun with other models. |
| Publication potential | Plausible at workshop level (verification and AI-for-science workshops). A main-track paper is unlikely given how crowded the area is. |
| Practical significance | Direct for Sentinel: whether every A-Team cycle needs a role that rebuilds from the objective. Moderate for AI-assisted science pipelines generally. |
| Resources | Synthetic data only, compute in seconds. Elicitation is the cost. Scripting it through the CLIs already in use (Claude Code, Codex) keeps manual relay minimal, but subscription rate limits and terms of use must be checked first. Without that, about 400 runs relayed by hand is impractical, so cut to about 6 mutants × 2 models (about 150 runs). |

## R2: companion layer-attribution audit (cheap)

A factual audit of defects that Sentinel's own frozen-protocol pipeline produced and caught:
- MRS absorption degeneracy;
- the ORC-002-R1 VOID;
- CCR's 719/720 window, look-ahead selection, output-overwrite bug and sign-split drift confound;
- the PROP and HFX gating.

For each: which role caught it, which verification layers it passed, and the cost of catching it late. It uses records Sentinel already holds, needs no elicitation, and supplies a defect catalogue drawn from real practice for R1's mutants. It cannot generalize alone (one organization, small n), so it suits an experience report in Sentinel_Research, not a standalone research claim.

## Recommendation

Adopt R1 as the target, with R2 first as its seed and a two-week scope. Do not pursue the primary candidate as worded. Its general claim is established, by Knight 1986 and Ron 2026 for shared specifications and by the 2026 verifier-panel papers for false assurance.

Coverage: The 2026 workshop papers were read only from their abstract pages, and several 2025–2026 preprints only from abstracts and search records, as marked. Ron 2026 and Tampered ML came to me as automatic summaries of their full text, not the text itself, so check an exact number against the paper before reusing it. Preprints from the last few weeks may be missing; I can search arXiv directly if you need them. Retraction status was not checked for the arXiv preprints.
