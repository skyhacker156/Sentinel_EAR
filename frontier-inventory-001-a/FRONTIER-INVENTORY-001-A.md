# FRONTIER-INVENTORY-001-A | Retrospective inventory of open propositions

Bounded retrospective inventory, 26 December 2026, on the founder's chat dispatch. I read the foundational records in full: AR-MINI-FOUNDATIONS-002,
FQ-001-B, FQ-002-B, FRONTIER-001-C/C1, FRONTIER-002-A, FRONTIER-SELECTION-001, METHOD-FIRST-001, AKR-10-LIT-002/-R/-003, ANTIHYDRA-001-A to
006-A-C1 with both Codex verifications, INFERENTIAL-ADVANTAGE-001-B, and the adjacent OBS, BND, DSM, PP and APP returns. I also ran two web searches to
check the one surviving candidate. No implementation, simulation or acquisition. Author's assessment, not independently reviewed. **Activation NONE.**

## Return: ONE candidate, conditional on one unread source

One proposition meets all five criteria **in the documented record**. Its openness outside the record is not confirmed, because the revised 2019 journal
version of its main source is unread. If that paper already did the work, the return becomes NONE. No quota was filled: everything else fails at least
one criterion (Section 2).

## 1. Candidate: excluding AKR-10's open types by fixed-point conditions

**Domain.** A nontrivial monotone graph property P on 10 vertices: closed under isomorphism and under edge removal, neither empty nor all graphs. Δ_P is
its simplicial complex on the 45 edges. P is nonevasive if some decision tree decides membership with fewer than 45 queries.

**Established in the record** (Angel–Borja arXiv:1603.04412 v1, as reconstructed in AKR-10-LIT-002 and -R):
- Every nonevasive P has a type, the order ideal P ∩ {G₁…G₅, Ḡ₁…Ḡ₅} over the ten graphs whose automorphism group has order divisible by 25.
- Types I₁, I₃, I₇ and I₉ are excluded, using one Oliver group Γ₁ (order 50) and one 2-group Γ₂ (order 16).
- **Any counterexample must have one of the five types I₂, I₄, I₅, I₆, I₈** (Remark 5.2).

**Proposition Q(I), for each open type I.** There is a subgroup Γ ≤ S₁₀ to which a fixed-point theorem applies: Oliver's theorem in the form used by
Kahn–Saks–Sturtevant and Angel–Borja, or Smith's theorem for a p-group. It applies in such a way that no monotone P of type I satisfies the conclusion
for Δ_P^Γ (χ = 1, or ℤ/p-acyclicity). The fixed complex depends on which Γ-invariant graphs lie in P, not only the ten. So Q(I) must hold for every
downward-closed choice of Γ-invariant graphs consistent with I.

**Against the five criteria**

| Criterion | Assessment |
|---|---|
| 1. Unresolved in the record | **Yes.** Angel–Borja: "We have not found the appropriate Oliver groups" for the five types. Engström reports his subgroup search "was not complete". AKR-10-LIT-003 §4 lists completing it as unresolved |
| 2. Not a restatement | **Yes.** It is a specific, unproved exclusion claim. It is not implied by KSS, Engström's Theorem 14 or the published exclusions |
| 3. Defined assumptions and domain | **Yes**, as above. One wording point must be fixed before any work: the exact Oliver hypothesis, taken from the primary source and not from the record's paraphrase |
| 4. Attackable with existing resources | **Plausibly.** It is a finite problem: subgroup classes of S₁₀ up to conjugacy, their edge orbits, then a finite case check per group. Groups with few edge orbits need little computation. A computer-algebra system was not checked, and nothing is authorized |
| 5. Consequences beyond one example | **Yes.** Q(I) for all five types proves AKR-10 on 10 vertices, the smallest open case of a 1973 conjecture. One type narrows the case. A failure for every Γ shows that fixed-point methods alone cannot settle that type |

**Category by category**
- **Genuinely unresolved:** AKR-10 on 10 vertices. Two searches today found nothing newer. Angel–Borja's 2016 abstract still calls it unsolved, and the
  founder's evidence says the 2019 paper did not resolve it.
- **Missing literature, the decisive risk:** the revised 2019 version (J. Graph Theory 91(1), doi 10.1002/jgt.22419), now combined with Engström, is
  unread. It may have completed the subgroup search.
- **Unverified derivations:** the edge-orbit counts, the mod-5 residues and the type-to-column table are hand reconstructions from AKR-10-LIT-002 and
  -003. They have not been independently checked.
- **Prior:** experts have had this since 2016 without finding the groups. Low odds of success.

**Status:** AKR-10 stays **PARKED under its HOLD**. This inventory does not adopt it. Its first step is unchanged: get the 2019 journal text.

## 2. Everything else, by why it fails

| Item | Source | Category | Fails |
|---|---|---|---|
| Eventual boundedness or growth of Dₙ; short-window regime; infinitely many odd runs of length 1; recurrence of low-reserve times; disjunctive parity word | ANTIHYDRA 001-C, 003-A, 004-A, 006-A-C1 | Genuinely unresolved, Mahler-type | 4: no known method for one explicit ξ. **ANTIHYDRA STOP stands, not reopened** |
| Bounded phase-state representation | ANTIHYDRA-006-A-C1 | Speculative | 3: no input/output model was given (006-A-V §7). STOP stands |
| Cesàro, Diophantine and averaged reformulations | ANTIHYDRA 003-B, 003-D, 004-B | Restatements | 2: equivalent to the conjecture within constants |
| Novelty of "possibly new as stated" lemmas | ANTIHYDRA 001-A to 001-E | Missing literature | Not propositions. The mathematics was largely verified (001-V); only priority is open |
| Sharp constant of V_N(α) | FRONTIER-001-C1 | Genuinely unresolved | 4: no analytical entry point, per the record. **STOP (qualified) stands** |
| Finite-horizon √(log log) lower bound | FRONTIER-001-C1 | Unverified derivation | 2: a corollary of published lemmas, settled by reading Duchi–Haque Lemma 10 verbatim |
| Expected-width confidence sequences | FRONTIER-001-C | Speculative, unexamined | 3 and 5: interest not established; inside the STOP's scope |
| Dynamic finite-sample direct-versus-plug-in crossover | INFERENTIAL-ADVANTAGE-001-B | Missing literature | 3: no specific proposition, and the threshold keeps an unknown bias. STOP stands |
| Λ-certificate against exact certification, many arms | FQ-001-B | Technical refinement | 5: constants only |
| Sharp constants, fixed-prefix top-k rising bandits | AR-MINI-FOUNDATIONS-002 | Technical refinement | 5: no decision consequence; novelty not established |
| Samples to separate response signs; link K; reachability of the symbolic flip | OBS-002, 003, 004 | Generator-specific | 5: one closed synthetic generator (MINI closed) |
| Shift radius ε, link fallibility δ, decay band Λ_t, substitute inventory | DSM, BND-002 to 005 | Unknown parameters | Empirical inputs, not mathematics |
| Decision-before-value gap on endgames | PP-001-A | Empirical measurement | 2 and 3: not a proposition; low novelty |
| DP PAC restricted problem; low-degree repair; log-rank; Erdős problems | FRONTIER-002-A | External open problems | 3 ("natural" undefined) or 4. Held by specialists and frontier labs; the record advised against |

## 3. What this shows

Sentinel's foundational work has produced several exact reductions and many correct STOPs. It holds **one** precise open proposition that it did not
inherit wholesale from a famous problem and that has a bounded route. Even that one is blocked on a source the programme has not read.

## 4. Limits

- Two web searches, read as abstracts and snippets. "Nothing newer found" is weak evidence.
- Most cited primary sources were read in the record through fetch-tool accounts, not verbatim.
- The criteria are the dispatch's. They were applied by the author of most of the records reviewed.

## Sources

- Angel and Borja, arXiv:1603.04412 (abstract seen today); J. Graph Theory 91(1) 2019, doi:10.1002/jgt.22419 (unread)
- Engström, arXiv:math/0512421 (record: full preprint through a fetch account)
- Kahn, Saks and Sturtevant 1984, doi:10.1007/bf02579140 (record, not read in full)
- Repository: frontier-selection-001 58e114e; akr-10-lit-002 64b629a; antihydra-006-a-c1 df7f143; codex/antihydra-006-a-v 94d2bc8;
  codex/antihydra-001-v 770ced0; frontier-001-c1 89e012d; fq-001-b 9b2cc49; fq-002-b 1cefccb; ar-mini-foundations-002 638c1ae;
  inferential-advantage-001-b bc97734; obs-002-c 7a543ac; obs-003-c 1f95cae; obs-004-c aa23379; dsm-001-a-c1 7c7f1ef; bnd-005-a bfc2209

All STOP dispositions are preserved, and none is reopened. AKR-10 remains PARKED under HOLD. **Activation NONE.**
