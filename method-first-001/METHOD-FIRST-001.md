# METHOD-FIRST-001 | Method-first frontier assessment under A6′

Sentinel Labs / Subutai / METHOD-FIRST-001 · Claude · 24 December 2026

**Founder disposition recorded.** AKR-10 is PARKED under its existing HOLD. Its latest record is
`claude/akr-10-lit-002` at `64b629a`.

**Scope.** No implementation, simulation, enumeration or expenditure. Activation NONE.

## Verdict: NONE

Each technique was tested against the five criteria: an established advantage; applicability not exhausted; a specific
unresolved proposition within reach; free, full primary sources; and a small, independently verifiable original
contribution. No technique passes all five within the existing resources: two CPU cores, no paid access and no
incremental expenditure.

| Technique | Established advantage | Unexhausted? | Specific proposition within existing resources? | Why it fails |
|---|---|---|---|---|
| **SAT with exact symmetry breaking and proof certificates** (DRAT/LRAT) | Strongest of the six. It has settled hard finite combinatorics with checkable certificates: Boolean Pythagorean triples, Schur number five, Keller's conjecture in dimension 7, and the empty hexagon in every 30-point set. Sources: arXiv:1605.00723, 1711.08076, 1910.03740, 2403.00737, all free. | Yes. Many small Ramsey-type and van der Waerden-type values remain open. | **No.** The open cases are open mainly because they need compute far beyond two cores; the cited resolutions used large clusters, by their own accounts. A small instance that fits existing resources would most likely already be solved. | Compute-bound. Fails criteria 3 and 5. |
| **Computational certificates for termination** (bbchallenge-style deciders, Coq-checked proofs) | BB(5) was settled with a formally checked proof. | Partly: there are holdout machines. | The holdouts are Collatz-like. That is the ANTIHYDRA obstruction. | Reopening would need new evidence. The ANTIHYDRA STOP stands. |
| **Algebraic and topological invariants** (Oliver and Smith fixed points) | KSS evasiveness for prime powers. | Yes. | AKR-10 | Already assessed. It is PARKED/HOLD and blocked on the journal text. |
| **Combinatorial obstructions** (flag algebras, Turán-type SDP bounds) | Many sharp density bounds. | Yes. | Open densities need large semidefinite-programming computations, and the primary sources are mixed between paywalled and free. | Compute-heavy and source-gated. Not assessed further. |
| **Partial computation and early certification** | Anytime-valid sequential testing. | Rate questions are settled. | FRONTIER-001: the sharp constant is open, with no analytical entry point. | The STOP (qualified) stands. |
| **Constructive counterexample generation** (local search, learned heuristics) | It has produced counterexamples to published graph-theory conjectures. | Yes. | A candidate would need a specific open conjecture, plus a free source that states it is still open. I did not verify one, and claiming one from absent search results is not allowed. | Unverified. It could be a future candidate with a proper literature check. |

## Recommendation (not a decision)

**[R] Stop frontier selection for this window.** This is the fourth selection pass today, after FRONTIER-SELECTION-001,
AKR-10 and ASSET-LEVERAGE. A6′ judges G2′ by completion, not by impact, and its checkpoint is 19 February 2027 for a
frozen, verified protocol.

**Fastest compliant path to a finished G2′ study.** Choose one of the parked, already-designed candidates and take it
through the A6′ discipline:
1. selection record;
2. protocol freeze;
3. independent verification of the design;
4. one run;
5. independent verification of the result.

MARKET-COUNTERPOSITION-001-A, a single historical SPY test, is the most completion-ready. It needs explicit founder
rulings on HFX-001 and on acquisition authorization.

The constructive-counterexample technique could be re-examined later, as a single literature-checked candidate.

**Sources.** The four arXiv records were checked through the arXiv API. Their findings are cited from their records,
not from full reads. Activation NONE.
