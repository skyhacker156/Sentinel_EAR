# FQ-002-B — Computational reliability amplification: foundational reduction (Claude)

Sentinel Labs / Subutai · 21 December 2026. Analytical only. Activation NONE.

**Verdict: STOP.**
1. At equal total computation, no multi-agent architecture beats an unrestricted
   single reasoner, because one reasoner can simulate the whole architecture
   (Lemma 1).
2. Against a *restricted* reasoner, amplification without new information is
   possible exactly when a sound check is affordable. That is established: Monte
   Carlo to Las Vegas amplification, program checking, and self-testing and
   self-correcting programs (Lemma 3).
3. Without a check, perfectly correlated errors cannot be amplified (Lemma 2).
4. Debate's advantage needs debaters stronger than the judge, which the
   equal-budget condition excludes.

The live residual, the obfuscated-arguments problem, lies outside the question's
frame, and well-resourced groups are working on it.

## 0. Basis and limits
- **FQ-002-A is not in the repository.** The question is taken from the dispatch.
- **Author:** Claude; not independently checked.
- **Literature:** two searches, read from abstracts and summaries. Items marked
  *(memory)* were not retrieved.
- **Charter:** SL-CHARTER-90D lists new research lines as a non-goal. This
  assessment opens none.

## 1. Four kinds of "information"
For a decision problem with input x and correct answer f(x):

| Term | Meaning | Who can change it |
|---|---|---|
| Information-theoretic availability | f(x) is determined by x. For a deterministic problem it always is | Nobody: fixed by the problem |
| Computational accessibility | f(x) can be computed within budget T | Algorithms and budget |
| External acquisition | New bits about the world, not functions of x | Measurement, oracles, other parties |
| Endogenous checkable consequences | Computing a checkable consequence g(x, y) of a candidate y | Computation only |

**Consequence.** Checking a candidate against x adds no information about f(x),
since availability is already complete. It can only make an answer *accessible*,
or make a wrong answer *detectable*, within budget. Any claimed amplification is
therefore a claim about computation, and must be judged at equal computation.

## 2. Model
- **Problem.** Decide f: {0,1}ⁿ → {0,1}, or output a function value. Outcomes:
  accept (with answer), reject, or abstain.
- **Error terms.** False acceptance (a wrong answer output), false rejection (a
  correct candidate refused), abstention and coverage (the share answered).
- **Reasoner.** A randomized RAM algorithm. Total budget T counts every
  generation, check, message and aggregation step.
- **Architectures.**
  - **A:** one reasoner.
  - **B:** m reasoners, outputs aggregated by a fixed rule that does not read x.
  - **C:** iterative debate, with agents exchanging messages over rounds.
  - **D:** structured falsification: generate candidates, then run a sound check
    of cost v and soundness error s.

## 3. Results

**Lemma 1 (single-reasoner simulation).** Suppose an architecture of m agents uses
total work T, exchanges L bits of messages over R rounds, and has a fixed
scheduler. One reasoner can reproduce its output distribution exactly in time
T + O(L + mR).
*Proof.* Run the agents in turn on one machine. Write each message into a buffer
the recipient reads, and draw each agent's random bits from the reasoner's own
random tape. Every step of every agent is executed once, and buffering costs
O(L + mR). The joint view of all agents, and hence the output, has the same
distribution. ∎

*Consequence.* B, C and D cannot strictly beat the best single reasoner at equal
budget, beyond O(L + mR). An "architectural advantage" is always relative to a
**restricted** class of single reasoners, for example one sample from a fixed
model with no self-check. If the class is closed under time-sharing composition,
the advantage disappears. The question is therefore well posed only once that
restriction is named.

**Lemma 2 (no amplification from correlated errors without a check).** Suppose the
aggregator sees only agent outputs, not x, as in B. Suppose that on a set E of
inputs every agent, under all of its randomness, gives the same wrong answer.
Then the aggregator errs or abstains on every x in E.
*Proof.* Define f′ to agree with f outside E and to equal the agents' common
answer on E. The agents' output distributions are the same under f and f′. The
aggregator sees only those outputs, so its behaviour is the same in both worlds.
On E, f and f′ differ, so an answer is wrong in one of them unless the aggregator
abstains. ∎

*Partial correlation* gives an intermediate bound governed by the dependence
structure, as in the classical analysis of majority voting with correlated
voters *(memory)*. Ensembles help only to the extent that errors are not fully
shared. That needs fresh randomness that decorrelates errors, not more agents
alone.

**Lemma 3 (sound checking gives soundness independent of correlation).** Let
candidates be generated at cost g, each correct with probability p, and checked
by a checker with soundness error s at cost v. Accept the first candidate that
passes, within k = T/(g + v) attempts.
- *False acceptance* ≤ k·s whatever the correlation between attempts (union
  bound), and ≤ s if the checker is perfectly sound for wrong answers.
- *Coverage* is 1 − (1 − p)^k only if the attempts' failures are independent.
  With correlated failures coverage is lower, and soundness is unaffected.
- *False rejection* is bounded by the checker's completeness error.

*Proof.* Each accepted wrong answer requires one checker failure; independence is
used only for coverage. ∎

**This is established.**
- Monte Carlo to Las Vegas amplification is standard *(memory)*.
- Program checking, which judges a program's output on each input separately, was
  introduced by Blum and Kannan.
- Self-testing and self-correcting programs, together with tester–corrector pairs,
  were introduced by Blum, Luby and Rubinfeld.
- A self-corrector turns a program that is correct on most inputs into one that
  is correct on every input with high probability.

That last point manufactures independent errors *endogenously*, by querying the
same program at random related inputs. It needs no external information, which
is exactly what the dispatch asks about. It is a 1990-era result.

## 4. Architectures compared at equal budget
| Architecture | Against an unrestricted reasoner | Against a restricted reasoner |
|---|---|---|
| A. Single reasoner | Reference | Reference |
| B. Static ensemble | No gain (Lemma 1) | Gains only from decorrelated errors; none if errors are fully shared (Lemma 2) |
| C. Iterative debate | No gain (Lemma 1) | Gains require the debaters to out-compute the judge; excluded by equal budget (below) |
| D. Sound falsification | No gain (Lemma 1) | Soundness guaranteed; coverage gains only where a check of cost v ≪ T exists (Lemma 3); established |

**Debate.**
- Irving, Christiano and Amodei (2018) formalize debate, under which a
  polynomial-time judge can, in principle, be allowed to decide much harder
  problems.
- Its value is that strong debaters supply computation the judge cannot do. If
  the debaters' computation is counted in the budget, Lemma 1 applies.
- In debate's own setting, existing protocols run into the obfuscated-arguments
  problem: a dishonest debater's efficient strategy can force an honest opponent
  to solve an intractable problem to win.
- Prover-estimator debate (Brown-Cohen, Irving and Piliouras, 2025) addresses
  this, but its results rely on a stability assumption.

## 5. Impossibility attempts and their outcome
1. **Architectural advantage at equal compute:** impossible (Lemma 1).
2. **Correlated errors, no check:** impossible (Lemma 2).
3. **Universal rejection:** trivially sound but has zero coverage. It is excluded
   by requiring a coverage bound, and Lemma 3's coverage term handles it.
4. **Hidden oracles:** a checker more powerful than the budget allows, or a
   correct reference answer, counts as external acquisition (§1, row 3). Excluded.

## 6. Residuals considered and not admitted
| Residual | Why not admitted |
|---|---|
| Obfuscated arguments without the stability assumption | Requires a compute gap between debaters and judge, outside the equal-budget frame. Actively studied by Google DeepMind and the UK AI Security Institute |
| Which functions have checkers much cheaper than computing them | Classical program-checking territory (Blum–Kannan; BLR; Goldwasser et al. on efficient checkers). Any open sub-question needs a primary-source check first and was not established here |
| Gain of falsification over a specific language-model sampler | An empirical property of one restricted reasoner, not a mathematical proposition. Excluded: no experiments |

No precise, unresolved and independent proposition survived.

## Sources (from searches; abstracts and summaries)
- Blum and Kannan, *Program correctness checking … and the design of programs
  that check their work* (1988; JACM 1995) — https://cerias.purdue.edu/apps/reports_and_papers/view/701
- Blum, Luby and Rubinfeld, self-testing and self-correcting (summarized) — https://www.cs.cornell.edu/info/people/ronitt
- Goldwasser, Gutfreund, Healy, Kaufman and Rothblum, efficient program checkers — https://eccc.uni-trier.de/report/2007/047
- Brown-Cohen, Irving and Piliouras, *Avoiding Obfuscation with Prover-Estimator
  Debate* (2025) — https://arxiv.org/abs/2506.13609
- Authors' summary of that paper — https://www.lesswrong.com/posts/8XHBaugB5S3r27MG9/prover-estimator-debate-a-new-scalable-oversight-protocol
- AAAI symposium discussion of debate and obfuscated arguments — https://ojs.aaai.org/index.php/AAAI-SS/article/download/42904/50464/47009

*Not retrieved:* Irving, Christiano and Amodei 2018 (cited through the above);
the ZPP/RP amplification texts; correlated-voter analyses.

All existing STOP conditions preserved. No implementation, simulation or data
acquisition.
