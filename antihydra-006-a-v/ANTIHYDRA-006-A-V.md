# ANTIHYDRA-006-A-V | REVISE for closure

Independent targeted review of skyhacker156/Sentinel_EAR at dbacfff037ef337af79dd4b36c62de969a83063f. The supplied SHA-256 matches. Prior context included a summary of the candidate's STOP and directional claims. I used independent integer calculations through the existing endpoint 200 only. No new census or orbit extension.

**Keep STOP — NO INDEPENDENT LEVERAGE as a decision about this attempt.** Revise the mathematical scope before closure. No further research is required. Unrelated STOP decisions preserved. Activation NONE.

## 1. Exact phase and transfers

T1–T4 check out. With q = 2^(B+1), M = n+B+1 and 7·3ⁿ = 2ᴹQ+r, the first possible term is 1+q(Q+[r≥2ⁿ]). For k≤n, qQ reduces to −r·2⁻ⁿ modulo 3ᵏ. Odd steps keep M fixed. Even steps add three places, so lifting r by 2ᴹ(Q mod 8) before multiplying by three gives the stated update. The count follows by subtracting the two endpoint floors. The T3 even estimate gives J′≤(3J+13)/8, which by integrality is ≤J for J≥1.

T5's filtered set and depth maximum are correct, taking zero when the set is empty. Inverting the odd and even branches gives residues 1 and 2·3⁻¹ modulo 2^(B′+2). The endpoint inequalities allow Uₙ+1 as a preimage and can lose Lₙ from the image. Retain the image-in-window filter in both progression descriptions. “Carries all” without that filter is unjustified.

## 2. Direction and finite checks

For positive counts on both sides, a retained deepest member increases maximum depth by at least one. On odd steps the floor logarithm increases by at most one except for a possible two-level jump when J+1 is a power of three. The one-unit drop limit assumes retention. On even steps a deepest member needs both margin ≥3 and retention to guarantee a rise. Include loss of the sole qualifying deepest member at Lₙ in the even exceptions too. These are sufficient conditions, with no general monotonicity conclusion.

I iterated from (8,0), counted the progression by integer endpoints, and computed depths by y ← y−⌊y/3⌋ until remainder 2 modulo 3. Among 158 adjacent pairs with both counts positive, all 77 odd transfers were nondecreasing and all 12 qualifying even transfers rose. No odd sole-deepest boundary loss occurred. **The power-of-three trigger occurred 11 times** at n = 39, 41, 54, 56, 58, 79, 102, 162, 170, 171, 188. For example J goes from 2 to 6 at 39. None reached 3(J+1), so no two-level jump occurred. Replace “no edge cases” with that narrower observation. Counts of 163 destination observations include steps where the preceding D is undefined.

## 3. Positivity and reachability

For J≥1, write h = ⌊log₃ J⌋. The complete residue block guarantees depth ≥h. Only aₙ has depth ≥n in the window and its depth is exactly n since 8 has no predecessor. Thus 0≤Δ≤n−h, with equality at the top exactly when sₙ>B. The B=0 odd subsequence establishes the off-path obstruction. For B=bₙ≥0, current safety is equivalent to D≤n−1−h. The two ceilings differ by one where defined. This is neither a claim of attainment of both ceilings nor a characterization of the entire safe prefix by one current inequality. For J=0 the step is safe and D undefined.

## 4. Exact witness

At n=143 I obtained b=76 and 101 terms. The unique maximum depth is 31 at 1+780·2⁷⁷. Thus K_fast=32 and D=31−4=27. This safe step refutes every all-index C≤26. It cannot refute an eventual bound with an unspecified starting index, contrary to §8's wording.

## 5. Conditional implication

At a final run start the actual point belongs to F, giving D=n−h≥G(n). The stated lower estimate for G tends to infinity. Hence a uniform constant bound on the applicable tail excludes late final-run starts. Universal survival also requires safety before the cutoff, including any early run that would finish later. A tail statement alone can be vacuous after halting. For Theorem 4.1 take integral C≥0 (or floor it) and treat k>n as automatic by maximum depth, avoiding negative window indices.

## 6. Strength of the condition

For k=h+C+1≤n the bound excludes the actual dangerous point and all dangerous competitors of depths k through n−1. For k=n the competitor range is empty. For k<n this is an additional test, and step 143 separates local safety from the C=26 test. No separation of global survival from existence of some finite C follows. Remove “the converse fails” as a global theorem and limit strictness to demonstrated local distinctions. Neither growth nor boundedness on the path was established.

## 7. Finite state and STOP

J alone fails, independently confirmed at n=32 and 52 with J=1 and D=11 and 0. The explicit recursion uses extra digits and entrants. Expanding a computation into many progressions supplies no lower bound on a compressed representation. No input/output model or proof of distinguishable states is supplied. Even unbounded D on the path is open. Withdraw the finite-state impossibility claim in the summary and §§2, 7. Describe the depth evaluation count as the cost of this implementation. The lack of a useful upper estimate from these lemmas justifies stopping here. It does not exclude other estimates or algorithms.

## 8. Prior adjudication

Verified claude/antihydra-005-b at 3d4acd478725633c37901d9a9d1acddb3e053c85 and its recorded artifact digest. The candidate adds a separate record without changing that artifact. **AVERAGED-TRANSLATE BASELINE ONLY — SHORT-WINDOW REGIME UNRESOLVED** is appropriate. CRT gives 2ᵏN_{L,B} per period and the exact translate mean. Qualify full-period existence by N_{L,B}>0 as in the original Theorem 2, and specify L=40 for the step-40 comparison. Retain the depth identity and local consequences without blanket endorsement of global strictness in 005-B Theorem 3(e). No reclassification or modification of the original is needed.
