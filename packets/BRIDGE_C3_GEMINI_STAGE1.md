# BRIDGE-001-B-C3 — Methodological review packet, STAGE 1 (neutral evidence)

Prepared 2026-12-19 for an independent methodological reviewer. Self-contained; no repository access needed. Activation NONE (design review only; no implementation, data or execution).

## Instructions to the reviewer

1. Assess the design using **only this Stage 1 document**.
2. Save your complete Stage 1 assessment (questions Q1–Q14 below, plus a provisional verdict: ADMIT / REVISE / STOP for design readiness) **before** you receive Stage 2. Do not edit it afterwards.
3. Stage 2 contains earlier reviews, an author rationale and change lists. It will be provided only after your Stage 1 assessment is saved. You will then be asked to reconcile and to list any change in judgment with its cause.
4. Disclose any prior exposure you have to earlier reviews or discussions of this design.

**What is excluded from Stage 1:** earlier reviewer verdicts and returns, author recommendations, adjudication narratives, change lists, and statements that particular problems have been resolved. Section headings inside the C3 extracts have been rewritten neutrally by the packet editor (marked [editor heading]); the body text under each heading is verbatim.

**Integrity.** Every extract is verbatim from the Git commit named. Reproduce any extract with `git show <commit>:<file> | sed -n '<a>,<b>p' | sha256sum`.

**Pending founder decision:** c_min = 0.05 (minimum certified share, C3-5) is an author proposal **pending founder approval**; review it as a proposed value.

## Navigation: where each element is defined

| Element | Location in this packet |
|---|---|
| Original scientific question, units, actions, loss, incompleteness types, bridges, original endpoints (§6 superseded by C3-5/C3-6) | E1 (base design §§1–8) |
| Inherited corrections (unit of exchangeability C1-1; B1 inputs C1-3; competing events C1-4; data floors C1-5; reverse guardrail C1-6; field check C1-7). C1-2 is superseded by C2-2 | E2 |
| Selective risk R*(λ), Z_d transform, sampling assumption, test statistic U, admissibility, development and confirmation rules (rules 7 and 9 amended by C3-4) | E3 (C2-2 rules 1–10) |
| Eligibility, records, distinct-departure minima, repeated cutoffs, first-cutoff sensitivity | E4 (C3-1) |
| Information available at T vs retrospective; tail linkage; concealment test | E5 (C3-2) |
| Scores, decision cells, grids, ties, correctness | E6 (C3-3) |
| Pre-data freeze; fit, select, freeze, confirm, report sequence; ε selection; B0 pool | E7 (C3-4) |
| Constant-action comparators, feasibility states and tests, comparator coverage, bridge coverage, c_min, superiority conditions, levels | E8 (C3-5) |
| G0–G9 decision table, per-bridge statuses, reverse rule, mixed outcomes, placebo definition and minima, secondary airports | E9 (C3-6) |

## E1 — Base design (full file)

Source: `BRIDGE-001-B_DESIGN.md` at commit `f367c7b31c0105c09ef721ca9a32e323b2169f6b`, full file. SHA-256 of extract: `9e455a855539235f0d202207d0551ca5c7869e42b79a52909a239cb8fde12b20`.

````text
# BRIDGE-001-B — Decision certification under delayed, possibly informative outcome availability: BTS design (Claude, candidate)

Sentinel Labs / Subutai / BRIDGE-001 · 19 December 2026 · **Design only.** No acquisition (BTS deferred until design review), implementation, execution or email. Independent verification reserved for Codex. Holds preserved; financial markets are a downstream application only and are not touched. Activation NONE.

Basis: BRIDGE-001-LIT (this branch), DSM-001-A/-C1 (`5905478`, `7c7f1ef`), TRX-001-B scoping (BOS primary; LGA and DEN for direction; PHX placebo).

## 1. Question

At decision time T, for each scheduled departure whose inbound aircraft has not yet arrived, can a declared bridge certify **retain, remove or reverse** of a propagation correction more often than the remove-default, at a fixed error ceiling, using only what was known at T?

## 2. Units, predictions and actions

- **Unit:** a BOS departure scheduled after T whose inbound leg (same tail number) has departed but not arrived by T.
- **Base prediction b:** departure delay predicted from schedule-time covariates only (carrier, hour, day of week, month), fitted on development data.
- **Correction z:** propagation term from the inbound leg's lateness observable at T, z = max(0, ℓ_T − s), where ℓ_T is the inbound's known lower bound on arrival delay at T and s is scheduled turn slack.
- **Actions:** p_m = b + m·z, m ∈ {+1 retain, 0 remove, −1 reverse}. Reverse is kept for continuity with OBS/DSM and is expected never to be certified; that expectation is a check, not a target.
- **Loss:** pinball with α = β = 1 (primary); α = 3, β = 1 (secondary, declared).

## 3. Three kinds of incompleteness (kept separate)

| Kind | In BTS reconstruction | Treatment |
|---|---|---|
| **Pending outcome** (started, not finished at T) | Inbound airborne; its arrival delay is known only to exceed ℓ_T; the unit's departure delay is unknown | Right-censored. Administrative given start time, so non-informative by construction for the inbound duration |
| **Competing events** | Cancellation or diversion of the inbound or the departure | Recorded as its own outcome class. Dependence on delay bounded by a declared sensitivity parameter Γ ∈ {1, 2}; never imputed as a delay |
| **Not-yet-reported / revised** | **Not observable**: monthly files hold final values only | Excluded from scope. No claim about reporting delay or data revision |

**Common shock.** Units at the same airport on the same day share weather and ATC state. Released outcomes from that day (departures completed before T) are therefore informative about pending units and **not** exchangeable with them.

## 4. Declared bridges (fixed before development data are seen)

- **B0 — between-day exchangeability.** Calibration uses earlier days only. Exchangeable by assumption, blind to today's shock.
- **B1 — same-day weighted.** Calibration adds today's released units with fixed weights w = ρ^(age in 30-min blocks), ρ = 0.8, following the weighted non-exchangeable form. The unbounded total-variation term is the bridge assumption, stated, not estimated.
- **B2 — DSM ball.** The B0 conditional law plus a total-variation ball of radius ε; ε is fixed on development data and frozen.

## 5. Certification rule

At each unit, under bridge B_k, certify action m if it is optimal for every conditional law the bridge admits: for B2 when the DSM-001-A sharp margin satisfies ε*(m) > ε; for B0/B1 when the conformal risk-control set at level 1 − α_c (α_c = 0.10) contains m alone. Otherwise **abstain**.

## 6. Endpoints and decision

- **Primary:** certification rate (certified units / eligible units) at certified-error ≤ 0.10 (certified units where m was not the realized-loss minimizer / certified units).
- **Baselines:** remove-default (certify m = 0 everywhere) and abstain-all.
- **Decision (confirmation set):**
  - **BRIDGE USEFUL:** some B_k has certified-error ≤ 0.10 (one-sided 95% upper bound, cluster bootstrap by day) **and** a certification rate above remove-default's at the same error constraint.
  - **NO ADVANTAGE:** error constraint met but no rate advantage.
  - **INVALID BRIDGE:** certified-error upper bound > 0.10.
  - **INCONCLUSIVE:** fewer than 200 eligible units, or a degenerate interval.
- **Direction and placebo:** LGA and DEN replicate the BOS sign only; PHX placebo uses units with no airborne inbound and must show no certification advantage.

## 7. Data and isolation (for review; acquisition separately authorized)

- BTS On-Time Reporting Carrier records: one development month and two disjoint confirmation months, with the months named and hashed before acquisition.
- **Concealment:** a reconstruction function returns, for cutoff T, only records whose actual times are ≤ T, plus schedules. Tests must show identical decisions when every post-T field is replaced.
- Cutoffs T every 30 minutes, 06:00–22:00 local.
- No market data, credentials, paid resources or email.

## 8. Stop rules

- STOP on licence, access or integrity failure, or if any reconstruction leaks a post-T field.
- STOP after development if no bridge meets the error ceiling. The confirmation months stay sealed.
- No reruns, re-tuning of ρ, ε, Γ or α_c after development, or substitution of airports or months.

## 9. Non-claims

No claim about reporting delay, revision, causality of propagation, operational value, novelty of theory, or any market application. A BRIDGE USEFUL outcome would show only that one declared bridge certifies decisions on retrospective BOS reconstructions at the stated error.

## 10. Stages

B (this design) → Codex review → founder BTS acquisition authorization → I (implementation, fixture tests) → CAL (development) → E1 (confirmation, single use).
````

## E2 — Corrections C1-1 to C1-7 (§2 only)

Source: `BRIDGE-001-B-C1_ADJUDICATION.md` at commit `f367c7b31c0105c09ef721ca9a32e323b2169f6b`, lines 24–49. SHA-256 of extract: `99b49aaec38fcb082a7d651c5723a4b0936b5770692bd7c69abcc2abaa65103b`.

````text
## 2. Corrections to BRIDGE-001-B (replace the named sections; all else stands)

**C1-1 · Unit of exchangeability (replaces §4 B0).** B0 calibrates across **days**, not flights. Each calibration day contributes one record: its count of certified units and count of certified-wrong units at each threshold. Days are assumed exchangeable within the season; flights within a day are never treated as exchangeable.

**C1-2 · Certification rule and control target (replaces §5).**
- Each unit gets a margin score under the bridge (for B2, the DSM sharp margin ε*(m) minus the frozen ε; for B0/B1, the conformal margin of the best action).
- Certify the best action when its score is at least a threshold λ; otherwise abstain.
- **Selective risk** at λ: R(λ) = Σ_days wrong-certified(λ) / Σ_days certified(λ).
- λ is chosen on **development days** by fixed-sequence testing over a fixed descending grid: starting from the strictest λ, accept each λ while the day-clustered one-sided 95% upper bound of R(λ) is ≤ 0.10, and stop at the first failure. The last accepted λ is frozen.
- **Status of the guarantee:** for B0 under day exchangeability this is a high-probability selective-risk bound of the learn-then-test type. For B1 and B2 the bound additionally depends on the unverified bridge assumption, so the 0.10 ceiling is a **hypothesis tested on confirmation days**, not a theorem.
- Secondary: joint error rate Σ wrong-certified / Σ eligible.

**C1-3 · B1 inputs (amends §4 B1).** Same-day information enters only as residuals y − b of released flights. Report at each T the **held share**: flights scheduled to depart before T that have not departed. Stratify B1's confirmation results by held-share tercile, fixed on development.

**C1-4 · Competing events (replaces the §3 competing-event row and Γ).**
- **Primary estimand:** completed flights only. Cancelled and diverted units leave the numerator and denominator.
- **Report:** competing-event share among eligible units, overall and by held-share tercile.
- **Secondary (worst case):** every cancelled or diverted unit that was certified counts as wrong, whatever the action.
- Γ is removed.

**C1-5 · Decision rule (amends §6).** INCONCLUSIVE also when fewer than **20 distinct confirmation days** contain a certified unit (D_eff < 20). The two confirmation months must supply at least 40 calendar days.

**C1-6 · Reverse (amends §2 and §6).** Reverse is a guardrail, not an alternative. Certifying reverse on any unit raises `MISSPECIFICATION_FLAG` for that bridge. Its reverse certifications count as wrong, and a flagged bridge cannot be declared BRIDGE USEFUL.

**C1-7 · BTS field check (amends §7).** Before acquisition is authorized, confirm in the BTS field documentation that the records carry tail number, scheduled and actual gate and wheels times, cancellation and diversion indicators, and enough origin and destination detail to link inbound to outbound legs. If any is missing, STOP at the acquisition review.
````

## E3 — Rule C2-2 (replaces C1-2)

Source: `BRIDGE-001-B-C2_SPEC.md` at commit `f367c7b31c0105c09ef721ca9a32e323b2169f6b`, lines 7–68. SHA-256 of extract: `551c124e414ea2b650a85b0ee74e3455df5feb84a75f4391671afbd2765e6949`.

````text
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
````

## E4 — C3-1 · Eligibility, records and counting (amends §2) [editor heading]

Source: `BRIDGE-001-B-C3_SPEC.md` at commit `52b241a6c5c92e3fe03ab7cdff88b50b6e32bf4b`, lines 17–34. SHA-256 of extract: `0505fc5f23cb9cba817553da61b152f8bac2f85247f624f64b220caf16ac78be`.

````text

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
````

## E5 — C3-2 · Information boundary and linkage (amends §7) [editor heading]

Source: `BRIDGE-001-B-C3_SPEC.md` at commit `52b241a6c5c92e3fe03ab7cdff88b50b6e32bf4b`, lines 36–62. SHA-256 of extract: `49ab9db6f6dfac729950bdc09c64102fe86715a4fd974504dedce96ff124a194`.

````text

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
````

## E6 — C3-3 · Scores, ties and grids (amends §5) [editor heading]

Source: `BRIDGE-001-B-C3_SPEC.md` at commit `52b241a6c5c92e3fe03ab7cdff88b50b6e32bf4b`, lines 64–100. SHA-256 of extract: `92f76f73b6561fe8828b8845579079a3ae01c29a8a112991f667694657301077`.

````text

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
````

## E7 — C3-4 · Fitting, calibration, selection and confirmation (amends §§2, 4 and C2-2 rules 7, 9) [editor heading]

Source: `BRIDGE-001-B-C3_SPEC.md` at commit `52b241a6c5c92e3fe03ab7cdff88b50b6e32bf4b`, lines 102–144. SHA-256 of extract: `6ee9f97cbeb675cf81360ec00cb88fb318c9d213f17fd28a7839bc44ab5fcceb`.

````text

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
````

## E8a — C3-5 · Comparators and primary decision (replaces §6 baselines) [editor heading] — part 1

Source: `BRIDGE-001-B-C3_SPEC.md` at commit `52b241a6c5c92e3fe03ab7cdff88b50b6e32bf4b`, lines 146–183. SHA-256 of extract: `91242d775eb9f7a3eef79b2b5eb9012e3fc9437d19aa7e382e279b2ed245afd0`.

````text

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
````

## E8b — C3-5 — part 2 (comparator test levels)

Source: `BRIDGE-001-B-C3_SPEC.md` at commit `52b241a6c5c92e3fe03ab7cdff88b50b6e32bf4b`, lines 186–186. SHA-256 of extract: `f51b61ab87543cf63cc0538ae6fb9bf6a7339b17d50aa51566bcd051da054930`.

Note: Lines 184–185 and 188–198 of this file are author rationale about multiplicity and comparator choice; withheld until Stage 2.

````text
- The comparator tests are shared across bridges and run at 0.05 each.
````

## E9 — C3-6 · Decision table (replaces §6 decision) [editor heading]

Source: `BRIDGE-001-B-C3_SPEC.md` at commit `52b241a6c5c92e3fe03ab7cdff88b50b6e32bf4b`, lines 201–249. SHA-256 of extract: `4221a352a165b8d60630b05764f92c9ff8adc5dabebcaf952f9c67a9c8604f46`.

````text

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
````

## Neutral review questions

Q1. Is the scientific question in E1, as narrowed by E4, E5 and E8, coherent and stated at an appropriate scope? Identify any change from the original question that you consider material.
Q2. Are the constant-action comparators (E8) an appropriate reference for a superiority claim? Are their FEASIBLE / INFEASIBLE / UNRESOLVED states and the resulting comparator coverage well defined?
Q3. Is the equivalence between R*(λ) ≤ 0.10 and E[Z_d] ≤ 0 (E3) correctly stated and applied, including to the comparator tests (E8)?
Q4. Is the coverage estimand K_k and its test (E8) appropriate? Comment on c_min = 0.05 (pending founder approval).
Q5. Are the significance levels and multiplicity treatment across ceiling, coverage and comparator tests, and across the three bridges, adequate for the superiority conclusion?
Q6. Is the G0–G9 table (E9) complete, mutually exclusive and deterministic? Can any result override a minimum-data or STOP gate?
Q7. Is the fit → select → freeze → confirm sequence (E7) sound? Does treating development as selection-only with frozen components support valid confirmation inference under the stated assumptions?
Q8. Are the score construction, decision cells, grids and tie rules (E6) well defined and reproducible? Is the B0/B1 interval-inside-cell rule a valid certification criterion for absolute loss?
Q9. Is the ε-selection rule for B2 (E7 step 1) appropriate, or does it introduce dependence between the bridges' results?
Q10. Are the information boundary, the retrospective tail-linkage restriction and the extended concealment test (E5) adequate to prevent post-cutoff leakage?
Q11. Is the record-level estimand with distinct-departure minima (E4) appropriate given repeated cutoffs?
Q12. Is the placebo (E9) diagnostic for the claim being tested? Are its eligibility rule and its effect on the verdict appropriate?
Q13. What are the material threats to validity from the i.i.d.-days assumption, seasonality, serial dependence and small samples, and are they adequately bounded or disclosed?
Q14. List material blockers to design readiness, if any, distinguishing them from non-blocking improvements.

**Requested output:** answers to Q1–Q14, a list of material blockers, and a provisional verdict (ADMIT / REVISE / STOP for design readiness). Do not assess data acquisition or implementation.
