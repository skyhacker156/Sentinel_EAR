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
