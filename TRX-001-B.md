# TRX-001-B: merged CAS-001-B / TRX-001-B protocol (design only) | Status: FREEZE-READY

Claude, 2026-12-14. Founder-direct dispatch ("SUBUTAI — TRX-001-B"), carrying GPT adjudication items 1–10. Design only. No acquisition, implementation, historical execution or financial activity. HFX-001 STOP preserved. Activation NONE. Minimum compute: none run. Nothing here is frozen until GPT and the founder adopt it in a freeze commit.

## 0. Pins and checks

| Input | Commit | Check (run here) |
|---|---|---|
| CAS-001-A | 6eeaa8b695fd3c218fe0b1b04c4eca82133766e9 | SHA-256 matched in TRX-001-A §0 |
| TRX-001-A | 9458326614ee5fc01a9e268688c4d92f00465bd3 | `sha256sum -c TRX-001-A.sha256`: OK |
| Gemini review + Claude adjudication | de7e7d15affe30e30ecdcb6206a0f44f6656a89b | `sha256sum -c TRX-001-A-V.sha256`: both OK |

This branch is cut from de7e7d1. This document supersedes CAS-001-A §10 and TRX-001-A §7 wherever they differ. Defects in those sections that this protocol corrects are listed in §12.

## 1. Question and estimand

**Primary question.** At BOS in calendar 2024, does a historical-disturbance measure H, built only from departures completed earlier, improve out-of-sample prediction of a turning aircraft's outbound gate-departure delay by at least δ = 0.5 min (mean absolute error), beyond the following?
- the remaining turnaround R;
- a contemporaneous outstanding-departure state (B, A, D);
- the completed-flow index C1;
- calendar and carrier controls.

**Estimand scope (bounded).** Rows exist only where the inbound aircraft's next BOS departure was actually operated by the same tail. That row-selection uses post-hoc information: BTS records the tail that flew, not the planned tail. All results are therefore conditional on the outbound having been operated by the same tail. That information selects rows only; it never enters a predictor.

## 2. Data (acquisition separately authorized; none performed)

- **Source:** BTS Reporting Carrier On-Time Performance, 12 monthly files, January–December 2024. Each file covers all airports, so one set of 12 files serves BOS, LGA, DEN and PHX.
- **Fields:** FL_DATE, OP_UNIQUE_CARRIER, TAIL_NUM, ORIGIN, DEST, CRS_DEP_TIME, DEP_TIME, DEP_DELAY, CRS_ARR_TIME, ARR_TIME, ARR_DELAY, CRS_ELAPSED_TIME, CANCELLED, DIVERTED. Cause-of-delay fields are not loaded.
- **Window:** 2024 lies wholly before the BTS Technical Directive #41 cause-code change (CAS-001-A §1). The DST transition dates 2024-03-10 and 2024-11-03 are excluded for all airports.

## 3. Timestamp integrity (GPT item 8)

1. **Absolute clock.** All event times are converted to UTC using IANA zones: BOS and LGA America/New_York, DEN America/Denver, PHX America/Phoenix (which has no DST).
2. **Scheduled departure:** FL_DATE + CRS_DEP_TIME in the origin's zone.
3. **Actual departure (gate-out):** scheduled departure + DEP_DELAY minutes. This is signed arithmetic, so there is no midnight-rollover ambiguity.
   - Consistency check against DEP_TIME hhmm, treating "2400" as 0000.
   - **STOP** if the mismatch rate exceeds 0.5% of flown BOS departures.
4. **Scheduled arrival:** scheduled departure UTC + CRS_ELAPSED_TIME.
   - Checked against CRS_ARR_TIME hhmm in the destination zone.
   - **STOP** above a 0.5% mismatch.
5. **Actual arrival (gate-in):** scheduled arrival + ARR_DELAY.
6. **Guard band.** An event counts as "observed by t" only if its time is ≤ t − 1 min.
7. **Named limitation.** Times are carrier-reported at minute resolution and are not independently timestamped.

## 4. Unit, prediction point and outcome

- **Pair:** an inbound BOS flight with valid tail, followed by that tail's next BOS departure on the same local day with scheduled ground time ≤ 4 h (CAS-001-A §2), excluding diverted inbounds.
- **Prediction point:** t = inbound actual gate-in (UTC).
- **R:** scheduled outbound departure − t, in minutes (may be negative).
- **Outcome Y:** outbound DEP_DELAY in minutes (gate departure, not wheels-off).
- **Infeasible requirement dropped.** CAS-001-A's swap-rate requirement cannot be met, because BTS has no planned-tail field (§12). It is replaced by: **STOP** if missing or placeholder tails exceed 2% of flown BOS departures.
- **Selection audit (descriptive).** Count the BOS inbounds that have no same-tail same-day BOS outbound, reported by B decile. This uses post-hoc information and enters no model.

## 5. Contemporary state (GPT items 1–3)

All state measures use only (a) the published schedule and (b) departure events observed by t − 1.

### 5.1 Outstanding-departure proxy (cancellation-blind)

**B(t)** = the number of BOS departures j, excluding the pair's own outbound, such that:
- the scheduled departure falls in [t − 120, t − 1] min; and
- no gate-out was observed by t − 1.

**Membership never depends on CANCELLED, DIVERTED, or any gate-out time after t − 1.** A flight that is later cancelled is treated exactly like a flight that is still delayed. It stays in B until its scheduled time ages out of the 120-minute window, because at t it is indistinguishable from a delayed flight. This upholds GPT item 1: future cancellation outcomes cannot determine membership.

Consequences:
- B measures *scheduled-but-not-observed-departed* flights, not physical aircraft at gates.
- Pre-emptive cancellations, which real-time dispatch would already know about, add noise ("ghost" members). That noise is accepted and bounded by the 120-minute window.
- Window sensitivities of 60 and 180 min are reported descriptively and bear no classification.

**A(t)** = the sum of (t − scheduled departure_j) over the members of B, in minutes (age-weighted backlog, at most 120 per member).

**D(t)** = the number of BOS departures scheduled in [t, t + 60), from the schedule, including flights later cancelled. The schedule is known in advance, so this is not leakage. Named limitation: BTS reports the final CRS schedule, so same-day retimings are invisible.

**Audit only (enters no model).** The share of B members that were later cancelled, by B decile.

### 5.2 Completed-flow index (preserved for comparison)

**C1(t)** = the median DEP_DELAY of BOS departures with gate-out in [t − 60, t − 1].
- If fewer than 3 such departures exist, C1 = 0 and the indicator C1_thin = 1.
- Both C1 and C1_thin enter every model that contains C1.

### 5.3 Partition property

At any t, every BOS departure scheduled before t − 1 falls into exactly one class:
- in B (not observed departed);
- in the C1 set (departed in [t − 60, t − 1]);
- eligible for H (departed before t − 60);
- outside all windows.

State and history are therefore disjoint by construction.

## 6. Historical disturbance (GPT item 4)

**H(t)** = Σ max(0, DEP_DELAY_j − 15) · exp(−(t − gateout_j)/120) over BOS departures j with gate-out in [t − 360, t − 60).

- H uses only departures **completed at least 60 min before t**. These are cleared disturbances, disjoint from B (outstanding) and from C1 (the last hour).
- The 15-minute threshold is the standard on-time definition.
- The decay constant τ = 120 min is frozen. τ = 60 and τ = 240 are descriptive sensitivities.
- **H_PHX(t):** identical construction from PHX departures, at the same UTC instant t (placebo).

## 7. Traffic-management initiatives: feasibility (GPT item 7)

**Finding: point-in-time reconstruction for 2024 is NOT VERIFIED and is treated as unavailable.**
- The public ATCSCC Advisories Database shows only roughly the last 15 days of advisories, so it cannot reconstruct 2024. This session's network policy blocked www.fly.faa.gov (HTTP 403), so the claim was checked through search records only.
- The FAA's ASPM Advisories module searches all advisories in the NTML data warehouse and summarizes ground delay programmes and ground stops. ASPM is account-controlled, and Claude could not verify public access.
- A third-party compilation claims a 2000–2026 archive. It is not an official source and is not adopted.
- Advisories carry issuance identifiers and times (ADVZY number, ADL time), and ground delay programmes carry UTC start and end times. Point-in-time reconstruction is therefore possible in principle if the archive is obtained.

**Consequences (fixed now):**
1. The primary analysis runs **without** TMI status.
2. **Claim bound:** any HISTORY-BENEFIT result is reported as "H adds information beyond a state summary that excludes traffic-management status; part or all of it may be TMI status". No claim of intrinsic history dependence is permitted.
3. **Pre-freeze amendment path only.** If the founder obtains an official 2024 advisory export with issuance times *before* the freeze commit, two indicators are added to every model from M2 onward:
   - TMI_DEST(t): a ground stop or ground delay programme in effect at t for the outbound's destination;
   - TMI_BOS(t): the same for BOS.
   - "In effect" means according to the latest advisory issued by t − 1, with cancellation advisories honoured by their issue time and planned end times never extended by later advisories.
   - The destination matters because a ground stop or ground delay programme holds departures bound for the affected airport at their origin.
4. TMI status is never added after the freeze.

## 8. Models and fitting (GPT item 8: baseline misspecification)

- **Loss alignment.** Median (least absolute deviation) regression, fitted with an exact linear-programming solver, because the endpoint is mean absolute error. Heavy delay tails would make OLS fitted to MAE inconsistent.
- **Base controls, all models:**
  - s(R);
  - carrier × hour-of-day (scheduled outbound local hour) fixed effects;
  - day-of-week fixed effects;
  - month fixed effects.
- **Splines.** s(·) is a natural cubic spline with 4 degrees of freedom, R with 5. Knots are set at training-fold quantiles. **All state variables enter as splines,** so that nonlinearity in the state cannot be absorbed by H.
- **Nested models:**
  - M0 = base
  - M1 = M0 + s(C1) + C1_thin
  - M2 = M0 + s(B) + s(A) + s(D) [+ TMI only via §7.3]
  - M3 = M2 + s(C1) + C1_thin
  - M4 = M3 + s(H)
  - M4p = M3 + s(H_PHX) (placebo)
  - M3x = M3 with expanded state: s(B) and s(A) at 8 degrees of freedom plus B × four hour-block interactions
  - M4x = M3x + s(H)
- **Cross-validation.**
  - Fold = ISO week number mod 4, giving 4 folds; each fold is predicted from a fit on the other three.
  - Every calendar month therefore appears in training, which fixes CAS-001-A's unestimable month-by-month fixed effects (§12).
  - Overnight operational reset limits serial dependence across week boundaries.
  - All endpoints use pooled out-of-fold predictions.

## 9. Inference and classification (GPT items 5, 6)

**Effect.** For an added block, Δ = MAE(smaller model) − MAE(larger model), in minutes. Positive means the added block helps.

**CI.** 95% percentile interval from a stationary day-block bootstrap:
- mean block length 7 days, 2,000 replicates, frozen seed;
- applied to pooled out-of-fold absolute errors.

Calendar days are resampled jointly across BOS, LGA, DEN and PHX, so every comparison and the placebo difference are paired by date. Models are not refitted inside the bootstrap; the CI therefore excludes fitting variance, which is declared as a limitation.

**Four-way label, δ = 0.5 min (mutually exclusive and exhaustive), with CI = [L, U]:**

| Label | Rule |
|---|---|
| PRACTICAL BENEFIT | L ≥ +0.5 |
| PRACTICAL EQUIVALENCE | L > −0.5 and U < +0.5 |
| PRACTICAL DETERIORATION | U ≤ −0.5 |
| INCONCLUSIVE | any other CI (it crosses +0.5 or −0.5 without meeting a rule above) |

- Proof of exclusivity: BENEFIT with EQUIVALENCE would need 0.5 ≤ L ≤ U < 0.5; DETERIORATION with EQUIVALENCE would need −0.5 < L ≤ U ≤ −0.5; BENEFIT with DETERIORATION would need 0.5 ≤ L ≤ U ≤ −0.5. All are impossible, and INCONCLUSIVE is the complement.
- A CI entirely inside (0, 0.5) is EQUIVALENCE. It may carry the descriptive flag "statistically positive, practically null". The flag never changes the label (the lexicographic rule).

### 9.1 Primary endpoint and TRX classification

Δ_H = MAE(M3) − MAE(M4) at BOS.

| TRX-001-B result | Conditions |
|---|---|
| **HISTORY-BENEFIT** | BOS Δ_H is PRACTICAL BENEFIT, **and** the point estimate of Δ_H is > 0 at both LGA and DEN, **and** the BOS placebo Δ_Hp = MAE(M3) − MAE(M4p) has L < +0.5, **and** the paired difference Δ_H − Δ_Hp has L > 0, **and** the robustness version Δ_Hx = MAE(M3x) − MAE(M4x) at BOS has L ≥ +0.5 |
| **HISTORY-EQUIVALENT** | BOS Δ_H is PRACTICAL EQUIVALENCE |
| **HISTORY-DETERIORATION** | BOS Δ_H is PRACTICAL DETERIORATION |
| **INCONCLUSIVE** | All other cases, with subtype: I-wide (BOS label INCONCLUSIVE), I-unreplicated, I-placebo, or I-spec (failed the M3x robustness gate) |

These outcomes are mutually exclusive: the last three depend only on the BOS label, and HISTORY-BENEFIT requires the BOS label BENEFIT. Each HISTORY-BENEFIT is reported with the §7 claim bound.

### 9.2 Secondary comparisons (labelled, no composite claim)

Each uses the four-way label at BOS, with LGA and DEN point estimates shown for direction:
- **S1** M0 → M1: C1's incremental information (CAS-001-B test (i)). M0 + C1_PHX is reported alongside as the placebo.
- **S2** M0 → M2: incremental information of the outstanding-departure state.
- **S3** M1 versus M2: MAE(M1) − MAE(M2), backlog state against C1 head to head.
- **S4** M2 → M3: C1 beyond the state.

### 9.3 Descriptive audits (no labels)

- **T3 censoring:**
  - in the top B decile, the share of prediction points with C1_thin = 1;
  - Spearman correlation of C1 with B within the top B decile;
  - BOS recovery episodes (B above its frozen month-1 90th percentile until it falls back to that level), Kaplan–Meier with episodes still open at local midnight censored, compared with the naive mean over completed episodes.
- **T4 amplification (CAS-001-B test (ii)):** the transmission slope of max(0, −R) on Y in the top decile by B and, separately, by C1, compared with 1, with bootstrap CI. If the top B decile covers fewer than 30 distinct days, T4 is reported as underpowered.
- Window and τ sensitivities (§5.1, §6), and the cancelled-member and selection audits (§4, §5.1).

## 10. Cross-airport dependence (GPT items 8, 9)

- **BOS is primary.** LGA and DEN are **directional replication only.** Only their point-estimate signs enter §9.1, and no pooled or independent-trial inference is made. BOS and LGA share Northeast weather and network shocks, so sign agreement is weaker evidence than independence would imply. The report states this.
- **PHX placebo:** the same construction at the same UTC instants. It carries national network state but not BOS-local disturbance. Date-paired bootstrapping makes Δ_H − Δ_Hp a paired contrast.
- Gemini's shuffling objection does not apply: there is no shuffled or time-shifted placebo.

## 11. Execution order and STOP rules

1. Freeze commit (GPT + founder). This includes the TMI decision under §7.3.
2. Codex synthetic verification (§13) passes in full and is published.
3. Founder authorizes acquisition of the 12 BTS files (separate decision).
4. **Predictors only:** build R, B, A, D, C1, H and H_PHX with the outcome column not loaded. Run the timestamp checks (§3) and the real-data future-invariance audit:
   - for 1,000 random pairs, perturb every field of every event after t − 1, including CANCELLED;
   - all predictors must be bit-identical.
   - Publish the predictor-file hash.
5. Join the outcome and run once. No interim looks and no refits after scoring.

**STOP if any of the following:**
- a timestamp mismatch above 0.5% (§3);
- missing or placeholder tails above 2%;
- missing required fields above 2% of candidate pairs;
- any failure of the future-invariance audit;
- the outcome loaded before step 4 publishes;
- any protocol change after data access;
- any SV failure (§13) left unresolved before acquisition.

## 12. Defects in earlier documents corrected here

1. **TRX-001-A §4 cancellation rule.** Excluding later-cancelled flights used a future outcome. Replaced by cancellation-blind membership (§5.1), upholding GPT item 1 and Gemini §1.1.
2. **CAS-001-A §2 swap rule.** "Next *scheduled* departure by this tail" is not observable in BTS, which records only the tail that flew. The swap rate cannot be measured. Replaced by the bounded estimand (§1) and the tail-quality STOP.
3. **CAS-001-A §10 cross-validation.** Rolling month blocks with carrier × hour × month fixed effects leave test-month fixed effects unestimable. Replaced by week-mod-4 folds and additive month fixed effects.
4. **TRX-001-A §7 classification overlap.** Replaced by the lexicographic four-way rule (§9), adopting Gemini §1.4 and GPT item 5.
5. **Loss mismatch.** An OLS fit evaluated on MAE is replaced by median regression.
6. **Linear state entry.** Splines for all state terms, plus the M3x robustness gate, address the possibility that H proxies state nonlinearity (Gemini §1.5).

## 13. Independent synthetic verification for Codex (GPT item 10)

Codex works **from this frozen text only**. It writes its own synthetic generator and its own reference computations, without access to any Claude implementation. Implementation and verification must not share code. Codex publishes the generator, seeds, outputs and pass/fail results on its own branch. Every check has zero tolerance unless a threshold is stated.

| ID | Requirement | Pass criterion |
|---|---|---|
| SV1 | Future invariance: at 10,000 random t, randomly alter every field of every event after t − 1 (times, delays, CANCELLED, DIVERTED) | R, B, A, D, C1, C1_thin, H and H_PHX bit-identical |
| SV2 | Cancellation blindness: flip the eventual CANCELLED flag of any flight not departed by t − 1 | No predictor changes; a later-cancelled flight stays in B until its scheduled time is more than 120 min before t |
| SV3 | Partition (§5.3) at every t | B, the C1 set and the H set are pairwise disjoint, and their union equals all departures scheduled before t − 1 inside the windows |
| SV4 | Timestamp known-answer cases (≥ 30, hand-specified): cross-midnight departures, "2400", early (negative) delays, the PHX no-DST conversion, excluded DST dates, CRS_ELAPSED arrival construction, and the ±1 min guard band | All match |
| SV5 | Negative control ("Markov world"): BOS-like single queue with stochastic capacity outages; Y depends only on true backlog and R; 2024-like volume (~80k pairs, 366 days) | ≥ 18 of 20 seeds HISTORY-EQUIVALENT, 0 of 20 HISTORY-BENEFIT |
| SV6 | Positive control ("hidden-state world"): add a persistent unobserved deficit driven by past excess delays, raising Y, calibrated to a true Δ_H ≈ 1.5 min | ≥ 16 of 20 seeds HISTORY-BENEFIT; this is also the power check at δ |
| SV7 | Omitted-state demonstration: Markov world, but B and A removed from the baseline | Δ_H labelled PRACTICAL BENEFIT in ≥ 16 of 20 seeds (shows the confound the design removes); reported, not a gate on real data |
| SV8 | Classifier: a grid of (L, U) including exactly ±0.5 and L = U | Exactly one label each, matching §9; same for the §9.1 composite over all condition combinations |
| SV9 | Cross-validation and bootstrap: no test row's ISO week is in its training set; dates resampled jointly across airports; same seed gives bit-identical CIs | All hold |
| SV10 | Determinism: two end-to-end runs on the same synthetic input | Bit-identical outputs and hashes |

If SV5 or SV6 fails, the protocol returns to design (HOLD) before any acquisition. Codex may not tune δ, τ, the windows or the spline degrees to make a check pass.

## 14. Resources (planning, not measured)

- **Data:** 12 public monthly files (size unverified; to be confirmed from outcome-free metadata before acquisition). Raw data stays founder-local; only hashes and derived predictor and result tables are published.
- **Compute:** median-regression fits on ~80k rows × ~300 columns, for 8 models × 4 folds per airport, plus a 2,000-replicate bootstrap on fixed predictions. Minutes to tens of minutes on a laptop. SV5–SV7 (60 synthetic runs) dominate the cost and belong to Codex.
- **Code:** a pairing and timestamp layer, predictor builders, fitting and scoring. Each needs independent verification.

## 15. Status: FREEZE-READY

All ten GPT items are addressed:
- 1, cancellation leakage: §5.1, §12.1
- 2, observable proxy: §5.1
- 3, B/A/D/C1 comparisons: §8, §9.2
- 4, history separated from state: §5.3, §6
- 5, δ = 0.5: §9
- 6, exclusive classifications: §9, §9.1
- 7, TMI feasibility and claim bound: §7
- 8, misspecification, timestamps and dependence: §3, §8, §10
- 9, BOS / LGA / DEN / PHX: §9.1, §10
- 10, Codex synthetic verification: §13

**Decisions for the freeze commit:**
1. Adopt this protocol as written.
2. **TMI:** freeze without it, with the §7 claim bound (recommended unless an official 2024 advisory export is already in hand), or attempt an ASPM export first.
3. Confirm the 120-minute backlog window and τ = 120 min.
4. Acquisition authorization stays a separate founder decision after SV passes.

Not frozen. Activation NONE. HFX-001 STOP preserved.
