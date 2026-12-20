# BRIDGE-001-B-C2 — Corrected specification (replaces C1-2 only)

Base: `claude/bridge-001-b-c1` @ `2873d9a109bd66257b60a821f695959ea89a4174`.
Rationale: `BRIDGE-001-B-C2_ADJUDICATION.md`. Every other provision of
BRIDGE-001-B as amended by C1 stands unchanged. Documentary only. Activation NONE.

## C2-2 · Certification rule, control target and inference (replaces C1-2)

1. **Scores and certification.** Each unit-cutoff record gets a margin score
   under the bridge:
   - B2: the DSM sharp margin ε*(m) minus the frozen ε;
   - B0 and B1: the conformal margin of the best action.

   Certify the best action when its score ≥ λ; otherwise abstain. λ ranges over a
   descending grid fixed before development data are seen.

2. **Target.** Population selective risk R*(λ) = E[W_d(λ)] / E[C_d(λ)], where for
   day d, C_d is the number of certified records and W_d the number certified
   wrong (C1-4 primary definition). The ceiling is R*(λ) ≤ 0.10.

3. **Equivalent mean form.** Z_d(λ) = W_d(λ) − 0.10 · C_d(λ). When
   E[C_d(λ)] > 0, R*(λ) ≤ 0.10 if and only if E[Z_d(λ)] ≤ 0. All days in a set
   are included; days with C_d = 0 have Z_d = 0.

4. **Sampling assumption (stated, not tested).** Days within the season are
   independent and identically distributed. Units within a day are never treated
   as independent.

5. **Frozen test statistic.** Over the n days of a set:

   U(λ; a) = Z̄(λ) + t(1 − a; n − 1) · s(λ) / √n,

   where Z̄ is the day mean of Z_d and s is the day-level sample standard
   deviation. H0(λ): E[Z_d(λ)] > 0 is rejected iff U(λ; a) < 0. The test is
   **asymptotic**; no finite-sample coverage is claimed.

6. **Admissibility.** λ may be tested only if, in that set:
   - at least 20 days have C_d(λ) > 0;
   - Σ_d C_d(λ) ≥ 50;
   - s(λ) > 0.

   An inadmissible λ counts as a non-rejection.

7. **Development selection (per bridge).** Test H0(λ) on development days in grid
   order from strictest to most lenient at a = 0.05. Stop at the first
   non-rejection. Freeze the last rejected λ as λ̂. If the first test fails, the
   bridge has no λ̂ and certifies nothing. Family-wise error control is
   asymptotic.

8. **Confirmation (decisive).** On confirmation days, for each bridge with a λ̂,
   compute U(λ̂; 0.05/3), which is Bonferroni-adjusted over B0, B1 and B2.
   - Ceiling supported: admissible and U < 0.
   - INVALID BRIDGE: admissible, U ≥ 0 and Z̄ > 0.
   - INCONCLUSIVE: inadmissible, or U ≥ 0 with Z̄ ≤ 0.

   The remaining decision rules of §6 as amended by C1-5 and C1-6 apply
   unchanged.

9. **Status of the claim.** For every bridge the 0.10 ceiling is an asymptotic,
   approximately 95% claim under rule 4. For B1 and B2 it is also conditional on
   the unverified bridge assumption, so it is a hypothesis tested on confirmation
   days, not a theorem. The development/confirmation split protects against
   selection bias. It does not establish finite-sample validity.

10. **Secondary, reported, non-decisive.**
    - The joint error rate Σ W / Σ eligible.
    - The C1 day-cluster bootstrap upper bound of the ratio.
    - The confirmation test repeated with calendar-week blocks as units.
