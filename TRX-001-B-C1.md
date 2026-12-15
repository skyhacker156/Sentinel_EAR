# TRX-001-B-C1: targeted protocol corrections to TRX-001-B | Status: FREEZE-READY

Claude, 2026-12-14. Founder-direct dispatch ("SUBUTAI — TRX-001-B-C1"), carrying GPT's independent design review items B1–B3 and the additional clarifications. Design only. No implementation, acquisition, historical execution or financial activity. HFX-001 STOP preserved. Activation NONE. Minimum compute: none run.

## 0. Base and precedence

- **Base:** TRX-001-B @ bd68080eb2d13ca806a79afb68d3447eb9b4ce2d. `sha256sum -c TRX-001-B.sha256` was re-run here: OK. TRX-001-B.md is left byte-unchanged on this branch.
- **Precedence:** sections C1-1 to C1-7 below **replace** the TRX-001-B text they name. Everything else in TRX-001-B stands unchanged, including:
  - δ = 0.5 min and the four-way lexicographic labels (§9);
  - the cancellation-blind backlog B and the age-weighted backlog A (§5.1, whose definitions are restated below without change);
  - the definitions of D, C1, C1_thin, H and H_PHX (§5.1, §5.2, §6);
  - BOS primary, LGA and DEN for direction only, PHX placebo (§9.1, §10);
  - the TMI claim bound and its pre-freeze-only amendment path (§7);
  - models M0–M4, M4p, M3x and M4x, the week-mod-4 folds and median regression (§8).
- **Confirmed defects in TRX-001-B, now corrected:**
  - **B1.** SV1 and §11 said to perturb "every field of every event after t − 1". That includes published schedule times, which D legitimately uses. It also includes the inbound's own gate-in, which defines t. A correct implementation would therefore fail the test as written.
  - **B2.** §5.3 and SV3 partitioned only departures "scheduled before t − 1". C1 and H are defined by when flights actually left, not when they were scheduled. A departure scheduled at 10:05 that leaves at 09:58 belongs to C1 at t = 10:00, yet the old partition had no place for it.
  - **B3.** §11 required building predictors "with the outcome column not loaded". C1 and H need historical DEP_DELAY values, so that rule cannot be implemented as written.

## C1-1. Clock and information set (new; governs §5, §6, §11, §13)

- **Times.** All times are integer minutes in UTC, built as in TRX-001-B §3.
- **Cutoff.** The prediction point is t (the inbound's gate-in). The observation cutoff is c = t − 1.
- **Pair identity.** Each pair p has a fixed identity (inbound key, outbound key) and a fixed t_p. Both are conditioning information. They are never perturbed and never re-derived inside a predictor builder.

For each departure j, let s_j be its scheduled departure and g_j its gate-out. g_j = s_j + DEP_DELAY_j if the flight was flown, and g_j = +∞ if it was never flown (cancelled, or missing a departure).

| Field class | Treatment at pair p | Perturbable in invariance tests |
|---|---|---|
| Published schedule of every flight (carrier, flight number, origin, destination, scheduled departure, scheduled arrival, scheduled elapsed time, date) | Always available | **No** |
| Pair identity and t_p | Fixed | **No** |
| Gate-out g_j and DEP_DELAY_j of a departure with g_j ≤ c | Available ("observed history") | **No** |
| The fact that departure j has not left by c (g_j > c) | Available as a status | Only in ways that keep g_j > c |
| Exact value of g_j and DEP_DELAY_j when g_j > c, including g_j = +∞ | **Unavailable** | **Yes**, to any value > c or to +∞ |
| CANCELLED and DIVERTED of every flight | **Never used in any predictor** (no decision timestamps) | **Yes** |
| Actual arrival fields of every flight other than the pair's inbound | Not used in any predictor | **Yes** |
| The paired outbound's gate-out and DEP_DELAY (the target) | **Withheld** (C1-4) | **Yes** |

**Integrity exclusion.** If the paired outbound's g_out ≤ t_p (an aircraft leaving before it arrived), the record is impossible. The pair is excluded and counted, and those exclusions count toward TRX-001-B's 2% STOP on missing required fields.

## C1-2. Replacement for TRX-001-B §5.3 (partition)

Let U_p be the set of all BOS departures j other than the pair's own outbound. Each j in U_p falls into **exactly one** of six classes, with all bounds inclusive in integer minutes.

| Class | Rule | Used by |
|---|---|---|
| C1-set | t − 60 ≤ g_j ≤ t − 1 | C1, C1_thin |
| H-set | t − 360 ≤ g_j ≤ t − 61 | H |
| O-old | g_j ≤ t − 361 | none |
| B-set | g_j > t − 1 and t − 120 ≤ s_j ≤ t − 1 | B, A |
| O-stale | g_j > t − 1 and s_j ≤ t − 121 | none |
| O-future | g_j > t − 1 and s_j ≥ t | none |

- **Proof.** If g_j ≤ t − 1, then g_j falls in exactly one of [t − 60, t − 1], [t − 360, t − 61] and (−∞, t − 361]. If g_j > t − 1 (including +∞), then s_j falls in exactly one of [t − 120, t − 1], (−∞, t − 121] and [t, ∞).
- **Windows.** The three departed-flight classes are defined by gate-out time and do **not** depend on the schedule. The three not-yet-departed classes are defined by schedule. This resolves GPT example B2: scheduled at 10:05 and departed at 09:58, at t = 10:00 (c = 09:59), the flight satisfies t − 60 ≤ g ≤ t − 1 and is in C1-set. Its scheduled time after the cutoff is irrelevant. Had it departed at 10:00, it would be in O-future.
- **D is schedule-only and outside the partition.** D(t) counts flights scheduled in [t, t + 59], whatever their status (TRX-001-B §5.1, unchanged). An early departure can be counted in both D and the C1-set, which is intended: D is advance-published demand, C1 is realized flow. Some D members will be in the C1-set or H-set, and the rest in O-future. This overlap is allowed and is reported descriptively (count of D members already departed by c).
- **Restatement with no change in meaning:**
  - B(t) = |B-set|.
  - A(t) = Σ over the B-set of (t − s_j).
  - C1(t) = median of DEP_DELAY over the C1-set, with C1_thin = 1 and C1 = 0 when |C1-set| < 3.
  - H(t) = Σ over the H-set of max(0, DEP_DELAY_j − 15) · exp(−(t − g_j)/120).
  - H_PHX uses the same rules on PHX departures at the same UTC t, with no pair outbound to exclude.
- **Interval notation.** TRX-001-B wrote the C1 window as [t − 60, t − 1] and the H window as [t − 360, t − 60). In integer minutes these are exactly the ranges in the table above. TRX-001-B §5.1's B window [t − 120, t − 1] is unchanged.

## C1-3. Replacement for TRX-001-B §11 step 4 and SV1 (future invariance)

**Perturbation operator P_p (used identically in SV1 and the real-data audit).** Starting from the canonical event table, for pair p:
1. For every departure j in U_p with g_j > c, and for the pair's outbound, replace g_j by a draw that is uniform on {c + 1, …, c + 1,440} or +∞ with probability 1/2. Set DEP_DELAY_j = g_j − s_j, or missing if g_j = +∞.
2. Flip CANCELLED and DIVERTED independently with probability 1/2 for every flight.
3. Replace actual arrival fields of every flight other than the pair's inbound with independent draws.
4. Leave untouched: all schedule fields, pair identity, t_p, and every departure with g_j ≤ c.

**Required invariance.** Recomputing R, B, A, D, C1, C1_thin, H and H_PHX for pair p on the perturbed table gives bit-identical values.

**Required sensitivity (mutation check, so a test that ignores the data cannot pass).** Each tested pair gets three deterministic mutations, applied one at a time:
- (a) If |C1-set| ≥ 3, add 1 minute to the DEP_DELAY of every C1-set member, holding g_j fixed. C1 must rise by exactly 1.
- (b) If some H-set member has DEP_DELAY > 15, add 1 minute to that member's DEP_DELAY, holding g_j fixed. H must change.
- (c) If the B-set is non-empty, set one member's g_j = c. B must fall by 1.

These mutations deliberately alter observed history, so they are used only to prove the test is sensitive, never in the invariance check.

**Real-data audit (replaces the TRX-001-B §11 step 4 audit text).** 1,000 pairs are drawn with the frozen seed (C1-6) from the BOS pair table, plus 1,000 from each of LGA and DEN. Apply P_p once to each and check invariance. Run the mutation check on the same pairs. Any failure means STOP.

## C1-4. Outcome isolation and hashing (replaces TRX-001-B §11 steps 4–5)

**Principle.** Departure delays are observable history wherever g_j ≤ c and the flight is not the pair's own outbound. The **target** is the paired outbound's DEP_DELAY. Isolation is enforced by data flow and commit order. It is not cryptographic: the founder-local event table necessarily contains every delay. This is a named limitation.

**Procedure:**
1. **Raw manifest.** Record the SHA-256 of each of the 12 downloaded BTS files at acquisition time. Commit the manifest.
2. **Event table E.** Build one canonical table of departures and arrivals for BOS, LGA, DEN and PHX: UTC times per TRX-001-B §3, rows sorted by (airport, s_j, carrier, flight number, FL_DATE), serialized as CSV with LF line endings and fixed float formatting. Record its SHA-256.
3. **Pair table P.** Fields: pair_id, airport, inbound key, outbound key, t_p, scheduled outbound departure, R, carrier, scheduled outbound local hour, day of week, month, ISO week. **P contains no outbound gate-out, DEP_DELAY or any field derived from them.** Record its SHA-256.
4. **Masked accessor.** The predictor builder receives only (E, t_p, outbound key) through one function. That function returns the departures of U_p with g_j and DEP_DELAY_j exposed only when g_j ≤ c. Otherwise it returns status "not departed by c" with g_j hidden. It never returns the outbound's row. No other code path from E to the predictors is permitted. Codex verifies this by code inspection (SV11).
5. **Predictor table X.** Fields: pair_id plus every predictor and fixed-effect key. Record its SHA-256. Run the timestamp STOP checks (§3), the C1-3 audit, and the descriptive audits that use no target: the cancelled share of B, the selection audit, D members already departed, and T3 censoring.
6. **Predictor-freeze commit.** Push the manifest hash, E hash, P hash, X hash, audit results, environment lock and code hash to the implementer's branch. **No target value may be extracted, summarized or plotted before this push.**
7. **Target table Y.** After the predictor-freeze push, extract (pair_id, DEP_DELAY_out) from E by the outbound keys in P. Record its SHA-256 and the extraction script hash, and commit them before scoring.
8. **Scoring.** One run, consuming X and Y by pair_id. It produces out-of-fold predictions, the bootstrap and the labels. Commit its hashes and results. Nothing is refitted or rescored after this commit.

**Order check (STOP if violated).** The GitHub push times must satisfy predictor-freeze < Y-extraction commit < scoring commit. The Y-table hash must equal the hash recomputed from E and P at audit.

## C1-5. Fitting conventions (new; resolves the additional clarifications)

**Estimator.** Median regression (quantile 0.5, no penalty), with an intercept and equal weights per pair. It is solved exactly as a linear programme with HiGHS (for example scikit-learn `QuantileRegressor(quantile=0.5, alpha=0.0, solver="highs")`, or an equivalent `scipy.optimize.linprog(method="highs")` formulation). Solver and library versions are locked in the environment file.
- Any solver status other than optimal: STOP.
- LAD solutions can be non-unique, so out-of-fold predictions are defined as those of the locked solver on the locked column order. SV10 determinism is required only within that locked environment.

**Design matrix:**
- Column order: intercept, then blocks in the fixed order R, B, A, D, C1, C1_thin, H or H_PHX, then interaction columns (M3x only), then fixed effects (carrier × hour, day of week, month).
- Continuous basis columns are centred and scaled with training-fold mean and SD. Without a penalty this leaves fitted predictions mathematically unchanged; it is done only for numerical conditioning.
- Columns with zero training variance are dropped, from every model in which they would appear.

**Splines (restricted cubic, Harrell form):**
- df = d uses K = d + 1 knots at training-fold quantiles q_i = 0.05 + 0.90·(i − 1)/(K − 1), for i = 1…K, computed with the type-7 (linear-interpolation) quantile rule on training rows.
- This gives 5 knots for df 4 (0.05, 0.275, 0.5, 0.725, 0.95), 6 for R at df 5, and 9 for M3x's df 8.
- **Repeated knots:** take the unique sorted knot values.
  - If ≥ 3 unique knots remain, use the restricted cubic basis on those knots, giving fewer columns.
  - If fewer than 3 remain, the variable enters linearly as a single column.
  - The realized knots per fold and variable are written to the scoring log.
- **C1 knots** are computed on training rows with C1_thin = 0 only. Thin rows carry C1 = 0, evaluated by the basis's linear tails, together with the C1_thin indicator.
- **Test rows** are evaluated with training knots. Beyond the boundary knots the restricted cubic basis is linear, so no clipping is needed.

**Categorical levels (per fold, from training rows only):**
- **Carrier × hour cell** (scheduled outbound local hour, 0–23):
  - kept if it has ≥ 20 training rows;
  - otherwise mapped to "carrier|POOL" if the carrier has ≥ 200 training rows;
  - otherwise mapped to "ALL|POOL".
  - Test rows whose cell or carrier is unseen or below these thresholds in training go through the same mapping. A carrier unseen in training maps to "ALL|POOL".
- **Day of week and month:** every level is present in each training set by construction. Week-mod-4 folds remove one week in four, so every month and weekday keeps training rows; SV9 asserts this. If an assertion fails on real data: STOP.
- **Reference level:** the most frequent training level of each factor, with ties broken lexically. A pooled level that ends up empty is dropped.

**Target values.** DEP_DELAY in reported integer minutes, signed. No winsorizing, clipping or transformation. A flown outbound with missing DEP_DELAY excludes the pair, and counts toward the 2% STOP.

**MAE.** The mean of |Y − Ŷ| over pooled out-of-fold pairs of an airport. Δ for a nested comparison is MAE(smaller) − MAE(larger) on identical rows.

## C1-6. Bootstrap specification (replaces the TRX-001-B §9 seed wording)

- **RNG:** NumPy `Generator(PCG64(20261214))`, created once per scoring run.
- **Day index:** the 364 included calendar days of 2024 (366 minus the two DST dates), in date order, indexed 0–363.
- **Resampling scheme:** Politis–Romano stationary bootstrap, circular, with geometric block lengths of mean 7 (p = 1/7). Each replicate draws 364 day indices.
- **Replicates:** B = 2,000, drawn in sequence from the one generator.
- **Sharing:** each replicate's day multiset is shared by every airport and every comparison, which gives the date pairing of TRX-001-B §10.
- **Replicate statistic:** for each comparison and airport, the mean over all pairs whose date is in the multiset, with multiplicity, of |e_small| − |e_large|. A replicate in which an airport has no pairs is impossible at these volumes; if it occurs: STOP.
- **CI:** the 2.5th and 97.5th percentiles of the 2,000 replicate values (NumPy default "linear" method).
- **Audit pair sample (C1-3):** drawn with an independent generator, `Generator(PCG64(20261215))`.
- These seeds are fixed now and are not tuning parameters. Changing either after data access: STOP.

## C1-7. Replacement rows for TRX-001-B §13 (Codex synthetic verification)

SV2 and SV4–SV10 stand, with SV4 and SV9 extended as below. SV1 and SV3 are replaced, and SV11–SV13 are added.

| ID | Requirement | Pass criterion |
|---|---|---|
| SV1 (replaces) | At 10,000 random pairs, apply the operator P_p (C1-3) | All predictors bit-identical; schedule fields, t_p and observed history never altered by the operator |
| SV1-M (new) | The C1-3 mutation check at the same pairs | Required changes occur in 100% of eligible cases |
| SV3 (replaces) | Six-class partition (C1-2) at every tested pair, including hand cases at the exact boundaries: g = t − 1, t, t − 60, t − 61, t − 360, t − 361; s = t − 120, t − 121, t − 1, t; an early departure with s > c and g ≤ c; and g = +∞ | Every departure in exactly one class; classes match a hand table |
| SV4 (extended) | Add C1-2 interval endpoints and the outbound integrity exclusion (g_out ≤ t_p) | Matches |
| SV9 (extended) | Every training set contains all 12 months and 7 weekdays; the carrier × hour pooling maps unseen and sparse test levels as in C1-5 | Holds |
| SV11 (new) | Outcome isolation: run the predictor builder with the paired outbound's gate-out and DEP_DELAY replaced by random values, and separately with the whole Y table absent; inspect that the builder reaches E only through the masked accessor | X bit-identical in both runs; inspection finds no other path |
| SV12 (new) | Fitting known-answer tests: (a) a small LAD problem with a hand-verified optimum; (b) splines with tied quantiles giving 2, 3 and 5 unique knots; (c) centring and scaling leaving predictions unchanged within 1e-9 min; (d) zero-variance column dropping | All match |
| SV13 (new) | Bootstrap known-answer: a tiny synthetic day set with PCG64(20261214) | Replicate day indices and CI bit-identical to a reference Codex computes independently from C1-6 |

The SV5–SV7 thresholds are unchanged. Codex still works from the frozen text only, publishes on its own branch, and may not tune δ, τ, windows, spline degrees, seeds or pooling thresholds.

## C1-8. Status: FREEZE-READY

- **B1** resolved by C1-1 and C1-3, used identically in SV1 and §11.
- **B2** resolved by C1-2 and SV3: event-based windows for departed flights, schedule-based windows for flights not yet departed, D declared schedule-only.
- **B3** resolved by C1-4: observable history is distinguished from the withheld target, with a masked accessor, ordered commits and hashes.
- **Additional clarifications:** seeds (C1-6), repeated knots, unseen levels and exact fitting conventions (C1-5).

**Freeze set:** TRX-001-B @ bd68080 together with this document. No unaffected definition changed.

**Decisions unchanged from TRX-001-B §15:**
1. Freeze without TMI (recommended) or attempt an official advisory export first.
2. Confirm the 120-minute backlog window and τ = 120.
3. Acquisition stays a separate founder decision after Codex's SV1–SV13 pass.

Not frozen. Activation NONE. HFX-001 STOP preserved.
