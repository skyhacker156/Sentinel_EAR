# BND-003-A-C — Ruling out a pre-deadline gate departure (Claude)

Sentinel Labs / Subutai / BND-003-A · 16 December 2026 · Independent mathematical review; documentary and mathematical only. No code, simulations, flight data, publication, operational or financial activity. MINI closed. HFX-001 STOP. Activation NONE.

Dispatch: `BND-003-A_Claude.txt` on `dispatch/bnd-003-a-c` at fabc3b99a7e67d1c080c24e19c52967bc41afe06.

## 1. Observable history and exact condition

- **History at T (H_T):** the schedule version, the displayed aircraft A, A's status with its own observation time t_obs ≤ T, any departure estimate, and the timestamp precision. Later records can score outcomes only.
- **Compatible continuation:** any operating sequence consistent with H_T. It is defined by:
  - the operating aircraft α, chosen from the feasible set 𝒜(H_T): A plus every eligible aircraft that could reach the gate;
  - α's gate-in time;
  - its turn;
  - the gate-out time X.
- **Gate-out, not takeoff:** X is pushback. Cancellation is recorded separately and is not a departure.
- **Exact condition.** For each aircraft α, let ρ_α be the earliest gate-out time over all compatible continuations using α. The claim holds if and only if both of these are true:
  - ρ_α ≥ D for every α in 𝒜(H_T);
  - at least one compatible continuation operates the flight.
- **For A:** ρ_A = t_obs + d_min + τ_min, where:
  - d_min is the shortest possible time from the airborne observation to gate-in, and is at least 0;
  - τ_min is the true lower limit on the turn, not a planning minimum.
- **Sufficient-only bounds:**
  - a hypothesised turn minimum;
  - an estimated flight time remaining;
  - a published estimated departure time.

  Each can confirm the claim when it clears D, but failing one proves nothing.
- **When a counterexample is required:** refuting the claim takes an attainable continuation that is consistent with H_T and has X < D.

## 2. Two continuations identical through T

Both continuations below show the same display through T, with A airborne.

- **c₁:** A operates. It reaches the gate at 09:56 and pushes back at 10:16. The claim holds.
- **c₂:** after T, the flight is swapped to an eligible aircraft A′ already on the ground. It pushes back at 10:00, which is before D.

Nothing visible by T separates them; the swap decision comes later. What would separate them:

- the actual assignment at pushback, which is in the future and cannot be observed at T;
- the station's list of eligible substitutes visible at T.

**The illustrative numbers.** If status is fresh (t_obs = T) and d_min = 0, then ρ_A = 09:55 + 20 = 10:15 = D. This is equality, so the aircraft-level claim holds, with zero slack. Any of these flips it:

- **Stale status:** with t_obs = 09:54 and d_min below 1 minute, gate-out can be 10:14. A 1-minute staleness is enough.
- **Turn minimum not verified:** a true turn floor of 19 minutes gives 10:14.
- **Timestamp precision:** if the airborne report has minute precision, t_obs could be earlier than T.

With equality at zero slack, any uncertainty in the inputs refutes the claim.

## 3. If tail continuity is unknown

- **Aircraft-level statement (supportable):** "A cannot push back before D." This holds iff t_obs + d_min + τ_min ≥ D.
- **Flight-level statement:** this requires a bound over every possible substitute.
- **The weakest useful substitute-proof bound** does not require knowing the actual tail. It requires that no eligible aircraft (right type, crewable) be on the ground at the station, or able to reach the gate by D − τ_min, given what is visible at T.
  - This can hold at a single-aircraft outstation. It almost never holds at a hub.
  - Public displays usually do not show the station's aircraft inventory.
- **Observation versus assumption:** the displayed assignment at T is an observation. Its holding through D is an assumption about a future assignment and must be stated as such.

## 4. A probability bound

A claim of the form Pr(X ≥ D | H_T) ≥ 1 − δ needs all of the following:

- point-in-time archives of exactly what was visible at T;
- a regime indicator visible at T, such as a disruption state, station or time band;
- evidence that, within the regime, swap rates and below-minimum turn rates stay inside a stated range across the regime change. Irregular operations raise swap rates, so a δ estimated on calm days does not transfer.
- dependence handled explicitly: disruptions link flights, so intervals must be clustered by day and station.

No BND-002 loss thresholds apply here, because this claim is a binary exclusion, not absolute error.

## Smallest evidence that changes the verdict

All of these together:

- a substitute-free station at T, meaning no eligible aircraft can be ready by D;
- a time-stamped airborne fix with t_obs + d_min + τ_min ≥ D, carrying slack at least as large as the timestamp precision;
- a verified turn floor.

Without the first item, the flight-level claim fails regardless of the other two.

## Verdicts

**Flight-level claim: REFUTED UNDER STATED ASSUMPTIONS.** Continuation c₂ is consistent with everything visible by T and pushes back at 10:00. The aircraft-level claim holds only at equality, given fresh status, d_min ≥ 0 and a hard 20-minute turn floor.

**Historical testability: not testable from retrospective public records.** Records published later can show the operating tail and the gate-out time, but they cannot reconstruct the assignment or status visible at T. The claim is testable only going forward, with contemporaneous, time-stamped captures. Even then, substitution frequency is the measurable quantity, not the claim itself.
