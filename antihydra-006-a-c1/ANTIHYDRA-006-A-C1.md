# ANTIHYDRA-006-A-C1 | Does the fastest-family excess Dₙ give leverage? (corrected derivative)

Sentinel Labs / Subutai / ANTIHYDRA-006-A-C1 · Claude · 23 December 2026

This is a corrected derivative of `antihydra-006-a/ANTIHYDRA-006-A.md` (commit
`dbacfff037ef337af79dd4b36c62de969a83063f`, SHA-256 `0d4e9f4722575edd6e4f2acabfd2e05b36c185ca2d736c503e4b50b4955d0d43`),
which is preserved unchanged. It applies only the corrections authorised by ANTIHYDRA-006-A-C1, following the
independent verification `antihydra-006-a-v/ANTIHYDRA-006-A-V.md` (commit
`94d2bc8e4692224f7d904826d82ebc8abdef33ab`). Every change is listed in `CHANGE-LEDGER.md`. No new mathematical
claims, computations, experiments or interpretations are introduced.

Predecessor: ANTIHYDRA-005-B, branch `claude/antihydra-005-b`, commit `3d4acd478725633c37901d9a9d1acddb3e053c85`.
Its classification is now **AVERAGED-TRANSLATE BASELINE ONLY — SHORT-WINDOW REGIME UNRESOLVED**. The adjudication is
recorded separately in `ADJUDICATION-005-B.md`, and the original artifact is unchanged. §9 qualifies the adjudication.

## Return: STOP — NO INDEPENDENT LEVERAGE ESTABLISHED

This is the closure classification (`CLOSURE.md`). The original return read STOP — NO INDEPENDENT LEVERAGE.
**STOP is a research decision, not an impossibility theorem.**

The constraints on Dₙ = K_fast(n) − ⌊log₃ Jₙ⌋ − 1 obtained here from the coupled evolution of n, bₙ and the residue
phase are sufficient conditions for lower bounds. None of them gives an upper estimate beyond current safety.

1. **The phase is not a separate variable.** The pair (n, bₙ) fixes the whole fastest family, and its phase is the
   binary number 7·3ⁿ mod 2^{n+bₙ+1}. So Dₙ = Δ(n, bₙ) for one fixed function Δ on the lattice. The "coupled
   evolution" is the orbit's lattice path read through Δ (T4).
2. **The proven transfer laws are sufficient conditions, not a monotonicity law.**
   - On an odd step, if a deepest member stays in the window, Dₙ does not fall, except that it can fall by at most 1
     when J + 1 is a power of 3 (Lemma 3.3). If the sole deepest member is Lₙ and is lost, the lemma does not apply.
   - On an even step, Dₙ rises if a deepest member has margin ≥ 3 (3 spare odd steps) and stays in the window
     (Lemma 3.4).
   - On the path for n < 200, no sole deepest member was lost at an odd step. The power-of-three trigger occurred 11
     times, at n = 39, 41, 54, 56, 58, 79, 102, 162, 170, 171 and 188 (independent verification, §2), and none of
     them produced a decrease.

   These are lower-bound conditions, so they push the wrong way for a survival proof.
3. **The explicit recursion uses more than J and the start phase.**
   - Each step also draws on a second progression of candidates besides the carried ones (exact identity T5).
   - Each even step consumes three more binary digits of 7·3ⁿ (T4).
   - Whether a bounded phase-state representation exists is not settled. The original claim that none exists is
     withdrawn (§2).
4. **Positivity alone cannot bound Dₙ, and the only inequality obtained here from reachability is current safety.**
   Without the orbit, Δ reaches about 0.63n at infinitely many lattice points (the B = 0 subsequence at odd aₙ). On
   the path, at steps where Jₙ ≥ 1 (so that Dₙ is defined), current safety is equivalent to a ceiling exactly 1 below
   the positivity ceiling. This compares ceilings only. It claims neither that either ceiling is attained nor that one
   current inequality characterizes the whole safe prefix (§3).
5. **An all-index uniform bound is false for every C ≤ 26; eventual uniform boundedness is unresolved.**
   - The exact witness is D₁₄₃ = 27, at a safe step (§4–6). It refutes every bound Dₙ ≤ C with C ≤ 26 imposed at every
     n with Jₙ ≥ 1. It does not refute a bound that holds only from some unspecified index on.
   - A constant bound on the applicable tail would exclude late final-run starts. Universal survival would also need
     safety at every step before the cutoff (§5).
   - In this implementation, checking a D-bound for n ≤ 200 took 389,951 depth evaluations against 200 orbit steps
     (§7).

**Why not the other returns**
- COUNTEREXAMPLE would need a refutation of every C. I have one only for the all-index bounds with C ≤ 26, and none
  for an eventual bound.
- HOLD: the original reason, that the needed bound is stronger than the conjecture, is withdrawn as a global claim
  (§5(d)). The decision to stop rests on the lack of a useful upper estimate from these lemmas. That does not exclude
  other estimates or algorithms.
- ADMIT would need a provable lemma that advances an upper bound. The provable lemmas here give sufficient conditions
  for lower bounds, and they supply no upper estimate.

**Scope and limits**
- No independence, equidistribution, irrationality or transcendence is assumed.
- No general proof is claimed, and no originality is claimed.
- Computation is limited to `antihydra-006-a/check.py`, unchanged (about 1 second): the orbit to n = 200, the same
  range as 005-B, with no window census and no orbit extension. This derivative adds no computation.
- All unrelated STOP decisions are preserved. Activation NONE.

## Notation

- **Digit maps.** T(x) = ⌊3x/2⌋ acts digit-wise as T(2q + d) = 3q + d for d ∈ {0, 1}, and U(3q + d) = 2q + d
  (d ∈ {0, 1}) inverts it. Values ≡ 2 (mod 3) have no preimage.
- **Depth and history.** The depth d(y) is the number of U-steps before a value ≡ 2 (mod 3) appears.
  - Pₖ = Tᵏ(ℕ) = {d ≥ k}, and Rₖ = Pₖ mod 3ᵏ consists of 2ᵏ classes.
  - Each class of Rₖ has exactly two of its three lifts in Rₖ₊₁. *Proof:* inside the class, y = Tᵏx₀ + 3ᵏq with
    T⁻ᵏy = x₀ + 2ᵏq (shift law), and y ∈ Pₖ₊₁ iff T⁻ᵏy ≢ 2 (mod 3), which excludes exactly one q mod 3.
- **Window.** Iₙ = (7(3/2)ⁿ, 8(3/2)ⁿ] = [Lₙ, Uₙ], and I⁺ₙ = Iₙ ∪ {Uₙ + 1}.
  - Window identity (005-B Theorem 3(b)): Pₙ ∩ Iₙ = {aₙ} and d(aₙ) = n.
- **Run.** s(y) = v₂(y − 1) for odd y and 0 for even y. It counts the consecutive odd steps starting at y.
- **Lattice functions** for n ≥ 1, B ≥ 0:
  - F(n,B) = {y ∈ Iₙ : y ≡ 1 mod 2^{B+1}} = {y ∈ Iₙ : s(y) ≥ B + 1};
  - J(n,B) = |F(n,B)|;
  - κ(n,B) = 1 + max d over F(n,B);
  - Δ(n,B) = κ(n,B) − ⌊log₃ J(n,B)⌋ − 1, defined when J ≥ 1.
  - The margin of y ∈ F(n,B) is s(y) − (B + 1).
- **Second progression.** E(n,B′) = {y ∈ Iₙ : y ≡ 2·3⁻¹ (mod 2^{B′+2})}, the even y with T(y) ≡ 1 (mod 2^{B′+1}).
- **On the path.** K_fast(n) = κ(n, bₙ), Jₙ = J(n, bₙ), Dₙ = Δ(n, bₙ) and sₙ = s(aₙ).
  - The first n with sₙ ≥ bₙ + 1, that is with aₙ ∈ F(n, bₙ), would be the start of a final, halting odd run.

## 1. Transfer identities (task 1), proved

**T1 Window endpoints.** Write 7·3ⁿ = 2ⁿℓₙ + ρₙ with 0 ≤ ρₙ < 2ⁿ, so that Lₙ = ℓₙ + 1. Since 3ℓ = 2T(ℓ) + (ℓ mod 2):

  ℓₙ₊₁ = T(ℓₙ) + εₙ  and  ρₙ₊₁ = qₙ − 2ⁿ⁺¹εₙ,  with qₙ = 2ⁿ(ℓₙ mod 2) + 3ρₙ < 2ⁿ⁺² and εₙ = ⌊qₙ/2ⁿ⁺¹⌋ ∈ {0, 1}.

The same holds for Uₙ with 8 in place of 7. Consequences:
- T(Iₙ) ⊆ [Lₙ₊₁ − 1, Uₙ₊₁], and only y = Lₙ can land on Lₙ₊₁ − 1. This happens 33 times for n < 200.
- Every y′ ∈ Iₙ₊₁ with y′ ≢ 2 (mod 3) has U(y′) ∈ I⁺ₙ.

*Proof of the consequences:*
- For y ∈ Iₙ, the bounds (3y − 1)/2 ≤ T(y) ≤ 3y/2 give 7(3/2)ⁿ⁺¹ − 1/2 < T(y) ≤ 8(3/2)ⁿ⁺¹, and T is increasing.
- Conversely, T(z) ∈ Iₙ₊₁ forces 7(3/2)ⁿ < z ≤ 8(3/2)ⁿ + 1/3. ∎

**T2 Reserve.** bₙ₊₁ = bₙ + 2 − 3wₙ, so bₙ = 3Eₙ − n ≡ −n (mod 3), where Eₙ counts the even steps before n.

**T3 Candidate count.** J(n,B) = ⌊(Uₙ − 1)/2^{B+1}⌋ − ⌊(Lₙ − 2)/2^{B+1}⌋, and
|J(n,B) − (3/2)ⁿ/2^{B+1}| < 1 + 2^{−B−1}. Hence:
- **odd transfer** (B ≥ 1): |J(n+1, B−1) − 3J(n,B)| ≤ 5;
- **even transfer:** |8J(n+1, B+2) − 3J(n,B)| ≤ 13. So an even step never raises ⌊log₃ J⌋ (for J, J′ ≥ 1).

*Proof:*
- |Iₙ| = ⌊8x⌋ − ⌊7x⌋ lies strictly between x − 1 and x + 1, where x = (3/2)ⁿ.
- A run of N consecutive integers holds strictly between N/q − 1 and N/q + 1 members of a class mod q.
- Combining the two-sided bounds gives |J′ − 3J| < 4 + 5/2^{B+1} and |J′ − 3J/8| < 1.375 + 0.625/2^{B+1}. ∎

Exact check over every lattice point with n < 200 and J ≥ 1: the largest deviations are 3 (odd) and 8/8 (even).

**T4 Residue phase.** Put M = n + B + 1 and r = 7·3ⁿ mod 2ᴹ. Then r/2ᴹ is the fractional part of 7(3/2)ⁿ/2^{B+1}.
The first member of F(n,B) is y₀ = 1 + 2^{B+1}⌈ℓₙ/2^{B+1}⌉, and for every k ≤ n

  y₀ ≡ 1 − r·2⁻ⁿ + 2^{B+1}·[r ≥ 2ⁿ]  (mod 3ᵏ).

Recursion along the path:
- An **odd step** keeps M and gives rₙ₊₁ = 3rₙ mod 2ᴹ. This is closed.
- An **even step** raises M by 3 and gives rₙ₊₁ = 3(rₙ + 2ᴹβₙ) mod 2ᴹ⁺³. Here βₙ = ⌊7·3ⁿ/2ᴹ⌋ mod 8 holds three new
  binary digits of 7·3ⁿ.

*Proof:* writing 7·3ⁿ = 2ᴹQ + r gives ℓₙ = 2^{B+1}Q + ⌊r/2ⁿ⌋, so ⌈ℓₙ/2^{B+1}⌉ = Q + [r ≥ 2ⁿ]. Also
2^{B+1}Q = (7·3ⁿ − r)/2ⁿ ≡ −r·2⁻ⁿ (mod 3ᵏ). ∎

Checked for 8 ≤ n ≤ 200 and k ≤ 8. The recursion uses 309 new digits over the 103 even steps with n < 200.

**Consequence.** F(n,B), and with it J, κ and Δ, depends only on the two integers (n, B). The orbit enters Dₙ only
through B = bₙ.

**T5 Exact depth transfer.** For n ≥ 1 and B′ ≥ 0, let S(n,B′) be the set of y ∈ I⁺ₙ with T(y) ∈ Iₙ₊₁ and
y ≡ 1 or y ≡ 2·3⁻¹ (mod 2^{B′+2}).
- The members of F(n+1,B′) with positive depth are exactly T(S(n,B′)), each of depth d(y) + 1.
- So, when J(n+1,B′) ≥ 1:

  κ(n+1,B′) − 1 = max(0, max{d(y) + 1 : y ∈ S(n,B′)}),

  with the inner maximum taken as 0 when S(n,B′) is empty.

S has three parts, each subject to the image-in-window filter T(y) ∈ Iₙ₊₁:
- the **carried** part, the members of F(n, B′+1) whose image lies in Iₙ₊₁;
- the **entrant** part, the members of E(n,B′) whose image lies in Iₙ₊₁;
- possibly the single point Uₙ + 1, which lies outside Iₙ but can still be a preimage.

On the path, an odd step (B′ = bₙ − 1) carries the members of F(n, bₙ) whose image lies in Iₙ₊₁; by T1 this can
exclude only Lₙ. An even step (B′ = bₙ + 2) carries only the members of F(n, bₙ+3), the members with margin ≥ 3,
whose image lies in Iₙ₊₁.

*Proof:*
- A member y′ of positive depth is ≢ 2 (mod 3), so y′ = T(y) with y = U(y′) ∈ I⁺ₙ (T1).
- T(2q + 1) = 3q + 1 ≡ 1 (mod 2^{B′+1}) iff 2q + 1 ≡ 1 (mod 2^{B′+2}).
- T(2q) = 3q ≡ 1 iff 2q ≡ 2·3⁻¹ (mod 2^{B′+2}).
- U(T(y)) = y. ∎

Checked at every path step n < 200. Over the 163 destination observations (steps n + 1 with Jₙ₊₁ ≥ 1; these
include steps where Jₙ = 0 and Dₙ is undefined), the deepest member at n + 1 came from:
- the carried part alone, 70 times;
- the entrants alone, 68 times;
- both, 22 times.

It had depth 0 three times, and the boundary point never supplied it.

## 2. Is Jₙ mod 3ᵏ enough? (task 2)

**Proposition 2.1 (what is enough), proved.** Rₖ = {−2⁻ᵏc(v) mod 3ᵏ : v ∈ {0,1}ᵏ}, where
c(v) = Σⱼ vⱼ2ʲ3^{k−1−j}. This follows from 3ᵏz = 2ᵏTᵏz + c(v(z)) for z < 2ᵏ and the shift law. Therefore

  K_fast(n) > k  ⇔  y₀ + j·2^{bₙ+1} mod 3ᵏ lies in Rₖ for some j < Jₙ.

- This is a function of the triple (min(Jₙ, 3ᵏ), y₀ mod 3ᵏ, bₙ mod 2·3^{k−1}). The last entry suffices because 2 has
  order 2·3^{k−1} mod 3ᵏ.
- Dₙ is fixed by these triples for k up to K_fast(n).
- Checked against direct depths for every n ≤ 200 and k ≤ 12.

**Proposition 2.2 (J alone is not enough), exact.** Equal Jₙ, and therefore equal Jₙ mod 3ᵏ for every k, occurs with
different Dₙ:

| Jₙ | Step n, Dₙ | Step n, Dₙ |
|---|---|---|
| 37 | n = 91, D = 16 | n = 197, D = 4 |
| 1 | n = 32, D = 11 | n = 52, D = 0 |
| 25 | n = 49, D = 13 | n = 155, D = 4 |

**The missing phase variables**
- The start y₀ mod 3ᵏ. By T4 this is the 3-adic reading of r = 7·3ⁿ mod 2^{n+bₙ+1}.
- The multiplier 2^{bₙ+1} mod 3ᵏ.
- For the step-to-step evolution, the matching data of the entrant progression E (T5).

**What the explicit recursion uses** (the claim that no bounded phase state exists is withdrawn)
- Unrolled over t steps, T5 involves 2ᵗ progressions, one for each parity word of length t followed by 1^{bₙ+1}.
- The modulus 3ᵏ needed by Proposition 2.1 grows with Dₙ itself.
- The record witness shows the entrant data mattering: the deepest member at n = 143 descends from an even point of
  E(141, b₁₄₂) (§6).
- This describes the explicit recursion only. Expanding a computation into many progressions gives no lower bound on
  a compressed representation, and no input/output model or proof of distinguishable states is supplied. Whether a
  bounded phase-state representation exists is not settled here.

## 3. Positivity versus reachability (task 3)

Two kinds of constraint apply.
- **Positivity constraints** hold at every lattice point (n, B) with B ≥ 0 and J ≥ 1. They are T1, T3, T4, T5, the
  lemmas below and the window identity.
- **Reachability constraints** single out the orbit's path:
  - (R1) bₙ ≡ −n (mod 3);
  - (R2) the step rule bₙ₊₁ − bₙ = 2 − 3(aₙ mod 2);
  - (R3) survival so far, sⱼ ≤ bⱼ for j ≤ n.

**Theorem 3.1 (positivity alone), proved.** On the lattice, 0 ≤ Δ(n,B) ≤ n − ⌊log₃ J(n,B)⌋, with equality on the
right iff B < sₙ. The right end is reached at infinitely many lattice points. Whenever aₙ is odd,

  Δ(n,0) = n − ⌊log₃ J(n,0)⌋ ≥ (n+1)·log₃2 − log₃(1 + 2(2/3)ⁿ).

aₙ is odd for infinitely many n, because a_N(3/2)ᵗ ∈ ℤ for every t would force a_N = 0. So positivity alone gives no
uniform bound, and not even a sublinear one.

*Proof:*
- The left inequality is the block bound (005-B Theorem 1(c)).
- The right inequality follows from the window identity.
- The count bound is J(n,0) ≤ (3/2)ⁿ/2 + 1. ∎

Data: over odd aₙ with n ≥ 20, the minimum of Δ(n,0)/n is 0.635. Of the 97 such points with n ≤ 200, 39 also satisfy
R1 (n ≡ 0 mod 3). I cannot prove that infinitely many do.

**Theorem 3.2 (what reachability adds), proved.**
- When Jₙ ≥ 1, current safety at step n (sₙ ≤ bₙ, with bₙ ≥ 0) is equivalent to Dₙ ≤ n − 1 − ⌊log₃ Jₙ⌋. The
  equivalence concerns the current step. It is not offered as a characterization of R3, the safety of the whole
  prefix j ≤ n.
- When Jₙ = 0, the step is automatically safe, and Dₙ is undefined.
- R1 limits which lattice points the path can visit, but it yields no inequality on Δ that I can derive.
- R2 is the path itself.

**Where Dₙ is defined (Jₙ ≥ 1), the positivity ceiling and the current-safety ceiling differ by exactly 1.** This
compares ceilings only: it does not claim that either ceiling is attained on the path.

**Lemma 3.3 (odd transfer), proved at positivity level.** Let B ≥ 1 and J(n,B) ≥ 1, and let some deepest member y of
F(n,B) be retained, that is, satisfy T(y) ≥ Lₙ₊₁. Retention can fail only if Lₙ is the unique deepest member and
T(Lₙ) = Lₙ₊₁ − 1. Then J(n+1,B−1) ≥ 1 and:
- T(y) ∈ F(n+1, B−1) with depth d(y) + 1;
- so κ(n+1,B−1) ≥ κ(n,B) + 1;
- and Δ(n+1,B−1) ≥ Δ(n,B) − [J(n,B) + 1 is a power of 3].

The one-unit drop limit assumes retention; without retention the lemma gives nothing. In the trigger case (J + 1 a
power of 3) it allows a decrease of at most 1 and does not assert one.

*Proof:* y = 1 + 2^{B+1}t gives T(y) = 1 + 3·2ᴮt, and the depth rises by 1 (T5). By T3,
⌊log₃ J′⌋ ≤ 1 + ⌊log₃(J + 5/3)⌋, which exceeds 1 + ⌊log₃ J⌋ only when J + 1 is a power of 3. ∎

**Lemma 3.4 (even transfer with margin), proved at positivity level.**
- At an even step, a member of margin ≥ 3 whose image lies in Iₙ₊₁ passes to F(n+1, B+2), with depth +1 and
  margin −3.
- At an even step, a member of margin ≤ 2 leaves.
- Under an odd step the margin is unchanged.
- So if a deepest member y has margin ≥ 3 and is retained (T(y) ≥ Lₙ₊₁), then κ(n+1,B+2) ≥ κ(n,B) + 1 and, by T3,
  Δ(n+1,B+2) ≥ Δ(n,B) + 1.
- The guarantee needs both conditions. If the sole qualifying deepest member is Lₙ and T(Lₙ) = Lₙ₊₁ − 1, the lemma
  gives nothing.

*Proof:* y − 1 = 2^{B+4}t gives T(y) − 1 = 3·2^{B+3}t. ∎

**Consequence: sufficient conditions, with no general monotonicity conclusion.**
- Odd step: if a deepest member is retained, D does not fall, except by at most 1 when J + 1 is a power of 3. If the
  sole deepest member Lₙ is lost, neither lemma applies.
- Even step: if a deepest member with margin ≥ 3 is retained, D rises. If no deepest member has margin ≥ 3, or the
  sole qualifying one is lost at Lₙ, neither lemma applies.

On the path with n < 200, among the 158 adjacent pairs with both counts positive (independent verification, §2):
- all 77 odd transfers were nondecreasing, and no sole deepest member was lost at an odd step;
- the power-of-three trigger occurred at 11 of these odd steps, n = 39, 41, 54, 56, 58, 79, 102, 162, 170, 171 and
  188 (for example J goes from 2 to 6 at n = 39). J′ never reached 3(J + 1), so no two-level jump occurred, and none
  of the 11 was an actual decrease;
- all 12 even steps with a retained margin-≥3 deepest member rose;
- over all even steps, D changed by between −23 and +15.

Both lemmas also hold at the 626 lattice points checked (n ≤ 70, 1 ≤ J ≤ 400), 592 of them off the path.

These lower-bound conditions are the only nontrivial constraints obtained here from the coupled evolution.

## 4. A uniform additive bound (task 4)

**Theorem 4.1 (equivalent form), proved.** Fix an integer C ≥ 0 (for non-integral C, use ⌊C⌋) and put
kₙ = ⌊log₃ Jₙ⌋ + C + 1. Then Dₙ ≤ C holds at every n with Jₙ ≥ 1 if and only if, for every such n with kₙ ≤ n, no
z ∈ I⁺_{n−kₙ} satisfies both

  T^{kₙ}z ∈ Iₙ  and  v₂(T^{kₙ}z − 1) ≥ bₙ + 1.

When kₙ > n, Dₙ ≤ C holds automatically at step n, because the maximum depth in Iₙ is n. This avoids negative
window indices.

*Proof:* d(y) ≥ k ⇔ y = Tᵏz, and (z − 1)(3/2)ᵏ + 1 ≤ Tᵏz ≤ z(3/2)ᵏ puts z in I⁺_{n−k}. ∎

**In words:** no integer from the window kₙ steps earlier starts a fastest bankruptcy at step n.
- Depth n is attained in Iₙ only by aₙ = Tⁿ(8). So, wherever kₙ ≤ n, the condition at step n includes current
  safety: it excludes aₙ if aₙ is dangerous.
- It also excludes every dangerous competitor of depth kₙ through n − 1. For kₙ = n that range is empty. For kₙ < n
  it is an additional test, and step 143 shows the test failing at a safe step (C = 26).
- By Proposition 2.1 and T4, the competitor part is a condition on the binary digits of 7·3ⁿ, to n + bₙ + 1 places,
  read modulo powers of 3.
- That condition is coupled to bₙ, which comes from the binary digits of the orbit. This makes it a Mahler-type
  property of two coupled sequences, and no method here decides it.

**Status**

| Bound | Status | Evidence |
|---|---|---|
| All-index (every n with Jₙ ≥ 1), C ≤ 26 | **False**, exactly | At the safe step n = 143 (b = 76, J = 101), the member 1 + 2⁷⁷·780 has depth 31, so K_fast = 32 and D = 27 |
| All-index, C ≥ 27 | Unresolved | Max D for n ≤ 200 is 27 |
| Eventual (some C, from some unspecified index on) | Unresolved | D₁₄₃ = 27 does not refute it; neither growth nor boundedness of Dₙ on the path is established |
| Off the path | **False** outright | Theorem 3.1 |

Running records of Dₙ for n ≤ 200:

| n | 14 | 31 | 32 | 49 | 91 | 96 | 113 | 142 | 143 |
|---|---|---|---|---|---|---|---|---|---|
| Dₙ | 2 | 10 | 11 | 13 | 16 | 17 | 22 | 25 | 27 |

**Verdict on task 4:** the all-index bound is false for every C ≤ 26. For larger C, and for every eventual version,
uniform boundedness is unresolved. At each step with kₙ ≤ n, the bound amounts to current safety plus the competitor
test of Theorem 4.1. Together with a finite prefix check, a proof of the bound would prove survival (§5).

## 5. Would a bound imply survival? (task 5)

**Theorem 5.1, proved.**

(a) **The failure step is deep.** Suppose the machine halts, and let n* be the start of its final odd run, that is,
1 + the last even step (005-B Theorem 3(d)). Then b_{n*} ≥ 0 and a_{n*} ∈ F(n*, b_{n*}). The window identity gives
K_fast(n*) = n* + 1, so

  D_{n*} = n* − ⌊log₃ J_{n*}⌋ ≥ G(n*),  where G(n) := n − ⌊log₃ J(n,0)⌋ ≥ (n+1)·log₃2 − log₃(1 + 2(2/3)ⁿ).

This uses J(n*, b_{n*}) ≤ J(n*, 0), which needs b_{n*} ≥ 0.

(b) **A bound rules out late final-run starts.** Suppose Dₙ ≤ g(n) for all n ≥ N₁ at which the path is defined
(bₙ ≥ 0) and Jₙ ≥ 1, and g(n) < G(n) for n ≥ N₂. Then no final run starts at any n ≥ max(N₁, N₂). This is a tail
statement only. It says nothing about runs that start earlier, and if the machine has already halted before N₁ it is
vacuous. For g ≡ C, take N₂ = N(C) + 1, where N(C) is the last n with G(n) ≤ C:

| C | 20 | 26 | 27 | 30 | 50 | 100 |
|---|---|---|---|---|---|---|
| N(C) | 30 | 40 | 41 | 46 | 78 | 157 |

These values are final for C ≤ 126, since G(n) ≥ 126.8 for n > 200.

(c) **A finite prefix check is also required.** Universal survival needs, in addition, safety at every step before
the cutoff: sₙ ≤ bₙ for all n < max(N₁, N₂). This covers any early run, including one that would finish after the
cutoff, and it is direct orbit computation. For an all-index bound (N₁ = 1) with C ≤ 126, the prefix lies within the
computed range n ≤ 200.
- If the bound holds only from N₁ on, (b) excludes final-run starts from max(N₁, N₂) on, and the prefix check must
  reach that point.
- Only the tail statement together with the prefix check gives universal survival.

(d) **Local distinctions only.** Current safety at step n gives only Dₙ ≤ n − 1 − ⌊log₃ Jₙ⌋. At a step with kₙ < n,
the bound Dₙ ≤ C is an additional test (Theorem 4.1), and step 143 is safe but fails the test for C = 26. No
separation of global survival from the existence of some finite C follows, so the original statement that "the
converse fails" is withdrawn as a global theorem.

**Required inequalities** (the first four are proved; the fifth is the hypothesis on g)
- the final-run reduction;
- the window identity;
- J(n,B) ≤ J(n,0) for B ≥ 0;
- J(n,0) ≤ (3/2)ⁿ/2 + 1;
- g(n) < G(n).

**Finite exceptions**
- The steps below max(N₁, N₂), including any run that starts there and would finish after the cutoff.
- Steps with Jₙ = 0 need nothing.

Even a linear bound g(n) = (log₃2 − ε)n on the tail would suffice for (b). At a step where g(n) + ⌊log₃ Jₙ⌋ + 1 < n,
it is an additional test beyond current safety: it must exclude every dangerous competitor deeper than
g(n) + ⌊log₃ Jₙ⌋.

## 6. Counterexamples, sought first (task 6)

| Statement | Status | Witness |
|---|---|---|
| Dₙ ≤ C at every n with Jₙ ≥ 1 (all-index), for some C ≤ 26 | False (exact) | Safe step n = 143: D = 27. It does not refute an eventual bound |
| D is a function of J, or of J mod 3ᵏ | False (exact) | J = 37 gives D = 16 at n = 91 and D = 4 at n = 197. J = 1 gives D = 11 at n = 32 and D = 0 at n = 52 |
| An even step cannot raise D | False (exact) | From n = 142 to 143, D rises from 25 to 27 as the witness margin falls from 5 to 2 |
| The carried members fix the next K_fast | False (exact) | Entrants alone supplied the deepest member at 68 of 163 destination observations (the 163 include steps where Jₙ = 0 and Dₙ is undefined) |
| Positivity alone (lattice points with B ≥ 0) bounds Δ | False (proved) | Theorem 3.1 (the B = 0 subsequence at odd aₙ, off the path) |
| The rule b ≡ −n (mod 3) keeps D small | False (exact) | Every path step obeys it, including n = 143 (n + b = 219) |
| With a retained deepest member and J + 1 not a power of 3, an odd step can lower D | False (proved) | Lemma 3.3 |
| A power-of-three trigger produces a decrease | Not observed | 11 triggers on the path for n < 200, none a decrease (independent verification, §2) |

**Lineage of the record witness**
- Its root z = 409,803,098,816,337,050,708 (≡ 2 mod 3) lies in the step-112 window.
- Its step-141 ancestor is even and lies in E(141, b₁₄₂).
- It enters the family at step 142 as an entrant, with depth 30 and run 80 against a requirement of 75. That is
  margin 5, giving D = 25.
- Its margin carries it through the even step 142 → 143, reaching depth 31 with margin 2 and D = 27.
- It leaves at the next even step.

## 7. Leverage beyond direct orbit computation (task 7)

- **Computation** (the cost of this implementation).
  - This implementation computes a depth for every one of the Jₙ members. For n ≤ 200 that is 389,951 depth
    evaluations, 126,641 of them at n = 123.
  - Checking survival over the same range takes 200 orbit steps.
  - This implementation computes Dₙ from bₙ, so it does not run ahead of the orbit.
- **Analysis.**
  - The proven transfer laws are sufficient conditions for lower bounds (§3).
  - The explicit transfer T5 uses a second progression at every step (§2). Whether a bounded phase-state
    representation exists is not settled.
  - At steps with kₙ < n, the bound the route needs is an additional test beyond current safety (Theorem 4.1 and
    5.1(d)), and its competitor part is a digit condition of Mahler type that no method here decides.

No leverage independent of the orbit was established by this route. This does not exclude other estimates or
algorithms.

## 8. Findings by status

**Proved (unconditional)**
- T1–T5 (T5 with the image-in-window filter);
- Propositions 2.1–2.2;
- Theorems 3.1–3.2 and Lemmas 3.3–3.4 (both lemmas with their retention hypotheses);
- Theorem 4.1 (integral C), Theorem 5.1(a) and (b), and the local distinctions in 5.1(d);
- D₁₄₃ = 27, by exact computation: a counterexample to every all-index bound with C ≤ 26.

**Conditional**
- Survival follows from a bound Dₙ ≤ g(n) on the applicable tail with g(n) < G(n), together with safety at every step
  before the cutoff (Theorem 5.1(b)–(c)). The hypothesis is unproven. For g ≡ C ≤ 26 its all-index version is false;
  an eventual version is not refuted.

**Empirical (the path, n ≤ 200)**
- the running records of Dₙ;
- D = 0 at 4 of 163 steps;
- even-step changes in D range from −23 to +15;
- among the 158 adjacent pairs with both counts positive: all 77 odd transfers nondecreasing, 11 of them with the
  power-of-three trigger and none of those a decrease; all 12 qualifying even transfers rose (the trigger list and
  the 158-pair count are from the independent verification, §2);
- deepest-member sources over 163 destination observations: 70 carried, 68 entrant, 22 both, 3 at depth 0;
- the lineage of the record witness.

**Not shown**
- whether sup Dₙ is finite, whether Dₙ is eventually uniformly bounded, or whether Dₙ grows;
- whether a bounded phase-state representation exists;
- anything about the short-window regime beyond this one statistic;
- anything about survival.

## 9. Adjudication of 005-B, qualified (independent verification, §8)

The label **AVERAGED-TRANSLATE BASELINE ONLY — SHORT-WINDOW REGIME UNRESOLVED** stands. No reclassification or
modification of the original 005-B artifact is needed. The record `antihydra-006-a/ADJUDICATION-005-B.md` is
preserved unchanged and is qualified as follows:
- **Translate baseline.** By CRT, each period of 2ᴸ·3ᵏ integers contains exactly 2ᵏN_{L,B} dangerous candidates with
  k steps of history. This gives the exact translate mean.
- **Full-period existence** holds when N_{L,B} > 0, as in the original Theorem 2.
- **Step-40 comparison.** The factor of about 10⁵ by which 2ᴸ exceeds |I₄₀| refers to the horizon L = 40.
- **Theorem 3.** The depth identity and its local consequences are retained. The record does not endorse the global
  strictness assertion of 005-B Theorem 3(e).

## Reproduction

The computational statements are reproduced by `antihydra-006-a/check.py`, which is unchanged: run
`python3 -I check.py > check_output.txt` in that folder (Python 3, standard library only, about 1 s). The exceptions
are the eleven trigger indices and the 158-pair count, which come from the independent verification. Checksums are
in `SHA256SUMS`.
