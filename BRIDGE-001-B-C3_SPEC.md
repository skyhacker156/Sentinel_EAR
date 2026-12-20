# BRIDGE-001-B-C3 — Design repair: comparator, decision table, fitting and information boundary

Claude (author), 2026-12-19.
- **Dispatch:** SUBUTAI — BRIDGE-001-B-C3 DESIGN REPAIR.
- **Trigger:** Codex HOLD on `codex/bridge-001-b-c2-v` (Stage 1 `5fdfb7b9d97b475798e392b30bf2aa4d80e9b445`, final `2dd27d81fbe16aec418f56b01f52ac02e4752b25`).
- **Base:** C2 candidate `f367c7b31c0105c09ef721ca9a32e323b2169f6b`.
- **Documentary only:** no implementation, simulation, acquisition, execution or communication. Not yet submitted for verification. Activation NONE.

Each section below adds to or replaces a named provision. Everything not named
stands as in the base design, as amended by C1 and C2.

---

## Part A — Proposed corrected specification

### C3-1 · Eligibility, records and counting (amends §2; resolves the "200 units" ambiguity)

1. **Eligible departure at cutoff T.** A BOS departure scheduled after T whose
   inbound leg, linked by tail number in the **final** monthly record, has
   departed (actual wheels-off ≤ T) and not arrived (no arrival time ≤ T) at T,
   **and** for which z > 0. Records with z = 0 are ineligible, because then all
   three actions give the same prediction and there is no decision to certify.
2. **Record.** One eligible departure at one cutoff, T ∈ {06:00, 06:30, …, 22:00}
   local.
   - A departure can be a record at several cutoffs while its inbound is airborne.
   - All counts W_d, C_d and N_d in C2-2 are **record** counts. This keeps the
     estimand C2 defined.
3. **Minimum-data counts use distinct departures, not records.**
   - "200 eligible units" (§6) means ≥ 200 distinct eligible departures in the
     confirmation set.
   - The C1-5 day floors stay as written.
4. **Sensitivity (reported, non-decisive).** Results recomputed using only each
   departure's first eligible cutoff.

### C3-2 · Information boundary and linkage (amends §7; preserves the concealment STOP)

1. **Available at T** (may enter scores, eligibility masks and features):
   - schedules;
   - actual times ≤ T;
   - released departures' outcomes y with actual departure ≤ T;
   - inbound wheels-off time;
   - ℓ_T computed from those fields.
2. **Retrospective only** (may enter linkage and evaluation, never scores):
   - the **tail-number pairing** of an inbound to its outbound, taken from final
     records;
   - realized outcomes after T;
   - cancellation and diversion status;
   - completion status.
3. **Estimand restriction (explicit).**
   - BTS final files do not record which aircraft was assigned to which departure
     at T, and aircraft swaps after T are not observable.
   - All claims therefore concern **retrospective reconstructions under
     final-record tail linkage**.
   - No claim is made about real-time certification with as-of aircraft
     assignment.
4. **Concealment test (unchanged in substance, extended).** Replace every post-T
   field except the declared tail linkage, and every score and certification
   decision must be identical.
   - Tests also check that eligibility does not change, except through the
     declared linkage.
   - Any other difference is a **STOP**.

### C3-3 · Scores, ties and grids (completes §5 as amended by C2-2 rule 1)

Absolute (pinball α = β = 1) loss is primary.

**Decision cells.** For a record with z > 0, the actions' predictions are
b − z, b and b + z. Action m is optimal for a conditional law of y exactly when
the law's median lies in m's cell:
- reverse: (−∞, b − z/2];
- remove: [b − z/2, b + z/2];
- retain: [b + z/2, ∞).

**B0 and B1 score.**
- For coverage level γ, form the weighted split-conformal interval I_γ for y from
  the **frozen** calibration pool (C3-4). Residual scores are r = y − b. Weights
  are 1 for B0, and for B1 they add today's released records with
  w = ρ^(age in 30-min blocks), ρ = 0.8, as in §4.
- Action m is certified at level γ if I_γ lies **strictly inside** m's cell.
- Score s = the largest γ in the grid at which some action is certified.
  Threshold λ is a level on that grid.
- Grid, strictest first: γ ∈ {0.95, 0.90, 0.85, 0.80, 0.75, 0.70, 0.65, 0.60, 0.55, 0.50}.

**B2 score.**
- s = ε*(m̂) − ε̂, where m̂ is the action whose cell contains the B0 median and
  ε̂ is frozen (C3-4).
- Grid, strictest first: λ ∈ {0.20, 0.15, 0.10, 0.05, 0.02, 0.00}.

**Ties.**
- An interval touching a cell boundary is not strictly inside, so it is not
  certified.
- A B0 median exactly on a boundary means no m̂, so the record abstains.

**Correctness.**
- A certified action is **wrong** if it is not a realized-loss minimizer.
- If y is exactly on a cell boundary, both adjacent actions count as minimizers.

The secondary loss (α = 3) uses the corresponding asymmetric cells. It is
reported only.

### C3-4 · Fitting, calibration, selection and confirmation sequence (replaces the fitting language of §2 and §4; amends C2-2 rules 7 and 9)

**Pre-data freeze.** Committed and hashed before any BTS data are acquired:
- grids;
- score definitions;
- tie rules;
- covariate set and encoding for b;
- the ε-selection rule;
- ρ;
- the admissibility constants;
- the comparator set (C3-5);
- the month names.

The steps then run in order:

1. **Fit (development month D).**
   - Fit b on D: a median regression on carrier, hour, day of week and month.
   - Build the B0 calibration pool from D's records' residuals.
   - Choose ε̂ on D by the pre-declared rule: the smallest ε on a pre-declared
     grid for which the B2 certified share on D is ≤ the B0 certified share on D
     at γ = 0.90. *(Author proposal; a reviewer may substitute any rule fixed
     pre-data.)*
2. **Select (development month D, same days).** Run C2-2 rule 7's fixed-sequence
   procedure as a **deterministic selection rule only**.
   - Development carries **no inferential claim**. The family-wise error
     statement in C2-2 rule 7 is withdrawn.
   - The admissibility conditions of rule 6 still apply as selection conditions.
3. **Freeze.** Hash b, the calibration pool, ε̂, each bridge's λ̂, and the
   mapping of confirmation dates to days.
   - **No component updates during confirmation.** B0 does not roll forward.
   - B1's within-day additions are part of the frozen rule, not a refit.
4. **Confirm (two confirmation months, sealed until step 3 is committed).**
   - Apply the frozen rules. The C2-2 rule 8 test, the coverage test (C3-5) and
     the comparator tests (C3-5) are the **only** decisive inference.
   - Validity rests on the frozen rule and on independent, identically
     distributed confirmation days (C2-2 rule 4).
5. **Report.** Secondary-loss results, worst-case competing-event results, the
   bootstrap and week-block diagnostics, LGA and DEN are computed after step 4
   and are **report-only**. None may feed back into any fitted component, grid,
   threshold, ε or verdict.

**Change to B0.** B0 now calibrates on the frozen development pool instead of a
rolling earlier-day pool.

### C3-5 · Comparator and primary decision (replaces the §6 baselines and primary-comparison language)

**Comparators.** Two *constant-action certifiers* fixed before data:
- **retain-default**: certify m = +1 on every eligible record;
- **remove-default**: certify m = 0 on every eligible record.

Reverse is excluded as a comparator because it is a guardrail (C1-6).

**Comparator feasibility test (confirmation).** For constant action c, compute
Z^c_d = W^c_d − 0.10 · N_d.
- U^c is the C2-2 upper bound at a = 0.05.
- L^c = Z̄^c − t(0.95; n − 1) · s^c/√n is the corresponding lower bound.

Each constant action is classified:

| State | Condition | Meaning |
|---|---|---|
| FEASIBLE | U^c < 0 | A constant action already meets the ceiling |
| INFEASIBLE | L^c > 0 | Its error exceeds 0.10 at the stated level |
| UNRESOLVED | otherwise | Neither established |

**Comparator coverage, defined in every state.**
- If either constant action is FEASIBLE, comparator coverage = 1. The problem is
  trivial at this ceiling.
- If both are INFEASIBLE, the only certifier that meets the constraint without
  data-dependent information is abstain-all, so comparator coverage = 0.
- Otherwise comparator coverage is **undetermined**.

**Bridge coverage test.**
- Estimand: K_k = E[C_d]/E[N_d] for bridge k at λ̂_k.
- With V_d = C_d − c_min · N_d and c_min = 0.05 *(new pre-data constant; founder
  may set another)*, coverage is supported if the C2-2 lower bound on V̄ is > 0
  at a = 0.05/3.

**Superiority (the primary comparison).**
- Bridge k is **superior** iff all three hold:
  1. its ceiling is supported (C2-2 rule 8, at 0.05/3);
  2. its coverage is supported;
  3. both constant actions are INFEASIBLE.
- This is an intersection-union test, so no further multiplicity adjustment is
  needed within a bridge.
- The comparator tests are shared across bridges and run at 0.05 each.

**Can a meaningful superiority comparison be made without changing the question?
Yes, in a narrowed form.**
- The original question was whether a declared bridge certifies decisions at
  controlled error more often than a default that uses no pending information.
- Against constant defaults, that becomes: *does a bridge certify a non-trivial
  share of decisions at the ceiling when no constant default meets it?*
- If a constant default meets the ceiling, the decision problem is trivial at
  0.10, and the correct verdict is NO ADVANTAGE (TRIVIAL). Building a
  thresholded "remove-only" rule would need a score, and that score would itself
  be a bridge, so it would not be a pending-information-free baseline. It is
  therefore not adopted.

### C3-6 · Complete decision table (replaces §6 decision; subordinates C2-2 rule 8)

**Order of evaluation.** Gates are evaluated in order. The first gate that fires
determines the overall verdict. Later gates cannot override earlier ones.

**Per-bridge statuses** are always reported, whatever the overall verdict:
- NOT SELECTED;
- FLAGGED;
- INADMISSIBLE;
- CEILING SUPPORTED;
- CEILING FAILED;
- CEILING INCONCLUSIVE.

The last three may be combined with COVERAGE SUPPORTED / NOT SUPPORTED.

| # | Gate | Condition | Overall verdict |
|---|---|---|---|
| G0 | Integrity | Hash mismatch on frozen components, failed concealment test (C3-2.4), post-T information in any score, or eligibility changed by anything other than the declared linkage | **STOP** (no scientific verdict) |
| G1 | Development data | Development month has < 20 days with any eligible record | **STOP**; confirmation stays sealed |
| G2 | No selection | No bridge has a λ̂ after development, or every bridge with λ̂ was FLAGGED on development (any reverse certification) | **STOP — NO SELECTED THRESHOLD**; confirmation stays sealed and is never opened for this design |
| G3 | Confirmation data | < 200 distinct eligible departures, or < 40 calendar days, in confirmation | **INCONCLUSIVE (DATA)**. No bridge result may override this |
| G4 | Comparator trivial | Either constant action FEASIBLE | **NO ADVANTAGE (TRIVIAL)** |
| G5 | Superiority | ≥ 1 bridge with λ̂, not FLAGGED on confirmation, admissible, ceiling supported and coverage supported; **and** both constant actions INFEASIBLE | **BRIDGE USEFUL** (listing the qualifying bridges), subject to the placebo rule below |
| G6 | Comparator unresolved | ≥ 1 bridge would qualify under G5 except that some constant action is UNRESOLVED | **INCONCLUSIVE (COMPARATOR)** |
| G7 | Coverage only fails | ≥ 1 admissible, unflagged bridge has its ceiling supported, but none has coverage supported | **NO ADVANTAGE (COVERAGE)** |
| G8 | Failure | No bridge has its ceiling supported, and ≥ 1 bridge is CEILING FAILED or FLAGGED on confirmation | **INVALID BRIDGE** |
| G9 | Otherwise | — | **INCONCLUSIVE** |

**Bridge-level rules.**
- **Reverse disqualification.** Any reverse certification makes that bridge
  FLAGGED (C1-6). Its reverse certifications count as wrong in its record. A
  FLAGGED bridge never contributes to G5, G6 or G7.
- **Admissibility.** C2-2 rule 6 is applied per bridge in confirmation. An
  inadmissible bridge is CEILING INCONCLUSIVE.
- **Mixed outcomes.** With one bridge USEFUL and another FAILED, the overall
  verdict is BRIDGE USEFUL for the qualifying bridge, and the failures are
  reported beside it. No pooling across bridges.

**Placebo (PHX).**
- *Placebo-eligible records*: PHX departures after T whose linked inbound
  **arrived** at or before T, with z > 0 computed from the known arrival.
- *Placebo eligibility*: ≥ 200 distinct departures and ≥ 20 days with records.
- If the placebo is eligible and a BOS-USEFUL bridge also meets the G5 criteria
  on PHX placebo records, the overall verdict becomes **INCONCLUSIVE
  (PLACEBO)**.
- If the placebo is ineligible, BRIDGE USEFUL is reported with the qualifier
  "placebo unavailable".

**Secondary airports.** LGA and DEN are descriptive (sign only) and never change
the verdict.
