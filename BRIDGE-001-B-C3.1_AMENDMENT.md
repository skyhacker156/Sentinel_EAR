# BRIDGE-001-B-C3.1 — Final bounded amendment

Claude (author), 2026-12-19. Founder dispatch SUBUTAI — BRIDGE-001-B-C3.1. Base
candidate `52b241a6c5c92e3fe03ab7cdff88b50b6e32bf4b`. Documentary only: no
implementation, simulation, acquisition or execution. Activation NONE.

Each item below replaces or adds to the named C3 or C1 text. Every other
provision of the base design, C1, C2-2 and C3 stands unchanged.

## C3.1-1 · Coverage threshold (amends C3-5)

c_min = **0.05**, frozen.
- It is a **prospective research-utility threshold**: the smallest certified
  share of eligible records that the study treats as non-trivial for the
  research question.
- It carries **no operational or economic meaning**, and no claim about the
  value of certification to an airline or any other user depends on it.

## C3.1-2 · B2 radius ε (replaces the ε text in C3-3 "B2 score" and C3-4 step 1)

**Definition of ε\*(m).** Units: total-variation distance, dimensionless, in
[0, 0.5].
- P is the frozen B0 conditional law of y for the record: the development
  residual pool shifted by b.
- m's cell has lower boundary l_m and upper boundary u_m (C3-3), with an
  infinite boundary omitted.
- Under absolute loss, a law's medians leave m's cell only if mass moves across a
  boundary. So:

  ε\*(m) = min over m's finite boundaries of { 1/2 − P(y < l_m) for the lower
  boundary; 1/2 − P(y > u_m) for the upper boundary },

  floored at 0.
- m̂ is the action whose cell contains the B0 median (C3-3).

**Grid.** ε ∈ {0.00, 0.02, 0.04, …, 0.20}: 11 values, endpoints 0.00 and 0.20,
spacing 0.02. Justification, using no outcomes:
- ε\* is bounded by 0.5 by construction.
- A radius of 0.20 already requires the B0 law to place at least 70% of its mass
  on one side of a cell boundary before anything is certified. Larger radii would
  leave B2 certifying almost nothing, whatever the data.
- The 0.02 spacing matches the finest step of the B2 λ grid (C3-3), so the
  combined requirement ε\*(m̂) ≥ ε̂ + λ moves in steps no coarser than either grid.

**Deterministic selection rule** (development month D; uses no correctness
labels W):
- S_B2(ε) is the share of D's eligible records that B2 certifies at λ = 0, i.e.
  with ε\*(m̂) ≥ ε.
- S_B0 is the share B0 certifies at γ = 0.90.
- ε̂ = the **smallest** grid value with S_B2(ε) ≤ S_B0.
- S_B2 cannot increase in ε, so the rule is well defined.
- A tie (S_B2(ε) = S_B0) qualifies.
- These shares depend on development outcomes only through the B0 residual pool.

**No qualifying value.** If S_B2(0.20) > S_B0, B2 is **NOT SELECTED** for this
design. It is treated as having no λ̂ under C3-6 gate G2.

The author-proposal note and the reviewer-substitution clause in C3-4 step 1 are
**deleted**. There is no discretion over ε.

## C3.1-3 · B1 temporal boundary (amends C3-3 "B0 and B1 score" and C3-2 for B1)

- **Which records B1 may add.** Only records whose departure was completed
  **strictly before** cutoff T.
- **Timestamp.** The BTS actual gate-departure time, interpreted in the origin
  airport's local time on the record's scheduled flight date. Departure is
  complete when actual gate departure < T. A departure exactly at T is excluded.
- **Day membership.** A departure belongs to the scheduled flight date. A
  departure whose actual gate departure falls after midnight is never released
  for any cutoff on the scheduled date.
- **Age.** In 30-minute blocks, measured from the actual gate-departure time to
  T.
- **Scope.** C3-2's "actual times ≤ T" masks for other fields are unchanged.

The written time-zone and cross-midnight confirmation remains an acquisition
prerequisite (C1-7).

## C3.1-4 · Clarifications

**(a) Multiplicity scope (amends C3-5).** The comparator FEASIBLE and INFEASIBLE
tests run at one-sided a = 0.05 each and are **unadjusted gates**. Under the
asymptotic assumptions of C2-2:
- Every claim of BRIDGE USEFUL is an intersection-union conclusion. Making one
  falsely needs at least one false rejection. If a bridge null is true, that
  probability is at most 0.05/3 per bridge, or 0.05 across the three bridges. If
  a comparator null is true, it is at most 0.05.
- So **P(false BRIDGE USEFUL) ≤ 0.05** in every configuration of true and false
  nulls.
- No control is claimed for the TRIVIAL gate (G4). With two unadjusted tests,
  P(false TRIVIAL) can reach about 0.10. That error only withholds a USEFUL
  verdict, which is conservative.
- No control is claimed for INVALID or for per-bridge descriptive statuses.

**(b) B2 dependence on B0.**
- B2's law is the frozen B0 law, its m̂ is chosen from the B0 median, and ε̂ is
  selected against B0's development share.
- B2 and B0 results are therefore **positively dependent by construction**. They
  are not separate lines of evidence.
- The Bonferroni bound in (a) holds whatever the dependence. Agreement between
  B0 and B2 must not be reported as corroboration.

**(c) Concentration diagnostic (adds to C3-6).** For each bridge on confirmation:
- **Concentration.** M_k = max_d C_d / Σ_d C_d.
- **Leave-one-day-out.** Recompute the confirmation ceiling estimate Z̄ and the
  coverage estimate V̄ with the day of largest C_d removed.
- **Flag.** CONCENTRATED is raised if M_k > 0.25, or if removing that day turns
  either point estimate to the failing side (Z̄ > 0 or V̄ ≤ 0).
- **Decision status.** Report-only qualifier. It is attached to any verdict
  involving the bridge ("BRIDGE USEFUL — CONCENTRATED"). It cannot change the
  gate outcome.

**(d) C1-7 wording (replaces the field list in C1-7; requirement otherwise
unchanged).**
- The required fields are:
  - tail number;
  - **scheduled gate departure and arrival times**;
  - **actual gate departure and arrival times**;
  - **actual wheels-off and wheels-on times**;
  - cancellation and diversion indicators;
  - origin and destination detail sufficient to link inbound to outbound legs.
- If any is missing, STOP at the acquisition review.
- Scheduled wheels times are not required.
- No information-boundary rule changes. The acquisition prerequisites stand:
  - written terms;
  - time zone and cross-midnight handling;
  - month pins;
  - licence, access and integrity checks;
  - founder authorization.

## C3.1-5 · Provenance of the C3 methodological review

`gemini/methodological-returns` @ `0c6c404dfd7dc3570f82257cc55ba9f5ecfc0372`,
`BRIDGE001B_C3_GEMINI_METHODOLOGICAL_RETURN.md` (SHA-256
`14810f480be6f07309398b5ff41ebea89f55c96dca8a6543a0d84bbab858963b`).

**Classification: non-author, non-blinded methodological review.**
- The reviewer disclosed earlier exposure to the C1 and C2 reviews.
- It received Stage 1 and Stage 2 in the same turn, so its Stage 1 answers were
  written with Stage 2 available.
- **Blinding was not achieved for this review.** No blind-first claim is made
  for it.
