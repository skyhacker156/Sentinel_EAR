# FRONTIER-SELECTION-001 | Research-target selection under A6′

Sentinel Labs / Subutai / FRONTIER-SELECTION-001 · Claude · 24 December 2026

**Authority.** This assessment is made under SL-CHARTER-90D A6′, adopted at `c74e345`. It is the G2′ written
opportunity-selection record.

**Scope limits.** No implementation, acquisition, expenditure or execution. Activation NONE.

## Founder dispositions recorded by this dispatch

- **MARKET-15M-001: PARKED.** Its artifacts are preserved (`2dfed95`, `d07a69a`, `28dbbc3`), and it stays eligible as
  a G2′ candidate.
- **MARKET-COUNTERPOSITION-001-A: PARKED.** Its artifact is preserved (`cfa2bef`), and it stays eligible as a G2′
  candidate.
- **Review queue after this dispatch (2 of 3).**
  1. External readership for R4.
  2. Founder decision on this selection.
- **ACTIVE studies:** none.

## Verdict: ONE CANDIDATE — AKR-10. Low probability of resolution; admissible as a bounded first study.

Only one candidate meets all seven criteria. I return one rather than pad the list to three. AKR-10 is a precisely
stated, long-standing open case in query complexity, the theory of deciding a property without reading the whole input.
It matches the "prediction without full execution" theme. Its first step costs almost nothing.

I put the chance that a first study settles it at **well under 5%**. That is a judgement. The study's value under G2′
is a finished, verified, preregistered piece of work, not resolution.

## Candidate 1 — AKR-10: the evasiveness conjecture on 10 vertices

### 1. Exact unresolved proposition

**Definitions.**
- Let V be a set of 10 vertices. A graph property is a family 𝒫 of graphs on V that is closed under isomorphism.
- 𝒫 is **monotone** if it is closed under adding edges.
- 𝒫 is **nontrivial** if it is neither empty nor all graphs.
- 𝒫 is **evasive** if every deterministic adaptive algorithm that decides membership by queries "is uv an edge?" must,
  in the worst case, query all C(10,2) = 45 pairs.

**Proposition (AKR-10).** Every nontrivial monotone graph property on 10 vertices is evasive.

### 2. Closest established results

- **The prime-power case.** Kahn, Saks and Sturtevant proved the conjecture when n is a prime power, using fixed-point
  theorems for group actions on the property's simplicial complex
  ([Kahn, Saks & Sturtevant 1984](https://doi.org/10.1007/bf02579140), not read in full).
- **The six-vertex case.** The same paper covers n = 6, as Engström and later authors report.
- **A quadratic lower bound.** Rivest and Vuillemin proved the weaker Aanderaa–Rosenberg form, Ω(n²) queries
  ([Rivest & Vuillemin 1976](https://doi.org/10.1016/0304-3975%2876%2990053-0), not read in full).
- **Constraints on a counterexample at n = 10.** Engström described which vertex-transitive graphs a counterexample on
  10 vertices could contain (arXiv:math/0512421, not read in full). Angel and Borja derived Euler-characteristic and
  Oliver-group conditions for 2p vertices and applied them to n = 10 (arXiv:1603.04412, not read in full).
- **Non-monotone properties are different.** The smallest nontrivial nonevasive graph property has n = 5, and it is
  not monotone (arXiv:1303.5601).

### 3. Evidence that it remains unresolved

- Angel and Borja (2016) state that the ten-vertex case "is still unsolved".
- Two web searches on 24 December 2026 found no later resolution. The only recent related work found concerns infinite
  graphs (arXiv:2503.11798).

Absence from a web search is weak evidence. Step 1 of the falsification test below repairs this.

### 4. Consequences of resolution

| Outcome | Consequence |
|---|---|
| **Positive** (a proof for n = 10) | Settles the smallest open case of a conjecture open since 1973. The likely tool, a non-prime-power fixed-point argument, may extend to other n = 2p. |
| **Negative** (a nonevasive monotone property on 10 vertices) | Disproves the Aanderaa–Karp–Rosenberg conjecture outright. This is a major result in query complexity. |

### 5. Plausible initial approach

The approach is computational-topological and runs offline.
1. Encode a monotone property as an S₁₀-invariant simplicial complex on the 45 edges.
2. A nonevasive property gives a collapsible complex. That forces Euler characteristic 1, plus the Oliver-group and
   fixed-point constraints already in the literature.
3. Enumerate candidate complexes by their minimal isomorphism classes of graphs, under those constraints. Test
   collapsibility and evasiveness exactly.

**Honest limit.** There are about 1.2 × 10⁷ isomorphism classes of graphs on 10 vertices, and the up-sets among them
are far too many to enumerate. Any search must be heavily constraint-pruned. The leverage is the existing exact
verification discipline, not new mathematics.

### 6. Minimum-cost falsification test, in order

1. **Status check, no compute.** Do a targeted literature check that n = 10 is still open: citations of Angel–Borja,
   recent surveys and the arXiv listings. If it has been resolved, STOP.
2. **Pipeline calibration, small compute.** Rebuild the known results exactly. Verify by exhaustive computation that
   every nontrivial monotone property on n ≤ 5 vertices is evasive. If the pipeline cannot reproduce the known small
   cases, STOP.
3. **Feasibility probe, bounded.** Estimate the size of the constraint-pruned n = 10 search space from the published
   conditions, by analysis only. If it exceeds the existing resources, STOP before any search.

### 7. Stopping criterion

Stop as soon as any of the following happens:
- Step 1 finds the case resolved.
- Step 2 fails.
- Step 3 shows the pruned space cannot be searched within existing resources, with no incremental expenditure.
- The protocol cannot be frozen and independently verified by 2027-02-19, the A6′ checkpoint.

A completed search that finds no counterexample within the declared subclass is recorded as a bounded negative. It is
not a proof.

## Candidates considered and rejected

- **Reopenings without materially new evidence:** ANTIHYDRA and other bbchallenge Collatz-type machines; the
  finite-horizon confidence-sequence constant (FRONTIER-001); AR early-trajectory selection.
- **Famous problems with no credible entry within existing resources:** the log-rank conjecture, the sensitivity-type
  open problems, P versus NP-adjacent questions and the Mahler 3/2 problem. Each is genuinely open, but the first steps
  cannot be falsified cheaply.
- **Applied certification questions:** certified early stopping of solvers and Monte Carlo sign certification. These
  reduce to established sequential-testing results, as in the FRONTIER-001 pattern.

## Founder decisions needed

1. Adopt AKR-10 as the G2′ study, or record NONE.
2. If adopted, authorize step 1 only. It is a literature check with no compute. Each later step needs separate
   authorization and a frozen protocol.
