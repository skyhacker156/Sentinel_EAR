# FRONTIER-002-A — Open problem reconnaissance (Claude)

Sentinel Labs / Subutai · 21 December 2026. Reconnaissance only: no
implementation, simulation or experimental design. Activation NONE.

**Result: four candidates qualify. None is recommended for pursuit now.**

The decisive fact of this search is the landscape, not any one problem. From
October to December 2026, frontier-lab AI systems claimed resolutions of famous
open problems at a high rate, most of them unreviewed. They include:
- the Erdős–Rado sunflower conjecture (OpenAI preprint, 24 November);
- ω = 9/4 for matrix multiplication (OpenAI);
- subexponential factoring algorithms (Google, 25 November);
- a sub-√rank bound toward the log-rank conjecture (Google Gemini 4, 25 November,
  unreviewed).

An agentic system for ML-theory research has also published work on candidate 1.
Explicit, well-known open problems are therefore being swept by organizations
with orders of magnitude more compute. A resource-constrained group competing on
the same targets is at a structural disadvantage.

## 0. Basis and limits
- **Searches:** 10 web searches and 4 fetches, mostly abstracts, snippets and one
  blog post. Two primary PDFs could not be retrieved.
- **Claims marked *(memory)*** come from background knowledge and were not
  re-checked.
- **Status is as of the sources' dates.** Several cited claims are themselves
  unverified preprints.
- **Author:** Claude; not independently checked.
- **Charter:** SL-CHARTER-90D lists new research lines as a non-goal. This document
  opens none.

## 1. Differentially private PAC learning sample complexity (foundations of ML)
**Rank 1:** the best combination of significance and tractability.

- **Problem.** For a concept class C, what is the optimal sample complexity of
  PAC learning under approximate differential privacy? Is it close to VC(C), or
  can it be drastically larger?
- **Primary source.** Nissim, Stemmer and Tsfadia, *Invited Open Problem: Does
  Differential Privacy Make PAC Learning Much Harder?*, COLT 2026, PMLR
  336:7129–7135. Abstract read; full PDF not retrieved.
- **Established.**
  - Approximate-DP learnability is equivalent to online learnability, so to
    finite Littlestone dimension.
  - For finite C, O(log |C|) samples suffice for both DP and online learning.
  - Non-private learning is governed by VC(C), which can be far smaller than
    log |C|.
  - A lower bound of Ω(log* d) in Littlestone dimension d (course notes, from the
    Alon–Bun–Livni–Malliaris–Moran line).
  - Polynomial-time separation from online learning under obfuscation-type
    assumptions (Bun, Cohen and Desai, ALT 2024).
  - *(Memory)* the best upper bound is polynomial in Littlestone dimension.
- **Why it matters.** It decides whether privacy carries an intrinsic statistical
  price in the most basic learning model.
- **Restricted subproblem.** The authors note that for thresholds the
  log |C| versus VC gap is unavoidable for online learning, but say they have no
  evidence it is for DP. Either a natural class with VC dimension O(1) whose DP
  sample complexity provably grows with log |C|, or a proof that no such class
  exists, would be a decisive restricted result.
- **Obstacle.** DP lower bounds go through packing and fingerprinting arguments
  that do not separate VC from Littlestone structure cleanly, and the known
  Ω(log* d) bound is extremely weak.
- **Why Sentinel should not pursue it.**
  - It is the subject of an invited open problem at the field's main venue, held
    by specialists who built the existing theory.
  - An agentic AI system (VALG, arXiv 2608.13060) already reports work on it.
  - Sentinel has no differential-privacy track record.
  - Partial progress is publishable only at expert level.

## 2. Repairing the low-degree conjecture (information-theoretic limits of inference)
**Rank 2:** high significance, moderate tractability, and the target is still
partly definitional.

- **Problem.** The polynomial-time low-degree conjecture is false in its
  graph-valued form. Which natural additional condition makes low-degree failure
  imply computational hardness?
- **Primary sources.**
  - Mao, *The Polynomial-Time Low-Degree Conjecture is False*, arXiv 2607.20318
    (July 2026).
  - Wein, *Computational Complexity of Statistics: New Insights from Low-Degree
    Polynomials*, arXiv 2506.10748, a survey with an open-problem list.
  - Holmgren and Wein, *Counterexamples to the Low-Degree Conjecture*, ITCS 2021.
- **Established.**
  - Mao gives, for each fixed r ≥ 3, a permutation-invariant planted graph
    distribution whose small marginals are exactly uniform, yet a linear-time test
    distinguishes it after resampling.
  - Hsieh et al. (2026, cited there) show that under invariance to all coordinate
    permutations, vanishing low-degree advantage implies indistinguishability
    after noise.
- **Why it matters.** Low-degree analysis is the main predictive tool for
  statistical-computational gaps.
- **Restricted subproblems** (explicitly open in Mao):
  - (a) make the counterexample uniformly polynomial-time samplable, removing the
    advice;
  - (b) state natural assumptions that exclude efficiently detectable algebraic
    structure that survives resampling.
  - (a) has a decisive success or failure condition.
- **Obstacle.** (b) is partly a definitional choice. Whether a condition is
  "natural" cannot be settled by proof. (a) needs explicit algebraic
  constructions.
- **Why Sentinel should not pursue it.**
  - The community is active and expert.
  - Sub-problem (b) invites exactly the error BRIDGE and AR-MINI made: a
    well-specified condition that is trivially satisfied or vacuous.
  - Sentinel has no background in average-case complexity.

## 3. The log-rank conjecture (computational complexity)
**Rank 3:** the most significant of the four, and the least tractable.

- **Problem.** Is the deterministic communication complexity of every Boolean
  matrix polylogarithmic in its real rank?
- **Primary sources.**
  - Lovász and Saks (1988).
  - Sudakov and Tomon, *Matrix discrepancy and the log-rank conjecture* (2023;
    Math. Programming 2024).
  - Hambardzumyan, Lovett and Shirley, *The Log-Rank Conjecture: New Equivalent
    Formulations* (ECCC 2025; CCC 2026), which describes it as unsolved.
- **Established.**
  - Upper bound O(√r), removing Lovett's log factor.
  - Lower bound about (log r)², by Göös, Pitassi and Watson. A 2026 preprint by
    Song reports an improvement of the lower-order factor.
  - Equivalent to a quasi-polynomial relation between signed rectangle rank and
    partition number, and to a conjecture on cross-intersecting set systems.
  - **Unreviewed:** a Gemini 4 claim (25 November 2026) of an r^(1/2 − ε) bound,
    with ε = 5 × 10⁻⁶ and constants effective only for astronomically large r.
- **Why it matters.** It is a central open problem of communication complexity,
  with equivalent forms in graph colouring and combinatorics.
- **Restricted subproblem.** Check the unreviewed sub-√r claim. Or prove the
  signed-decomposition form for a structured class: XOR functions, AND functions,
  or bounded alphabet.
- **Obstacle.** √r is a known barrier for the discrepancy and factorization-norm
  methods. Known approaches for XOR functions have been refuted (2023).
- **Why Sentinel should not pursue it.**
  - It has been open for 38 years.
  - Frontier-lab systems are actively attacking it.
  - Checking the Gemini claim needs expert combinatorics and has no clear payoff
    for Sentinel.

## 4. The open Erdős problems (AI reasoning and mathematical verification)
**Rank 4:** the most tractable, the least significant per problem.

- **Problem.** The problems marked "Open" in Bloom's Erdős Problems database:
  individually precise, often elementary to state.
- **Primary source.** Feng et al., *Semi-Autonomous Mathematics Discovery with
  Gemini: A Case Study on the Erdős Problems*, arXiv 2601.22401 (2026).
- **Established.**
  - Of 700 "Open" problems evaluated, 13 were addressed: 5 by seemingly new
    solutions and 8 by finding existing ones in the literature.
  - The authors attribute these openings to obscurity rather than difficulty.
  - The "Open" label does not always reflect the literature.
  - Activity has since grown sharply. A 2026 survey tabulates more than a hundred
    AI-assisted entries by category.
- **Why it matters.** Each solution is a decisive, checkable result. Collectively
  the problems measure what AI-assisted mathematics can do.
- **Restricted subproblem.** Any single open problem, with a literature check
  first.
- **Obstacle.** Literature identification. An apparently new result is often
  already known, and AI systems risk "subconscious plagiarism".
- **Why Sentinel should not pursue it.**
  - Frontier labs sweep the database systematically.
  - The remaining easy problems are low-significance by design.
  - The main failure mode, mistaking obscurity for openness, is the same one that
    stopped BRIDGE, AR-MINI and FQ-001-B.

## 5. Computational scientific discovery: no candidate
No explicit unresolved problem in this category passed the screen. The open gap
the search does show is **verification of the AI-claimed results above.**
- The Navier–Stokes blow-up certificate had not been released as of 8 December.
- The factoring and sub-√r log-rank preprints are unreviewed.

That is an assessment task, not a research problem in the dispatch's sense. It is
recorded and not proposed.

## Ranking summary
| Rank | Candidate | Significance | Tractability | Decisive failure |
|---|---|---|---|---|
| 1 | DP PAC sample complexity | High | Moderate: restricted cases | Yes |
| 2 | Low-degree conjecture repair | High | Moderate: (a) concrete, (b) definitional | (a) only |
| 3 | Log-rank conjecture | Very high | Low | Yes |
| 4 | Erdős problems | Low each | High | Yes |

**Recommendation.** Do not open any of these. If the founder does choose one,
candidate 1's restricted subproblem is the best entry. Expect a low chance of
success against specialist and frontier-AI competition.

## Sources
- Nissim, Stemmer and Tsfadia, COLT 2026 — https://proceedings.mlr.press/v336/nissim26a.html
- Bun, Cohen and Desai, ALT 2024 — https://arxiv.org/abs/2402.11119
- VALG, agentic ML-theory system — https://arxiv.org/abs/2608.13060
- Mao, low-degree conjecture false — https://arxiv.org/abs/2607.20318
- Wein, low-degree survey — https://arxiv.org/abs/2506.10748
- Holmgren and Wein, ITCS 2021 — https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ITCS.2021.75
- Sudakov and Tomon — https://arxiv.org/abs/2311.18524
- Hambardzumyan, Lovett and Shirley — https://arxiv.org/abs/2510.02583
- Gemini 4 sub-√r claim (unreviewed) — https://vibemathed.com/problem/breaking-the-square-root-barrier-for-the-log-rank-conjecture
- Feng et al., Erdős case study — https://arxiv.org/abs/2601.22401
- Kalai, 9 December 2026 survey of claims — https://gilkalai.wordpress.com/2026/12/09/the-sunflower-conjecture-matrix-multiplication-factoring-large-girth-graphs-and-a-million-other-things/

All existing STOP conditions preserved.
