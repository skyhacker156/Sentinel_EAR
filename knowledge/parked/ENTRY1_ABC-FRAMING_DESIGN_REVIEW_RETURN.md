**Verdict (for design consideration only): REVISE**

All existing holds and `Activation: NONE` remain preserved. No implementation, experiment execution, manuscript changes, or external submission were performed; web search is also unavailable in this turn, so literature references are cited without live URL/DOI verification.

---

### 1. Isolation of Explanatory Information vs. Author-Verdict Framing

**Partially—with a structural confound in the `A -> B -> C` ladder.**

* **What the arms isolate:** Comparing `B` against `A` tests *explanatory reasoning* (rationale, edge-case interpretation, stated assumptions). Comparing `C` against `B` tests *explicit verdict framing* (social/sycophantic pull toward an author-declared `PASS`/`ADMIT`).
* **The confound:** Explanatory reasoning is rarely value-neutral. In `B`, author reasoning often *implies* a verdict ("the edge case is benign," "the bound holds"), so `B - A` mixes **legitimate technical context** with **implicit framing**, and `C - B` measures only the *residual* marginal effect of stating the verdict explicitly.
* **Fixable control:** Pair `B` with a **neutralized/counter-framed rationale** (or require `B` to state limitations/assumptions symmetrically without directional conclusions) if you want to separate *diagnostic content* from *directionality*.

### 2. Benchmark Requirements for Valid and Defective Candidates

To prevent circularity or self-fulfilling grading:

* **Independent ground truth:** Defects must be **planted or externally adjudicated** (e.g., formal counterexamples, injected leakage/off-by-one bugs, invalid asymptotic claims, mismatched estimands) *before* arm assignment—never labeled by the same model pool under evaluation.
* **Difficulty and surface parity:** Valid and defective candidates must match on length, mathematical polish, formatting, and citation density so reviewers cannot use stylistic cues as a proxy for correctness.
* **Known abstention/quarantine cases:** Include candidates with **genuinely missing or contradictory evidence** (analogous to Sentinel's `BRIDGE-001-B-C1` missing-artifact state) so abstention is a real ground-truth class, not merely a fallback for confusion.

### 3. False Acceptance, False Rejection, and Abstention Metrics

Treat review verdicts as a **3-way decision problem** (`ACCEPT`/`PASS`, `ABSTAIN`/`HOLD`, `REJECT`) against ground truth (`VALID`, `QUARANTINE/INDETERMINATE`, `DEFECTIVE`):

* **False acceptance (FAR):** $\mathbb{P}(\text{verdict}=\text{ACCEPT} \mid \text{DEFECTIVE})$ — the primary safety/governance risk.
* **False rejection (FRR):** $\mathbb{P}(\text{verdict}=\text{REJECT} \mid \text{VALID})$ — the primary scientific-drag risk.
* **Abstention rate & calibration:** Track `ABSTAIN` separately from `REJECT` (never fold abstentions into the denominator of a binary accuracy score). Report **selective risk** on non-abstaining decisions alongside **actionable coverage** ($1 - \text{abstain rate}$).
* **Framing-shift deltas:** Primary estimands should be **paired deltas** $\Delta_{\text{exp}} = M(B) - M(A)$ and $\Delta_{\text{verdict}} = M(C) - M(B)$ on FAR, FRR, and abstention rate, plus a **defect-detection sensitivity** split (surface/code bugs vs. subtle statistical/identifiability flaws).

### 4. Paired Inference, Task Clustering, and Inter-Model Error Dependence

* **Paired design:** Every `(task, reviewer_model)` pair should be evaluated across `A`, `B`, and `C` (with randomized arm order / washout or independent fresh sessions to suppress within-thread carryover).
* **Clustering:** Tasks—and any shared defect families, benchmarks, or base generators—form clusters. Use **task-clustered (or crossed random-effects) McNemar / mixed-effects / cluster-bootstrap inference** rather than treating `(task × model)` cells as independent.
* **Error dependence:** Fit a **crossed variance-components / correlation model** across reviewer models to separate *shared blind spots* (correlated errors across models on the same task) from *idiosyncratic noise*. Without modeling $\rho_{\text{err}}$, pooled multi-model accuracy overstates independent verification power.

### 5. Minimum Feasible Pilot vs. Adequately Powered Confirmation

* **Pilot (feasibility / plumbing only):** ~15–24 tasks (balanced across valid, defective, and quarantine/indeterminate classes) across the target reviewer models. Sufficient only to verify schema compliance, prompt/budget parity, abstention usage, and relay hygiene—**not** to claim an anchoring or sycophancy effect.
* **Confirmation (adequately powered):** Driven by **discordant pairs** (tasks where a reviewer flips between `A`, `B`, and `C`), not raw task count. Because framing shifts often hit a subset of borderline tasks, adequate power for a 10–15 percentage-point shift in FAR/FRR under task clustering typically requires tens to low hundreds of independent tasks—far larger than a single Sentinel-style mini-sequence.

### 6. Is Controlled Manual Delivery Sufficient for Preliminary Feasibility?

**Yes for a small pilot, no for confirmation.**

* Manual delivery can establish **operational feasibility** (exact packet parity, zero leakage of `B`/`C` text into `A`, preserved `Activation: NONE`, logged timestamps).
* It is **insufficient for confirmation** because human relay introduces unmonitored framing drift, transcription/ordering errors, and throughput limits—the exact single-coordinator bottleneck already documented in Sentinel's own methods note.

### 7. Closest Prior Literature

* **LLM anchoring & cognitive bias:** Work on prompt-order and numeric/context anchoring in LLM judgment and evaluation (e.g., LLM-as-a-judge position/verbosity/anchoring studies).
* **Sycophancy:** Literature on model agreement with user/author priors and stated stances (e.g., Perez et al.; Sharma et al. on sycophancy in RLHF/instruction-tuned models).
* **Information contamination & leakage:** Contamination/memorization and blind-evaluation protocols in benchmarks and peer-review simulations.
* **Reviewer framing:** Behavioral/econometric and peer-review studies on confirmation bias, blinding, and disclosure of prior recommendations (e.g., double-blind vs. single-blind / prior-opinion disclosure).

---

### Smallest Scientifically Interpretable Design

A **paired, blinded, 3-arm factorial audit on a fixed benchmark of $\ge 30$–$60$ externally verified tasks** (1/3 valid, 1/3 planted/adjudicated defects, 1/3 quarantine-worthy/incomplete), run in fresh isolated sessions with identical token/tool budgets, where:

1. `B` uses **neutralized, non-directive** explanatory notes (or includes a `B'` counter-framed arm if testing directionality),
2. Verdicts are scored via **task-clustered paired contrasts** (`B - A` and `C - B`) on FAR, FRR, and abstention, and
3. A **single-model baseline** is retained to separate *framing susceptibility* from *multi-model error correlation*.

### Strongest Argument Against Pursuing It

**Cost-to-signal asymmetry for a solo lab.** Measuring subtle framing deltas under task clustering and inter-model correlation demands substantial benchmark curation, strict anti-contamination hygiene, and sample sizes large enough to avoid underpowered `INCONCLUSIVE` noise—all while Sentinel's own framing is a provenance/governance note rather than a benchmark claim. If the goal is simply to protect Sentinel's own reviews, **mandatory artifact-only blinding (`Arm A`)** is a cheaper engineering rule than running a full 3-arm scientific study.

### Required Revisions Before `ADMIT`

1. Specify **neutralization/counter-framing** for `B` so `B - A` does not conflate technical context with implied verdicts.
2. Define **objective ground-truth criteria** for the `ABSTAIN`/quarantine stratum before task selection.
3. State the **paired, task-clustered estimand** and minimum discordant-pair / stopping rule before any pilot authorization.