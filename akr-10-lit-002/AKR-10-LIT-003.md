# AKR-10-LIT-003 | Engström reconciliation and corrections

Sentinel Labs / Subutai / AKR-10-LIT-003 · Claude · 24 December 2026

**HOLD is preserved.** Earlier files on this branch are unchanged. Where this document corrects them, it supersedes
them (§5).

**Labels**
- **[E]**: A. Engström, *Transitive graphs in counterexamples to Karp's conjecture*, arXiv:math/0512421. I read the
  full preprint through a fetch tool's account, not verbatim.
- **[F]**: material new evidence from the founder, in this dispatch. I have **not** inspected it: the published
  Angel–Borja paper (J. Graph Theory 91(1), 2019) cites Engström, and "combined the two approaches without resolving
  the ten-vertex case".
- **[R]**: my reconciliation by hand. It is not a published result.

No implementation, enumeration, solver execution or expenditure. No formal adoption of the second goal (G2′).

## 1. Engström's restrictions [E]

**Objects.** On 10 vertices there are **22 transitive graphs**: 20 Cayley graphs G_D on ℤ₁₀ with D ⊆ {1,…,5}, plus the
Petersen graph P and its complement P̄.
- The indicator i_D is 1 when G_D ∈ Δ. Isomorphisms identify some indicators, for example i₃ = i₁ and i₄ = i₂.
- Monotonicity gives inequalities along the inclusion poset.

**Method.**
- Oliver's theorem: χ(Δ^Γ) = 1 for Γ with a normal p-subgroup and cyclic quotient.
- A two-step variant: χ(Δ^Γ) ≡ 1 (mod q).
- Each group gives one linear equation in the indicators.

**Lemmas.**
- **Lemma 8:** i₅ = 1 and i₁₂₃₄ = 0.
- **Lemma 9:** a 16-term relation.
- **Lemma 10:** 2i₂ + i₁₃ − i₂₄ − 2i₂₅ − 2i₁₂₃ − i₁₃₅ + i₂₄₅ + 2i₁₂₃₅ = 0.
- **Lemma 11:** 2i₂ − i₂₄ + i₁₃₅ − 2i₁₂₃₅ = 1.
- **Lemma 12:** i₁₄ = i₁₄₅.
- **Lemma 13:** i₂₄ + i₁₃₅ = 1. The group has Γ/Γ′ ≅ ℤ₈ and |Γ′| = 5².

**Theorem 14.** The transitive-graph indicators of any nontrivial nonevasive complex on 10 vertices follow exactly one
of six column patterns: **A, A\*, B, B\*, C, C\***. The full table is reproduced in the fetch account. These are
necessary conditions only; whether any pattern is realized is undecided.

**Stated limits.**
- The search for suitable subgroups (done in Maple) "was not complete". Only Lemmas 8–13 were kept; the remaining
  equations were linearly dependent.
- Future work suggested by Engström: drop the restriction to transitive graphs. That gives a large equation system,
  perhaps enough to support a brute-force search.

## 2. Overlap with Angel–Borja's ten graphs [R]

**Identifications.** Three of Angel–Borja's ten graphs are Cayley graphs on ℤ₁₀:
- 2C₅ = G₃ = G_{2} (≅ G_{4});
- 2K₅ = G₅ = G_{2,4};
- K₅,₅ = Ḡ₅ = G_{1,3,5}.

Also Ḡ₃ = G_{1,2,3,5}. The graphs C₅ ∪ K̄₅, C₅ ∪ K₅ and K₅ ∪ K̄₅, and their complements, are not vertex-transitive.

**Cross-checks**
- Lemma 13 says exactly one of 2K₅ and K₅,₅ lies in Δ. Every open type I₂, I₄, I₅, I₆, I₈ satisfies this.
- Lemma 8 (i₅ = 1, the perfect matching 5K₂) agrees with Angel–Borja's Prop. 4.4.

**Compatible Engström columns for each open type**

| Open type | Contains | Compatible columns |
|---|---|---|
| I₂, I₄ | K₅,₅, no 2C₅, no Ḡ₃ | A only |
| I₆, I₈ | K₅,₅, 2C₅ and Ḡ₃ | A\* only |
| I₅ | 2K₅ and 2C₅, no Ḡ₃ | B, B\*, C or C\* |

No open type is excluded by this overlap alone. **This is probably the combination [F] reports.** I cannot confirm
that, because the published text is uninspected.

## 3. Scope of the published combination

**Status: cannot be inspected.**
- The journal full text was not accessible without payment (see AKR-10-LIT-002-R).
- I take [F] as the founder's evidence, not as a verified reading.

**Conclusion.** Combining Angel–Borja's 25-symmetric constraints with Engström's transitive-graph constraints is
**an established direction, not an unexplored one.**

## 4. Does a distinct structural constraint remain?

| Possible extension | Closest established result | Remaining gap | Status |
|---|---|---|---|
| Combining several subgroup actions on the open types (proposed in AKR-10-LIT-002, task 7) | Engström's multi-group linear system (Lemmas 8–13); Angel–Borja's published combination [F] | None shown | **STOP this extension as framed.** It is not distinct from the established method. |
| Completing the subgroup search that Engström reports as incomplete | Engström §5; whatever Angel–Borja 2019 added (unknown) | Whether any unused Oliver or two-step group gives a linearly independent equation that excludes a column or an open type | **Unresolved.** Distinct only if the 2019 paper did not complete it. HOLD on the journal text. |
| Extending to non-transitive graphs | Engström's suggested future work | Engström expected it to lead to a large system and brute force | Leads toward enumeration, which is outside this dispatch. Not proposed. |

## 5. Corrections to earlier files

- **SOURCE_LEDGER S8.** It now reads: Engström, full preprint, read through a fetch account (§1), with no longer just
  the abstract. **Add S11:** founder evidence that the published Angel–Borja paper cites S8 and combines the two
  approaches; uninspected.
- **ASSESSMENT task 7.** The "closest result" was Angel–Borja's use of Γ₁ and Γ₂. It is now Engström's Lemmas 8–13
  plus Angel–Borja's published combination [F]. The proposed sweep is **not an unexplored direction**. The only
  possibly distinct remainder is completing the subgroup search (§4).
- **ASSESSMENT task 8.** The single-type subgroup check is downgraded. It is meaningful only if the 2019 paper left
  the subgroup search incomplete, and that is unknown.
- **AKR-10-LIT-002-R §5.** The statement that the intersection with Engström "has not been examined" is withdrawn.
  [F] reports that the published paper examines it, and §2 above gives my reconstruction.

## Remaining blockers

- **The journal full text**, to inspect the published combination and see whether it completes the subgroup search.
- **The full Gemini assessment**, which is still not supplied and so not incorporated.

Activation NONE.
