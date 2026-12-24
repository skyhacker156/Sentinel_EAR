# ANTIHYDRA-006-A | Does the fastest-family excess Dₙ give leverage?

Sentinel Labs / Subutai / ANTIHYDRA-006-A · Claude · 23 December 2026

Predecessor: ANTIHYDRA-005-B, branch `claude/antihydra-005-b`, commit `3d4acd478725633c37901d9a9d1acddb3e053c85`.
Its classification is now **AVERAGED-TRANSLATE BASELINE ONLY — SHORT-WINDOW REGIME UNRESOLVED**. The adjudication is
recorded separately in `ADJUDICATION-005-B.md`, and the original artifact is unchanged.

## Return: STOP — NO INDEPENDENT LEVERAGE

The coupled evolution of n, bₙ and the residue phase constrains Dₙ = K_fast(n) − ⌊log₃ Jₙ⌋ − 1 only from below.
Nothing in it bounds Dₙ from above beyond survival itself.

1. **The phase is not a separate variable.** The pair (n, bₙ) fixes the whole fastest family, and its phase is the
   binary number 7·3ⁿ mod 2^{n+bₙ+1}. So Dₙ = Δ(n, bₙ) for one fixed function Δ on the lattice. The "coupled
   evolution" is the orbit's lattice path read through Δ (T4).
2. **The proven transfer laws form a ratchet.**
   - Odd steps cannot lower Dₙ, except in two edge cases (Lemma 3.3). Neither edge case occurs on the path for n < 200.
   - Even steps raise Dₙ whenever a deepest candidate has 3 spare odd steps (Lemma 3.4).

   These are lower bounds, so they push the wrong way for a survival proof.
3. **The recursion does not close.**
   - Each step also draws on a second progression of candidates besides the carried ones (exact identity T5).
   - Each even step consumes three more binary digits of 7·3ⁿ (T4).
   - No bounded phase state carries Dₙ forward (§2).
4. **Positivity alone cannot bound Dₙ, and reachability adds only survival.** Without the orbit, Δ reaches about
   0.63n at infinitely many lattice points. With the orbit, the only inequality obtained is survival itself, which is
   exactly 1 below the positivity bound at every step (§3).
5. **A uniform bound would imply survival, but it is strictly stronger and is already false for C ≤ 26.**
   - The exact witness is D₁₄₃ = 27 (§4–6).
   - Checking a D-bound costs far more than running the orbit: for n ≤ 200 it takes 389,951 depth evaluations against
     200 orbit steps (§7).

**Why not the other returns**
- COUNTEREXAMPLE would need a refutation of every C, and I have one only for C ≤ 26.
- HOLD would need a dependency weaker than the conjecture, but the needed bound is stronger.
- ADMIT would need a provable lemma that advances an upper bound. The provable lemmas here are the ratchet, and they
  advance nothing.

**Scope and limits**
- No independence, equidistribution, irrationality or transcendence is assumed.
- No general proof is claimed, and no originality is claimed.
- Computation is limited to `check.py` (about 1 second): the orbit to n = 200, the same range as 005-B, with no window
  census and no orbit extension.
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

  κ(n+1,B′) − 1 = max(0, max{d(y) + 1 : y ∈ S(n,B′)}).

S has three parts:
- the **carried** part F(n, B′+1);
- the **entrant** part E(n,B′);
- possibly the single point Uₙ + 1.

On the path, an odd step (B′ = bₙ − 1) carries all of F(n, bₙ). An even step (B′ = bₙ + 2) carries only F(n, bₙ+3),
which is the members with margin ≥ 3.

*Proof:*
- A member y′ of positive depth is ≢ 2 (mod 3), so y′ = T(y) with y = U(y′) ∈ I⁺ₙ (T1).
- T(2q + 1) = 3q + 1 ≡ 1 (mod 2^{B′+1}) iff 2q + 1 ≡ 1 (mod 2^{B′+2}).
- T(2q) = 3q ≡ 1 iff 2q ≡ 2·3⁻¹ (mod 2^{B′+2}).
- U(T(y)) = y. ∎

Checked at every path step n < 200. The deepest member at n + 1 came from:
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

**Why no bounded phase state exists**
- Unrolled over t steps, T5 involves 2ᵗ progressions, one for each parity word of length t followed by 1^{bₙ+1}.
- The modulus 3ᵏ needed grows with Dₙ itself.
- The record witness shows the entrant data mattering: the deepest member at n = 143 descends from an even point of
  E(141, b₁₄₂) (§6).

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
- When Jₙ ≥ 1, R3 at step n is equivalent to Dₙ ≤ n − 1 − ⌊log₃ Jₙ⌋.
- When Jₙ = 0, the step is automatically safe.
- R1 limits which lattice points the path can visit, but it yields no inequality on Δ that I can derive.
- R2 is the path itself.

**The positivity bound and the reachability bound differ by exactly 1 at every step, and that 1 is the conjecture.**

**Lemma 3.3 (odd transfer), proved at positivity level.** Let B ≥ 1, and let some deepest member y of F(n,B) satisfy
T(y) ≥ Lₙ₊₁. This can fail only if Lₙ is the unique deepest member and T(Lₙ) = Lₙ₊₁ − 1. Then:
- T(y) ∈ F(n+1, B−1) with depth d(y) + 1;
- so κ(n+1,B−1) ≥ κ(n,B) + 1;
- and Δ(n+1,B−1) ≥ Δ(n,B) − [J(n,B) + 1 is a power of 3].

*Proof:* y = 1 + 2^{B+1}t gives T(y) = 1 + 3·2ᴮt, and the depth rises by 1 (T5). By T3,
⌊log₃ J′⌋ ≤ 1 + ⌊log₃(J + 5/3)⌋, which exceeds 1 + ⌊log₃ J⌋ only when J + 1 is a power of 3. ∎

**Lemma 3.4 (even transfer with margin), proved at positivity level.**
- At an even step, a member of margin ≥ 3 passes to F(n+1, B+2), with depth +1 and margin −3.
- At an even step, a member of margin ≤ 2 leaves.
- Under an odd step the margin is unchanged.
- So if a deepest member y has margin ≥ 3 and T(y) ≥ Lₙ₊₁, then κ(n+1,B+2) ≥ κ(n,B) + 1 and, by T3,
  Δ(n+1,B+2) ≥ Δ(n,B) + 1.

*Proof:* y − 1 = 2^{B+4}t gives T(y) − 1 = 3·2^{B+3}t. ∎

**Consequence: a ratchet.** Along the path, Dₙ can fall only in two places:
- at an even step where no deepest member has margin ≥ 3;
- at an odd step, in the edge cases of Lemma 3.3. The power-of-3 case lowers D by at most 1.

On the path with n < 200:
- the 77 odd steps never lowered D, with no edge cases;
- at the 12 even steps with a margin-≥3 deepest member, D rose;
- over all even steps, D changed by between −23 and +15.

Both lemmas also hold at the 626 lattice points checked (n ≤ 70, 1 ≤ J ≤ 400), 592 of them off the path.

These are lower bounds, and they are the only nontrivial constraints the coupled evolution supplies.

## 4. A uniform additive bound (task 4)

**Theorem 4.1 (equivalent form), proved.** Fix C ≥ 0 and put kₙ = ⌊log₃ Jₙ⌋ + C + 1. Then Dₙ ≤ C holds at every n
with Jₙ ≥ 1 if and only if, for every such n, no z ∈ I⁺_{n−kₙ} satisfies both

  T^{kₙ}z ∈ Iₙ  and  v₂(T^{kₙ}z − 1) ≥ bₙ + 1.

*Proof:* d(y) ≥ k ⇔ y = Tᵏz, and (z − 1)(3/2)ᵏ + 1 ≤ Tᵏz ≤ z(3/2)ᵏ puts z in I⁺_{n−k}. ∎

**In words:** no integer from the window kₙ steps earlier starts a fastest bankruptcy at step n.
- Depth n is attained in Iₙ only by aₙ = Tⁿ(8). So, wherever kₙ ≤ n, the condition includes survival.
- It adds the absence of every competitor with depth between kₙ and n − 1.
- By Proposition 2.1 and T4, the competitor part is a condition on the binary digits of 7·3ⁿ, to n + bₙ + 1 places,
  read modulo powers of 3.
- That condition is coupled to bₙ, which comes from the binary digits of the orbit. This makes it a Mahler-type
  property of two coupled sequences, and no method here decides it.

**Status**

| Range | Status | Evidence |
|---|---|---|
| C ≤ 26 | **False**, exactly | At n = 143 (b = 76, J = 101), the member 1 + 2⁷⁷·780 has depth 31, so K_fast = 32 and D = 27 |
| C ≥ 27 | Not refuted, not provable here, implausible on proven grounds | Max D for n ≤ 200 is 27; the ratchet keeps excess; entrants create new excess (68 of 163 transfers) |
| Off the path | **False** outright | Theorem 3.1 |

Running records of Dₙ for n ≤ 200:

| n | 14 | 31 | 32 | 49 | 91 | 96 | 113 | 142 | 143 |
|---|---|---|---|---|---|---|---|---|---|
| Dₙ | 2 | 10 | 11 | 13 | 16 | 17 | 22 | 25 | 27 |

**Verdict on task 4:** the bound is false for C ≤ 26. For larger C it is equivalent to survival plus a
no-deep-competitor property. That property is unresolved, and proving it would also prove survival.

## 5. Would a bound imply survival? (task 5)

**Theorem 5.1, proved.**

(a) **The failure step is deep.** Suppose the machine halts, and let n* be the start of its final odd run, that is,
1 + the last even step (005-B Theorem 3(d)). Then b_{n*} ≥ 0 and a_{n*} ∈ F(n*, b_{n*}). The window identity gives
K_fast(n*) = n* + 1, so

  D_{n*} = n* − ⌊log₃ J_{n*}⌋ ≥ G(n*),  where G(n) := n − ⌊log₃ J(n,0)⌋ ≥ (n+1)·log₃2 − log₃(1 + 2(2/3)ⁿ).

This uses J(n*, b_{n*}) ≤ J(n*, 0), which needs b_{n*} ≥ 0.

(b) **A bound rules out late failures.** Suppose Dₙ ≤ g(n) for all n ≥ N₁ with Jₙ ≥ 1, and g(n) < G(n) for n ≥ N₂.
Then no failure starts at any n ≥ max(N₁, N₂). For g ≡ C, take N₂ = N(C) + 1, where N(C) is the last n with
G(n) ≤ C:

| C | 20 | 26 | 27 | 30 | 50 | 100 |
|---|---|---|---|---|---|---|
| N(C) | 30 | 40 | 41 | 46 | 78 | 157 |

These values are final for C ≤ 126, since G(n) ≥ 126.8 for n > 200.

(c) **A finite check completes the argument.** Universal survival then follows from the finite check sₙ ≤ bₙ for
n < max(N₁, N₂), which is direct orbit computation. For C ≤ 126, the computed range n ≤ 200 already covers it.
- If the bound holds only from N₁ on, (b) still gives eventual survival.
- With the finite check, (c) then gives universal survival.

(d) **The converse fails.** Survival gives only Dₙ ≤ n − 1 − ⌊log₃ Jₙ⌋. Any tighter bound must also exclude every
deep competitor (Theorem 4.1), so it is strictly stronger than survival wherever it bites.

**Required inequalities, all proved**
- the final-run reduction;
- the window identity;
- J(n,B) ≤ J(n,0) for B ≥ 0;
- J(n,0) ≤ (3/2)ⁿ/2 + 1;
- g(n) < G(n).

**Finite exceptions**
- The steps below max(N₁, N₂).
- Steps with Jₙ = 0 need nothing.

Even a linear bound g(n) = (log₃2 − ε)n would suffice. It is still strictly stronger than survival at steps of small
reserve, where it must exclude every competitor deeper than g(n) + ⌊log₃ Jₙ⌋.

## 6. Counterexamples, sought first (task 6)

| Statement | Status | Witness |
|---|---|---|
| Dₙ ≤ C for all n, for some C ≤ 26 | False (exact) | n = 143: D = 27 |
| D is a function of J, or of J mod 3ᵏ | False (exact) | J = 37 gives D = 16 at n = 91 and D = 4 at n = 197. J = 1 gives D = 11 at n = 32 and D = 0 at n = 52 |
| An even step cannot raise D | False (exact) | From n = 142 to 143, D rises from 25 to 27 as the witness margin falls from 5 to 2 |
| The carried members fix the next K_fast | False (exact) | Entrants alone supplied the deepest member at 68 of 163 transfers |
| Positivity (B ≥ 0) bounds Δ | False (proved) | Theorem 3.1 |
| The rule b ≡ −n (mod 3) keeps D small | False (exact) | Every path step obeys it, including n = 143 (n + b = 219) |
| Outside the edge cases of Lemma 3.3, an odd step can lower D | False (proved) | Lemma 3.3 |

**Lineage of the record witness**
- Its root z = 409,803,098,816,337,050,708 (≡ 2 mod 3) lies in the step-112 window.
- Its step-141 ancestor is even and lies in E(141, b₁₄₂).
- It enters the family at step 142 as an entrant, with depth 30 and run 80 against a requirement of 75. That is
  margin 5, giving D = 25.
- Its margin carries it through the even step 142 → 143, reaching depth 31 with margin 2 and D = 27.
- It leaves at the next even step.

## 7. Leverage beyond direct orbit computation (task 7)

- **Computation.**
  - Knowing Dₙ requires a depth for every one of the Jₙ members. For n ≤ 200 that is 389,951 depth evaluations,
    126,641 of them at n = 123.
  - Checking survival over the same range takes 200 orbit steps.
  - Computing Dₙ also requires bₙ, so it cannot run ahead of the orbit.
- **Analysis.**
  - The proven transfer laws are lower bounds (§3).
  - The exact transfer T5 needs a second progression at every step and has no bounded phase state (§2).
  - The bound the route needs is strictly stronger than survival (Theorems 4.1 and 5.1(d)), and it reduces to
    Mahler-type digit control.

The route therefore gives no leverage independent of the orbit.

## 8. Findings by status

**Proved (unconditional)**
- T1–T5;
- Propositions 2.1–2.2;
- Theorems 3.1–3.2 and Lemmas 3.3–3.4;
- Theorem 4.1 and Theorem 5.1(a), (b) and (d);
- D₁₄₃ = 27, by exact computation.

**Conditional**
- Survival follows from any eventual bound Dₙ ≤ g(n) with g(n) < G(n), together with the finite check
  (Theorem 5.1(c)). The hypothesis is unproven, and for g ≡ C ≤ 26 it is false.

**Empirical (the path, n ≤ 200)**
- the running records of Dₙ;
- D = 0 at 4 of 163 steps;
- even-step changes in D range from −23 to +15;
- deepest-member sources: 70 carried, 68 entrant, 22 both, 3 at depth 0;
- the lineage of the record witness.

**Not shown**
- whether sup Dₙ is finite, or whether Dₙ grows;
- anything about the short-window regime beyond this one statistic;
- anything about survival.

## Reproduction

Run `python3 -I check.py > check_output.txt` (Python 3, standard library only, about 1 s). Checksums are in
`SHA256SUMS`.
