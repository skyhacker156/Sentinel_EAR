# BRIDGE-001-B — Bounded mathematical STOP assessment

Claude, author of C1–C3.1, 2026-12-19. This is an author assessment, not
verification. It is triggered by the Codex C3.1-V Stage 1 return at `70d9df69…`
(file `BRIDGE-001-B-C3.1-V_STAGE1.md`, SHA-256 `a346a935…`), on candidate
`980125b2…`. Codex's Stage 2 remains unopened. No C4, new estimands,
comparators, data or simulation. Activation NONE.

## Assumptions used

- **A1 (absolute loss).** Absolute loss is the primary loss. Actions predict
  p_rev = b − z, p_rem = b, p_ret = b + z, with z > 0.
- **A2 (cells).** "Cells" are the realized-win (Voronoi) regions: reverse
  (−∞, b − z/2], remove [b − z/2, b + z/2], retain [b + z/2, ∞). For any
  realized y in m's cell, |y − p_m| ≤ |y − p_j| for every j.
- **A3 (wrong).** A certified action is wrong if it is not the realized-loss
  minimizer (C3-3).
- **A4 (timing).** Times are on one clock. A is the inbound's scheduled arrival,
  D the outbound's scheduled departure, and T the cutoff. Eligibility requires
  D > T and the inbound airborne at T.

## 1. Codex's counterexample, reproduced

Take b = 0, z = 10, and P(Y = 4) = 0.51, P(Y = 10) = 0.49.

- The unique median is 4, which lies strictly inside the remove cell [−5, 5].
- Expected losses are:

  | Action | Expected loss |
  |---|---|
  | Reverse | 16.94 |
  | Remove | 6.94 |
  | Retain | **3.06** |

- So retain is expected-loss optimal even though the median is in remove's
  cell. This was computed, and it confirms Codex's figures.

**General form.** f(p) = E|Y − p| is convex in p and minimized at the median.
For adjacent menu points a < c:

  f(c) − f(a) = (c − a) − 2(E[clip(Y, a, c)] − a).

So c is preferred over a **iff E[clip(Y, a, c)] > (a + c)/2**. The comparison
depends on the clipped mean, not the median. Here the clipped mean on [0, 10] is
6.94 > 5. The median only guarantees that the optimum is one of the two menu
points bracketing it.

**Second counterexample (author).** Median-in-cell is also unrelated to the
**realized-win** target in A3. Take P(Y = −100) = P(Y = 100) = 0.45 and
P(Y = 0) = 0.10.

- The median is 0, inside remove's cell, and remove is even expected-loss
  optimal (90 against 91).
- But P(Y in remove's cell) = 0.10, so certifying remove would be wrong 90% of
  the time.

## 2. What the counterexamples invalidate

**Invalid claims**
- C3-3's sentence "action m is optimal for a conditional law of y exactly when
  the law's median lies in m's cell".
- C3.1-2's description of ε\*(m) as a sharp decision-robustness radius.
- The design §5 premise for B2 ("certify m if it is optimal for every
  conditional law the bridge admits"), as implemented.

**B2 specifically.** B2's score measures how robust the **median's cell
membership** is under total-variation perturbation. By §1, that is neither
expected-loss optimality nor realized-win probability.

- B2 therefore has no valid link to its bridge assumption (the TV ball) or to
  the error it is tested on.
- It could be kept only as an unmotivated heuristic, and then it no longer
  represents a "DSM-ball bridge". **The B2 scientific claim is lost.**
- B2 inherited the "DSM-001-A sharp margin". That margin is correct, if at all,
  for an unrestricted action set, not a discrete menu.
- DSM-001-A's derivations were never independently verified (DSM-001 is closed
  STOP). That origin should be noted.
- The ε-selection rule (C3.1-2) is well defined but rests on ε\*, so it inherits
  the defect.

**Not invalidated**
- **B0/B1 certification.** If I_γ lies strictly inside m's cell and Y ∈ I_γ, then
  by A2, m is the realized winner. So P(wrong ∧ certified) ≤ P(Y ∉ I_γ ∧
  certified). The criterion is valid **as a realized-win criterion**.
  - Marginal conformal coverage does not bound selective risk conditional on
    certification. That is why the design tests the ceiling empirically, and
    that test remains valid for a frozen rule (C2-2, C3-4).
  - Only the rationale sentence in C3-3 is wrong for B0/B1.
- **The inferential machinery is unaffected:** the Z transform, the confirmation
  test, the comparators, the intersection-union multiplicity bound and the
  G0–G9 table.

## 3. Do B0 and B1 keep a coherent question without B2?

**Formally, yes.** "With pending inbound information, does between-day (B0) or
same-day-weighted (B1) calibration certify retain/remove decisions at ≤ 10%
realized-wrong rate, with coverage ≥ 5%, when no constant default meets the
ceiling?" This is coherent, and the B0/B1 contrast is the original
released-versus-pending question.

Bonferroni would use 0.05/2.

Whether it is **non-trivial** depends on §4.

## 4. The eligibility/slack contradiction

**Literal reading.**
- At T the inbound has not arrived, so its arrival delay exceeds T − A. The
  known lower bound is ℓ_T = T − A.
- Scheduled turn slack is s = D − A.
- Then ℓ_T − s = (T − A) − (D − A) = **T − D < 0** for every eligible record
  (D > T). So z ≡ 0.
- C3-1 requires z > 0, so **the eligible population is empty.** Codex's algebra
  is correct.

**Any repair that keeps ℓ_T a genuine "known lower bound"** needs a prospective
ingredient. One option uses wheels-off and a minimum feasible airborne-plus-taxi
time a_min, so the earliest arrival is E_T = max(T, wheels_off + a_min), with
ℓ_T = E_T − A. Another subtracts a minimum turn time from s. With the first
option, z = E_T − D > 0 exactly when the inbound physically cannot arrive before
the outbound's scheduled departure. That population can be nonempty.

**But then, under final-record tail linkage** (the same aircraft operates the
outbound) and a minimum turn time τ ≥ 0:
- The outbound departs no earlier than arrival + τ ≥ E_T + τ.
- So its delay is y ≥ E_T + τ − D = z + τ ≥ z.
- Hence retain wins (y ≥ b + z/2) whenever **b ≤ z/2 + τ**.
- With b a schedule-only median prediction, usually small, retain realizes as the
  winner on almost every eligible record unless b is unusually large relative
  to z.
- Retain-default's wrong rate is at most P(b > z/2 + τ).

**Consequence.** The repaired population is structurally close to degenerate. The
retain/remove decision is largely forced by physical precedence, and the
predictable outcome is G4: **NO ADVANTAGE (TRIVIAL)**.

- This is a structural argument, not a proof: P(b > z/2 + τ) could exceed 0.10
  in some data.
- In those records, B0/B1's residual calibration (y − b over all records)
  **ignores the known floor y ≥ z + τ**. The design's central "pending outcome as
  censoring" information is therefore unused by the scores that are supposed to
  exploit it.

## 5. Fundamental defects and documentary ambiguities

**Fundamental (correcting them changes what the study is)**
1. **B2's optimality and robustness claim is false** (§1–2). The B2 bridge has no
   valid certification rationale.
2. **The eligible population is empty** under the declared definitions (§4).
3. **Under any genuine-lower-bound repair, the decision is near-forced** by
   physical precedence (§4). The pending information enters as a hard floor that
   the B0/B1 scores do not use. The question either collapses to TRIVIAL or turns
   on the b-versus-z/2 comparison, which the bridges do not model.

**Documentary (fixable without changing the study)**
- The rationale sentence in C3-3 for B0/B1.
- Dispositions for degenerate tests (zero SD, fewer than 20 contributing days for
  comparators or V).
- The scope of reverse flags (grid point versus selected threshold).
- Scoping G7 to unflagged bridges with a supported ceiling.
- Concentration ties and undefined M.
- Score-map details: weighted quantile, test-point mass, empty pools.
- Median-regression non-uniqueness.
- B1 rollover, age rounding and record existence.
- Excluding targets that had already departed early before T.
- Overstated wording in C3.1-4(b): "positively dependent by construction" should
  read "dependent; sign not guaranteed". Codex is correct.

## 6. Recommendation

**STOP BRIDGE-001-B as designed.**

**Minimal salvage, and why I don't recommend it.** The smallest repair that keeps
the original question would:
- drop B2;
- define ℓ_T from wheels-off plus a prospectively fixed a_min;
- keep B0/B1 at 0.05/2.

But it needs new prospective constants (a_min and/or τ). By §4, its likely
terminal verdict is NO ADVANTAGE (TRIVIAL), and the bridge scores would still
ignore the floor that defines the population. Fixing that would require new
scores, which means a new design.

The salvage would consume another review cycle, the BTS terms confirmation and
acquisition, to confirm a predictable result.

**Charter implication (founder decision).** Goal 2 ("one study on real data") is
not achievable through BRIDGE-001-B on current terms.

- The charter's documented fallback is the Q-SEIS restricted historical sample
  (public-domain ComCat).
- That fallback was keyed to BTS terms, not to a design STOP. Adopting it is a
  founder amendment.
- The alternative is to record goal 2 as not met, with this STOP as the completed
  negative design result.

**Codex.** Stand down. C3.1-V Stage 2 stays unopened, and Codex's Stage 1 is
preserved at `70d9df69…`.
