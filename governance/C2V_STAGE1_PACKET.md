# BRIDGE-001-B-C2-V — Stage 1 neutral evidence packet

Blind-first verification under SL-GOV-BLIND-FIRST-001. Verbatim line-range extracts from frozen commit
`f367c7b31c0105c09ef721ca9a32e323b2169f6b`. No source artifact is modified. Each extract can be reproduced and checked with:

    git show f367c7b31c0105c09ef721ca9a32e323b2169f6b:<file> | sed -n '<a>,<b>p' | sha256sum

Withheld until your Stage 1 assessment is committed: review returns, author adjudication narratives, author comparisons, field-check conclusions and prior board entries.

## Extract: `BRIDGE-001-B_DESIGN.md` lines 1–69

Base design (as amended by C1 and C2 below). SHA-256 of extract: `9e455a855539235f0d202207d0551ca5c7869e42b79a52909a239cb8fde12b20`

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

## Extract: `BRIDGE-001-B-C1_ADJUDICATION.md` lines 24–49

Corrections C1-1 to C1-7 only (§2). §1 and §3 withheld: they contain review findings and author rulings. SHA-256 of extract: `99b49aaec38fcb082a7d651c5723a4b0936b5770692bd7c69abcc2abaa65103b`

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

## Extract: `BRIDGE-001-B-C2_SPEC.md` lines 7–68

Rule C2-2 (replaces C1-2). Header lines 1-6 withheld: they contain an author assertion about the scope of the change. SHA-256 of extract: `551c124e414ea2b650a85b0ee74e3455df5feb84a75f4391671afbd2765e6949`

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

