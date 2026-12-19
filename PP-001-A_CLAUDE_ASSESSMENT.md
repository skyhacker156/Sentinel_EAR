# PP-001-A — Research admission assessment: partial predictability under incomplete information or computation (Claude)

Sentinel Labs / Subutai / PP-001-A · 18 December 2026 · Documentary assessment only.

- No implementation, experiments, data acquisition, paid resources or financial execution. Activation NONE.
- **MARKET single-session sequence: CLOSED** (MARKET-004 through MARKET-012; see `returns/market-012-e/`). No further studies on the 17 December IEX tape.
- **MINI closure and HFX-001 economic STOP preserved.**
- Branch `claude/pp-001-a`, from `3ce8d3c`.

## 0. What the earlier work already establishes

The four prior lines are the same question in different clothes: when can something be said about a future without knowing which future occurs?

| Line | What it showed about partial predictability |
|---|---|
| **OBS-004-C** (`aa23379`) | Three statements can be separated exactly. An action can be: admissible under some law with the given support; the winner for every realization; or eliminated only under the full generator law. Support-level information (S) and pending ages (P) were *equivalent* for elimination; the probabilistic case stayed open. Distinguishing statements by the information they need is decisive. |
| **BND-003-A-C** (`523fb49`) | A claim about the future ("no departure before D") holds **iff** the earliest attainable time over **all compatible continuations** is ≥ D. One attainable counterexample refutes it. Sufficient bounds can confirm, but failing them proves nothing. At zero slack, any input uncertainty (staleness, an unverified floor, timestamp precision) refutes the claim. The admissible set (eligible substitutes) is usually unobservable at hubs. |
| **TRX-001 / MINI-008–011** | The synthetic persistence-transfer line ended **SIGN-MISMATCH DOMINANT** and was closed. A mechanism imported from another domain did not carry its sign. |
| **MARKET-004–012** | In a market there is no known admissible set, so nothing can be *certified*; only statistical statements on one session were possible. The one strong "predictable property" (post-recovery outward moves) turned out to be the same episode continuing (one-sided IEX quote oscillation). "Recovery" was almost never sustained. |

**Lesson carried forward.** Certified statements about futures need two things the market never supplied:
- an explicit, **sound** description of the admissible continuations;
- **ground truth** that can check every certificate.

Without both, "predictability" claims degrade into retrospective association.

## 1. The six topics, briefly

1. **Predicting properties without trajectories.** This is well established. A coarse property φ of the future (outcome class, a bound, reachability of a set) can be decidable or cheap while the exact trajectory is not.
   - Coarse-graining can make computationally irreducible systems predictable at the coarse level ([Israeli & Goldenfeld 2004](https://doi.org/10.1103/PhysRevLett.92.074105), not read in full).
   - Proof-number search proves game values without enumerating principal variations ([Allis et al. 1994](https://doi.org/10.1016/0004-3702%2894%2990004-3), not read in full).
   - Checkers was solved weakly, i.e. its value was proven without strongly solving every position ([Schaeffer et al. 2007](https://doi.org/10.1126/science.1144079), not read in full).
   - The converse limit: for programs in general, non-trivial semantic properties are undecidable ([Rice 1953](https://doi.org/10.1090/S0002-9947-1953-0053041-6), not read in full). Sensitive dependence limits trajectory prediction in chaotic systems ([Lorenz 1963](https://doi.org/10.1175/1520-0469%281963%29020%3C0130:DNF%3E2.0.CO;2), not read in full).
2. **Decision invariance across admissible continuations.** A decision is invariant when its ranking holds on every admissible continuation. Four established forms:
   - **Game search:** a move is provably best once its pessimistic bound is at least every rival's optimistic bound. This is the stopping rule of B* ([Berliner 1979](https://doi.org/10.1016/0004-3702%2879%2990003-1), not read in full).
   - **Verification:** "on all paths" properties in temporal logic, checked by model checking ([Clarke, Emerson & Sistla 1986](https://doi.org/10.1145/5397.5399), not read in full), and bounded variants ([Biere et al. 1999](https://doi.org/10.1007/3-540-49059-0_14), not read in full).
   - **Decision theory:** robust MDPs ([Nilim & El Ghaoui 2005](https://doi.org/10.1287/opre.1050.0216), not read in full).
   - **Value of information:** information has value only when it can change the decision ([Howard 1966](https://doi.org/10.1109/TSSC.1966.300074), not read in full).

   OBS-004's "winner for every realization" is exactly this invariance.
3. **Justified elimination of possible futures.** Elimination is justified only by a sound bound:
   - alpha–beta cut-offs ([Knuth & Moore 1975](https://doi.org/10.1016/0004-3702%2875%2990019-3), not read in full);
   - proof and disproof numbers (Allis 1994);
   - conspiracy numbers, i.e. how many leaves must change to change a decision ([McAllester 1988](https://doi.org/10.1016/0004-3702%2888%2990019-7), not read in full);
   - BND-003's earliest-attainable-time condition.

   Heuristic pruning (forward pruning, MCTS sampling; [Kocsis & Szepesvári 2006](https://doi.org/10.1007/11871842_29), not read in full) eliminates futures **without** justification. Its decisions are estimates, not certificates.
4. **Information and computation for prospective certification.** A certificate that φ holds on every admissible continuation needs all of:
   - (a) a sound over-approximation of the admissible set, from the information available at T;
   - (b) a sound procedure that decides φ on it within budget;
   - (c) for decisions, a separation margin between actions.

   Weakening (a) gives probabilistic statements, which need a law: OBS-004's open case. Conformal prediction gives distribution-free coverage under exchangeability ([Vovk, Gammerman & Shafer 2005](https://doi.org/10.1007/b106715), not read in full), but that is coverage, not certification. Weakening (b) means bounded search, whose deeper results need not be better: game-tree pathology ([Nau 1983](https://doi.org/10.1016/s0004-3702%2883%2980011-3), not read in full).
5. **Finite games as controlled environments.** Chess is the classical testbed ([Shannon 1950](https://doi.org/10.1080/14786445008521796), not read in full). Small endgames can be solved exactly by retrograde analysis ([Thompson 1986](https://doi.org/10.3233/icg-1986-9302), not read in full). This gives what the market lacked:
   - a complete admissible set (the legal moves);
   - **exact ground truth** for every position;
   - a controllable computation budget.

   3-piece endings (KQK, KRK, KPK) can be solved from scratch in our own code, with **no data acquisition**. Public tablebases would be an independent cross-check, but downloading them is acquisition and is not authorized here.
6. **Competing formulations.** The literature already covers this ground thoroughly:
   - worst-case: model checking, robust optimization, game search with proofs;
   - probabilistic: Bayesian decision, value of information;
   - distribution-free: conformal prediction;
   - sampling with fixed confidence: best-arm identification and MCTS;
   - coarse-graining: computational irreducibility.

   **No formulation here is new.** What Sentinel could contribute is careful measurement in a setting with exact truth, not new theory.

## 2. Candidate questions (at most three)

**Shared environment.** 3-piece chess endgames (KQK, KRK, KPK), solved exactly by our own retrograde analysis. Values are win, draw or loss, from the side to move, under perfect play.

**Shared soundness rule.** Any certificate contradicted by the ground truth is a bug, and stops the study immediately.

### Q1 — Decision before value

**Question.** In exactly solved 3-piece endgames, with a sound bounded search (proof-number style, node budget N), how often is a value-preserving move *certified* (its proven lower bound ≥ every alternative's proven upper bound) at a smaller budget than the root value itself? How does the budget ratio N_decision / N_value behave?

- **Prior art:** the B* separation rule (Berliner 1979); proof-number search (Allis 1994); conspiracy numbers (McAllester 1988).
- **Potential novelty: low.** At most, a clean measurement of the decision-before-value gap on exactly solved endgames as a function of budget. I did not search exhaustively, so the first step must be a targeted literature check.
- **Ground truth:** exact values and the set of value-preserving moves for every position, from our retrograde solution.
- **Measurable outcomes:**
  - share of positions with N_decision < N_value, and the distribution of the ratio;
  - certification rate at fixed budgets (10³, 10⁴, 10⁵, 10⁶ nodes);
  - false certificates, which must be 0.
- **Minimum experiment:** solve KQK, KRK and KPK. Sample 1,000 non-terminal positions, stratified by value and fixed by seed. Run one sound search procedure, frozen in advance, with the four budgets. Single-threaded, CPU only, no external data.
- **Decisive STOP conditions:**
  - (i) the literature check finds this quantity already reported on solved endgames: reclassify as replication or internal validation, and claim no novelty;
  - (ii) the solver's position counts disagree with any published count we can cite;
  - (iii) any false certificate;
  - (iv) decision and value are certified at the same budget in more than 90% of positions: the gap is negligible, so answer "no" and close;
  - (v) the experiment needs anything beyond 3-piece endings or more than a few CPU-hours.

### Q2 — Property before trajectory

**Question.** For the same positions, how much less computation does certifying the outcome class need than identifying one complete optimal trajectory (a value-preserving line to the end), and does the gap grow with distance to conversion?

- **Prior art:** proof-number search and game solving (Allis 1994; Schaeffer et al. 2007); coarse-graining (Israeli & Goldenfeld 2004); retrograde depth metrics (Thompson 1986).
- **Potential novelty: very low.** That proofs are cheaper than full lines is expected and largely implicit in the solving literature.
- **Ground truth:** the retrograde solution's values and depth-to-mate or depth-to-conversion.
- **Measurable outcomes:** N_value and N_trajectory per position, their ratio, and the trend against the exact depth.
- **Minimum experiment:** as Q1, adding a line-extraction procedure.
- **STOP:** the ratio's trend is already established; or the trajectory requirement collapses to "replay the tablebase", which makes the question trivial in solved endings.

### Q3 — Uncertified prediction quality versus budget

**Question.** For a fixed heuristic, uncertified bounded search, does agreement with exact values rise monotonically with budget across 3-piece endgames, or are there regions where more computation predicts worse (pathology)?

- **Prior art:** game-tree pathology (Nau 1983) and its later empirical studies in chess; conformal coverage (Vovk et al. 2005) for calibrated sets.
- **Potential novelty: low.** Pathology in real chess has been studied.
- **Ground truth:** exact values.
- **Measurable outcomes:** accuracy and calibration by budget and by depth to conversion.
- **Minimum experiment:** as Q1, with a heuristic evaluator.
- **STOP:** monotone everywhere (expected); or the result depends on the choice of evaluator, so that we would end up tuning it (optimization).

## 3. Recommendation: **Q1**, for internal validation, not novelty

Q1 is the only candidate that directly tests the logic Sentinel has been using in prose (OBS-004 invariance, BND-003 elimination) against **exact truth**, with a sound procedure, at negligible cost and no acquisition. Its value is to show that the certification reasoning behaves as claimed where it can be checked: no false certificates, and a measured gap between deciding and knowing the value. That value is internal. If the founder's criterion for admission is novel, publishable research, the answer is **STOP**: nothing here is likely to be new, and the literature check in Q1's first step will probably confirm that.

**Conditions of admission:**
- The founder states explicitly that the purpose is internal methodological validation.
- An implementation dispatch freezes the search procedure, budgets, sampling seed and STOP rules before any code runs.
- The scope is 3-piece endings only.
- Results are never transferred to market claims. Markets have no sound admissible set, which is exactly what MARKET-004–012 showed.

## Status and holds

MARKET single-session sequence closed. MINI closed. HFX-001 economic STOP preserved. Activation NONE.
