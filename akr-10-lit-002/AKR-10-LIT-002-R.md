# AKR-10-LIT-002-R | Source recovery addendum

Sentinel Labs / Subutai / AKR-10-LIT-002-R · Claude · 24 December 2026

**HOLD is preserved.** This addendum adds only recovered evidence and blockers. The original files (`RECONSTRUCTION.md`,
`SOURCE_LEDGER.md`, `ASSESSMENT.md`) and their `SHA256SUMS` are unchanged.

**Sources and limits.** Everything below comes from arXiv:1603.04412 v1, through the ar5iv HTML. I read it through a
fetch tool's account, not verbatim, and that account quoted short fragments only. There was no paid access, no
implementation, no enumeration and no solver.

## Recovered evidence

### 1. Identities of the ten graphs (Figure 3 text)

| Graph | Identity |
|---|---|
| G₁ | K̄₅ ∪ C(1), that is C₅ ∪ K̄₅ |
| G₂ | K̄₅ ∪ C(1,2), that is K₅ ∪ K̄₅ |
| G₃ | C(1′) ∪ C(1), that is 2C₅ |
| G₄ | C(1′) ∪ C(1,2), that is C₅ ∪ K₅ |
| G₅ | C(1′,2′) ∪ C(1,2), that is 2K₅ |
| Ḡ₅ | K₅,₅ |

The complements are written with "+" (for example Ḡ₂ = C(1′,2′) + K̄₅). Read as the join, they match the complements
in RECONSTRUCTION §2.

This resolves the one ambiguity the reconstruction flagged: G₁ is C₅∪K̄₅ (m = 5) and G₄ is C₅∪K₅ (m = 15).

### 2. The nine order-ideal types (verbatim membership)

| Type | Members |
|---|---|
| I₁ | Ḡ₅ |
| I₂ | G₁, Ḡ₄, Ḡ₅ |
| I₃ | G₁, G₃, Ḡ₅ |
| I₄ | G₁, G₂, Ḡ₂, Ḡ₄, Ḡ₅ |
| I₅ | G₁, …, G₅ |
| I₆ | G₁, G₃, Ḡ₃, Ḡ₄, Ḡ₅ |
| I₇ | G₁, G₂, G₃, G₄, Ḡ₂, Ḡ₄, Ḡ₅ |
| I₈ | G₁, G₂, G₃, Ḡ₂, Ḡ₃, Ḡ₄, Ḡ₅ |
| I₉ | G₁–G₄, Ḡ₁–Ḡ₅ |

**The five open types are I₂, I₄, I₅, I₆ and I₈.** Remark 5.2 opens: "We have not found the appropriate Oliver groups
to use in order to discard the 5 remaining possible types". It concludes that any counterexample must contain the
classes of one of those five ideals.

### 3. Consistency check of the reconstruction

**Check.** RECONSTRUCTION §2 gives signed residues mod 5 for each of the ten graphs. Summed over each of I₁–I₉, they
give 1 mod 5 in every case:

| Type | Sum | mod 5 |
|---|---|---|
| I₁ | 1 | 1 |
| I₂ | 6 | 1 |
| I₃ | 6 | 1 |
| I₄ | 11 | 1 |
| I₅ | 16 | 1 |
| I₆ | 11 | 1 |
| I₇ | 16 | 1 |
| I₈ | 16 | 1 |
| I₉ | 21 | 1 |

That agrees with the paper's use of the mod-5 Euler-characteristic condition. This is hand arithmetic on the nine
listed sets.

**Not checked:** that the list is complete. That would need the Hasse diagram.

### 4. Figures 4–5

Figures 4 and 5 show vertex-orbit diagrams only:
- Figure 4 has orbits A–C, for Γ₁.
- Figure 5 has orbits A–F, for Γ₂.

**No edge-orbit text was recovered.** The edge-orbit counts in RECONSTRUCTION §4 remain my reconstruction.

### 5. Combined subgroup constraints

In the preprint, each group (Γ₁ and Γ₂) is applied separately, through Theorem 4.1 (Oliver) or Theorem 5.1 (Smith).
No combined analysis appears.

A web search found no later work that combines several subgroup actions on the five open types. Absence from a
search is weak evidence.

**Related but separate:**
- Engström (arXiv:math/0512421) gives a complete description of which transitive graphs can lie in an n = 10
  counterexample. Its intersection with Angel–Borja's constraints has not been examined here.
- arXiv:1701.02374 concerns the Rivest–Vuillemin conjecture for weakly symmetric Boolean functions on n variables. It
  is not the 45-variable graph case.

### 6. Journal version

**Publication details** (from the ResearchGate record):
- J. Graph Theory **91**(1):35–52, DOI 10.1002/jgt.22419.
- Received 23 October 2016, revised 27 May 2018, accepted 3 October 2018.

The journal version was revised after the preprint. Any differences from v1 are **unknown**.

**Access attempts:**
- Wiley, via doi.org: rate-limited, then a client error.
- ResearchGate: Wiley preview only. The full text is "request only".
- Zendy: region-restricted and premium.

## Remaining blockers

1. **The journal full text.** Only paid or institutional access is available, which is outside this dispatch.
   Founder or library access is needed to confirm whether the 2018 revision changed the open types.
2. **The Hasse diagram and Appendix Theorem A.1.** Neither appears in the ar5iv text or the earlier PDF account. They
   need a direct read of the PDF figures, for example a PDF supplied by the founder.
3. **The full Gemini assessment.** The founder's summary has been received: conditional ADMIT for symmetry-reduced
   structural investigation only, with incomplete coverage and no novelty claim. **It is not incorporated** until the
   full text is supplied.
4. **Formal adoption of the second goal (G2′).** Not adopted, as the dispatch instructs.

Activation NONE.
