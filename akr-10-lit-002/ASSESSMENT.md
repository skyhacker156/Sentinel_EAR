# AKR-10-LIT-002 | Assessment

## Verdict: HOLD — incomplete evidence

The established restrictions are reconstructed in `RECONSTRUCTION.md`. Three evidentiary gaps block any ADMIT:
1. **The published 2019 version is unread.** That is J. Graph Theory 91(1), source S2. It may differ from the arXiv v1
   I reconstructed, in which types 2, 4, 5, 6 and 8 are open.
2. **The independent Gemini assessment is unavailable.** The dispatch requires incorporating it, and it is in neither
   the repository nor the chat.
3. **Key parts of the arXiv paper are unavailable as text.** The figures, the Hasse diagram of the nine ideal types and
   Appendix Theorem A.1 could not be read. Those are exactly the parts needed to state the open types precisely.

**A sign the case is still open.** The 2025 Uniandes thesis (S4) describes the conjecture as unresolved in general,
and the thesis offers no new results. That is weak evidence for the n = 10 case specifically.

## Answers by task

1. **Angel–Borja.** The full text was read through a condensed account. The thesis was not found, and the published
   version was not read (S2, S3).
2. **Theorems, hypotheses, bounds, graph classes and fixed-point constraints.** These are in reconstruction §§1–4.
3. **Orbit-size divisibility.** v₅(10!) = 2, so 5 ∤ |[G]| exactly when 25 divides |Aut G|. Exactly ten nontrivial
   graphs qualify, and they match the paper's orbit sizes. The mod-5 Euler-characteristic condition is in §2.
4. **Subgroups and edge orbits.** Γ₁ (order 50, Oliver) has edge orbits {10, 10, 25}. Γ₂ (order 16, a 2-group) has
   edge orbits {1, 16, 8, 8, 8, 4}. These orbit counts are my own.
5. **Necessary, sufficient or equivalent.** Every structural condition is necessary only. None is sufficient, and no
   equivalent characterization is available beyond the definition (§5).
6. **What is settled.** Types 1, 3, 7 and 9 are excluded. Types 2, 4, 5, 6 and 8 are open. They are unresolved
   candidate families of order ideals over the ten 25-symmetric graphs, and every other isomorphism class is
   unconstrained beyond Props. 4.4–4.5 and Cor. 4.6.
7. **A possible additional exact obstruction, which is feasible in principle.**
   - **Proposal.** Sweep all Oliver subgroups and p-subgroups of S₁₀, up to conjugacy, beyond the two the paper uses.
     For each, derive fixed-complex conditions on the five open types.
   - **Closest result.** Angel–Borja's use of Γ₁ and Γ₂.
   - **Gap.** The fixed complex Δ^Γ depends on P's membership among all Γ-invariant graphs, not only the ten. A sweep
     therefore yields conditional constraints and need not exclude any type. Whether any extra subgroup decides a
     remaining type is unknown.
8. **Smallest meaningful study, if the HOLD clears.** For one open type, say type 2, ask one question. Does any Oliver
   subgroup Γ of S₁₀ with few edge orbits force χ(Δ^Γ) ≠ 1 for every downward-closed choice of Γ-invariant graphs
   consistent with that type?
   - **Size.** For groups with at most about 6 edge orbits this is a finite check of at most 2⁶ cases per group. It can
     be done by hand or with light computation.
   - **Possible original result.** If it succeeds, it excludes a type. If it fails, it is a bounded negative.
   - **Prerequisite.** It is original only if S2 has not already done it.

## What would clear the HOLD

- The published 2019 paper (S2), as a PDF from the founder or library access.
- The Gemini assessment, pasted or committed.
- Optionally, Borja's thesis.

**Exit options**
- If S2 shows the open types unchanged and the Gemini assessment raises no conflict, the next return can be ADMIT for
  the task-8 proposition.
- If S2 resolved the case, or settled the subgroup sweep, the next return is STOP.

No novelty is claimed. No implementation, solver execution, enumeration or expenditure took place. Existing STOP
dispositions are preserved. Activation NONE.
