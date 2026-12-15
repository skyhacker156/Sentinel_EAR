# TRX-001-B-FC: consolidated freeze candidate (authoritative text) | Status: FREEZE-READY

Claude, 2026-12-14, under founder-direct dispatch TRX-001-B-C2. Design only. No implementation, acquisition, historical execution or financial activity. HFX-001 STOP preserved. Activation NONE. **Not frozen** until GPT and the founder adopt it in a freeze commit.

## 0. Authority, precedence and manifest

**Precedence.** This document is the single authoritative protocol text. It **supersedes** TRX-001-B.md (bd68080) and TRX-001-B-C1.md (1143d8b) in full. Those files remain byte-unchanged as history. If anything in them conflicts with this text, this text governs. Its contents are:
- every unaffected TRX-001-B and C1 definition, restated here unchanged in meaning;
- Codex's seven amendments (TRX-001-B-C1-V @ a5de525), adopted, with the corrections listed in TRX-001-B-C2.md §2;
- a new, separately gated full-size benchmark stage (§13.1).

**Manifest.** Hashes are recomputed on this branch and listed in `trx001_b_fc/MANIFEST.sha256`.

| Item | Pin | Role |
|---|---|---|
| CAS-001-A.md | 6eeaa8b695fd3c218fe0b1b04c4eca82133766e9 | Origin of the BOS pairing design (history) |
| TRX-001-A.md | 9458326614ee5fc01a9e268688c4d92f00465bd3 | Origin of B/A/H (history) |
| TRX-001-B.md | bd68080eb2d13ca806a79afb68d3447eb9b4ce2d | Superseded |
| TRX-001-B-C1.md | 1143d8bce3898d2eef8e6eb958ceef9be64f0e8f | Superseded |
| TRX-001-B-C1-V.md, sv13_reference.py, sv13_expected.txt | a5de525828d3cd855252f509714e26472ccdf544 | Amendments adopted; the SV13 fixture is copied verbatim into `trx001_b_fc/` with identical hashes |
| trx001_b_fc/TRX-001-B-FC.md | this commit | **Authoritative protocol** |
| trx001_b_fc/TRX-001-B-C2.md | this commit | Adoption record, corrections and blocker statement |
| trx001_b_fc/claude_independent_check.py and its output | this commit | Claude's independent SV13, SV12(a) and SV12(b) check |

## 1. Question and estimand

**Question.** At each host airport (BOS primary), does a historical-disturbance measure H, built only from departures completed at least 61 minutes earlier, improve out-of-sample prediction of a turning aircraft's outbound gate-departure delay by at least δ = 0.5 min of mean absolute error, beyond the following?
- the remaining turnaround R;
- the contemporary outstanding-departure state (B, A, D);
- the completed-flow index C1;
- calendar and carrier controls.

**Estimand scope.** Pairs are selected by schedule-based rules (§4) and by one post-hoc condition only: that the outbound was actually operated by the same tail. That condition selects rows and never enters a predictor. Integrity exclusions on impossible or incomplete target records (§4.4) remove rows without replacement and are reported in aggregate. All results are conditional on this selection.

## 2. Input contract

- **Source.** BTS Reporting Carrier On-Time Performance, 12 monthly files for January–December 2024. Acquisition is a separate founder decision.
- **Fields:** FL_DATE, OP_UNIQUE_CARRIER, OP_CARRIER_FL_NUM, TAIL_NUM, ORIGIN, DEST, CRS_DEP_TIME, DEP_TIME, DEP_DELAY, CRS_ARR_TIME, ARR_TIME, ARR_DELAY, CRS_ELAPSED_TIME, CANCELLED, DIVERTED. Cause fields are not loaded.
- **Flight key:** (FL_DATE, OP_UNIQUE_CARRIER, OP_CARRIER_FL_NUM, ORIGIN, DEST, CRS_DEP_TIME). A duplicate key means STOP.
- **Rows used:** E holds every row with ORIGIN or DEST in {BOS, LGA, DEN, PHX}.
- **Airport-zone table.** A locked mapping from IATA code to IANA zone covering every ORIGIN and DEST appearing in E, including inbound origins outside the four airports.
  - Built from a pinned public source named in the environment lock.
  - Committed with its hash before any predictor build. It is schedule metadata and contains no outcome.
  - Required: BOS and LGA America/New_York, DEN America/Denver, PHX America/Phoenix.
  - Rows whose codes are missing from the table are excluded and counted. **STOP** if they exceed 0.5% of candidate inbounds at any host.

## 3. Clock and timestamp integrity

- **Clock.** All times are integer minutes UTC. Any hhmm value of 2400 means 00:00 of the **next civil day** before zone conversion.
- **Scheduled departure** s = FL_DATE + CRS_DEP_TIME in the origin zone.
- **Gate-out** g = s + DEP_DELAY for operated flights, and g = +∞ otherwise.
  - Check: g agrees with DEP_TIME (hhmm, origin zone). **STOP** if the mismatch rate exceeds 0.5% of operated departures at any host.
- **Scheduled arrival** = s + CRS_ELAPSED_TIME.
  - Check: agrees with CRS_ARR_TIME (hhmm, destination zone). **STOP** above 0.5%.
- **Gate-in** = scheduled arrival + ARR_DELAY.
- **Cut-off.** The prediction point t is the inbound's gate-in. The observation cut-off is c = t − 1.
- **Named limitation.** Times are carrier-reported at minute resolution.

## 4. Pairing and calendar

### 4.1 Pair date
d_p is the host-local civil date of the inbound's **scheduled** arrival, which by §4.2 equals the outbound's scheduled local date. This deliberately departs from Codex's proposed "local date of t" (see C2 §2.6). d_p drives:
- the DST and coverage exclusions;
- day of week, month and ISO week (folds);
- the bootstrap day index.

PHX placebo quantities inherit the host pair's d_p.

### 4.2 Selection
For host airport a and inbound i, the inbound must have:
- DEST = a, CANCELLED = 0 and DIVERTED = 0;
- a valid tail (not missing or a placeholder);
- a computable gate-in.

Candidate outbounds have:
- ORIGIN = a, the same TAIL_NUM and CANCELLED = 0 (operated: the one post-hoc condition);
- scheduled local date at a equal to d_p;
- s_out ≥ scheduled arrival of i, and s_out − scheduled arrival of i ≤ 240 min.

The outbound with the smallest s_out is selected, ties broken by ascending flight key. If one outbound is selected by more than one inbound, it is kept only for the inbound with the latest scheduled arrival (ties by flight key). The others are dropped and counted. The ordering uses schedules, not actual departure order, which is ratified here.

### 4.3 Calendar exclusions
Pairs with d_p in {2024-01-01, 2024-03-10, 2024-11-03, 2024-12-31} are excluded:
- the two DST transition dates, as before;
- the two **coverage-edge dates**, because their history windows or D windows reach into 2023 or 2025 files that are not acquired.

This leaves **362 scored dates**.

### 4.4 Integrity exclusions (no replacement search)
The selected outbound is excluded and counted if:
- g_out ≤ t_p (it left before the aircraft arrived); or
- DEP_DELAY is missing on an operated outbound; or
- a required field of the pair is missing.

**STOP** if exclusions together exceed 2% of candidate pairs at any host, or if missing or placeholder tails exceed 2% of operated host departures.

**pair_id** = host code + "|" + outbound flight key, as a canonical string. Row order everywhere is ascending pair_id.

## 5. Information set and masked access

### 5.1 Field classes at pair p

| Field class | Treatment | Perturbable (§12) |
|---|---|---|
| Schedules of all flights | Available | No |
| Pair metadata in P: pair_id, host, t_p, s_out, R = s_out − t_p, carrier, scheduled outbound local hour, d_p, weekday, month, ISO week | Fixed conditioning input | No |
| (g_j, DEP_DELAY_j) of host or PHX departures with g_j ≤ c, other than the target | Observed history | No |
| "Not departed by c" status of host or PHX departures | Available as status | Only in ways that keep g_j > c |
| Exact g_j and DEP_DELAY_j when g_j > c | Hidden | Yes |
| CANCELLED, DIVERTED (all flights) | Never used | Yes, including on observed rows |
| Actual arrival fields (all flights except the anchor inbound) | Never used | Yes |
| Target outbound's g_out and DEP_DELAY | Withheld | Yes (masked sentinel, §12) |

### 5.2 Masked accessor
The predictor builder may receive only:
- (i) the target-free P row; and
- (ii) for each of the two streams (host departures excluding the target, and PHX departures with no exclusion), each departure's schedule fields plus either (g_j, DEP_DELAY_j) if g_j ≤ c or the status HIDDEN.

**No raw E, flags, arrival actuals, hidden times or target fields reach the builder.**

## 6. Predictors

### 6.1 Six-class partition
The partition is applied per stream at t, with inclusive integer bounds, over U_p = the stream's departures (for the host, excluding the target).

| Class | Rule |
|---|---|
| C1-set | t − 60 ≤ g ≤ t − 1 |
| H-set | t − 360 ≤ g ≤ t − 61 |
| O-old | g ≤ t − 361 |
| B-set | g > t − 1 and t − 120 ≤ s ≤ t − 1 |
| O-stale | g > t − 1 and s ≤ t − 121 |
| O-future | g > t − 1 and s ≥ t |

The classes are exhaustive and disjoint: a finite g ≤ c falls in exactly one of the first three, and any g > c, including +∞, falls in exactly one of the last three by its schedule. Example: at t = 600, a departure with s = 605 and g = 598 is in the C1-set; with g = 600 instead, it is in O-future.

### 6.2 Host predictors
- B = |B-set|; A = Σ over the B-set of (t − s).
- **D = #{non-target host departures with t ≤ s ≤ t + 59} + 1{0 ≤ R ≤ 59}.**
  - The target's schedule therefore counts exactly once, taken from P metadata.
  - D is schedule-only and lies outside the partition, so overlap with the C1-set or H-set is intended. It is reported descriptively by computing g ≤ c on D members directly.
  - The target never enters B or A, whatever R is.
- C1 = median DEP_DELAY over the C1-set. If |C1-set| < 3, then C1 = 0 and C1_thin = 1; otherwise C1_thin = 0.
- H = Σ over the H-set of max(0, DEP_DELAY − 15) · exp(−(t − g)/120).

### 6.3 PHX placebo predictors
H_PHX, C1_PHX and C1_PHX_thin use the same rules on the PHX stream at the same UTC t.

### 6.4 Sensitivities (descriptive only)
- B window of 60 and 180 min.
- τ of 60 and 240 min.

## 7. Traffic-management initiatives

Unchanged from TRX-001-B §7.
- Point-in-time reconstruction for 2024 is unverified and treated as unavailable. The public ATCSCC database keeps about 15 days; ASPM is account-controlled.
- The primary analysis runs without TMI status.
- Any HISTORY-BENEFIT result is reported only as "H adds information beyond a state summary that excludes traffic-management status".
- TMI_DEST and TMI_BOS may be added to M2 onward **only before the freeze**, and only from an official export with issuance times, using the latest advisory issued at or before c.

## 8. Models and fitting

### 8.1 Models (per host, per fold)
- M0 = s(R, df 5) + FE
- M1 = M0 + s(C1) + C1_thin
- M1p = M0 + s(C1_PHX) + C1_PHX_thin (S1 placebo)
- M2 = M0 + s(B) + s(A) + s(D)
- M3 = M2 + s(C1) + C1_thin
- M4 = M3 + s(H)
- M4p = M3 + s(H_PHX)
- M3x = M3 with s(B, df 8), s(A, df 8) and the interaction block I
- M4x = M3x + s(H), with **the identical interaction block I**

**FE** = carrier × hour cell + day of week + month.

**Interaction block I.** Hour blocks from the scheduled outbound local hour: 00–05 (reference), 06–11, 12–17, 18–23. I = [B·1{06–11}, B·1{12–17}, B·1{18–23}], using raw B. Unlabelled s(·) has df 4.

### 8.2 Splines
Restricted cubic splines, Harrell form.
- df d uses K = d + 1 knots at training-fold quantiles q_i = 0.05 + 0.90(i − 1)/(K − 1), type-7 (linear) rule.
- Unique sorted knot values are kept. With ≥ 3 unique knots the restricted cubic basis has (K_unique − 1) columns. With fewer than 3, the variable enters linearly as one column.
- Basis: x, and for j = 1…K − 2, the column [(x − t_j)₊³ − (x − t_{K−1})₊³ (t_K − t_j)/(t_K − t_{K−1}) + (x − t_K)₊³ (t_{K−1} − t_j)/(t_K − t_{K−1})] / (t_K − t_1)².
- **C1 knots** come from training rows with C1_thin = 0. If there are none, C1 knots are skipped, and C1 and C1_thin are dropped under the zero-variance rule. The same applies to C1_PHX.
- Test rows use training knots; the basis tails are linear.

### 8.3 Categorical encoding (training rows only, per fold and host)
- **Carrier × hour cell:**
  - kept if it has ≥ 20 training rows;
  - otherwise mapped to "carrier|POOL" if the carrier has ≥ 200 training rows;
  - otherwise mapped to "ALL|POOL".
  - This mapping is applied **once**, to training and test rows alike. Represented levels are kept.
- **Empty pools:**
  - If a test row's requested "carrier|POOL" has no training rows, it uses "ALL|POOL" if that is represented.
  - If "ALL|POOL" is absent, or is itself the requested pool and empty, the row takes the **reference level** (all cell indicators zero).
  - No coefficient is synthesized, and counts are never recomputed on test rows.
- **Day of week (ISO 1–7) and month (01–12)** must all be represented in every training set; otherwise STOP.
- **Reference** of each factor: maximum training count after mapping, ties broken by ascending lexical key. Non-reference indicator columns are in ascending lexical order of the encoded key.

### 8.4 Design matrix
- Column order: intercept (ones); then R, B, A, D, C1, C1_thin (or the PHX versions), H (or H_PHX) bases; then I; then FE indicators.
- Spline-basis and I columns are centred and scaled by training mean and **population SD (ddof = 0)**. Indicator columns stay 0/1 and unscaled, to preserve sparsity.
- Columns with zero training variance are dropped (the intercept is exempt).
- Stored as sparse CSR. Never densified.

### 8.5 Estimator
Median regression by bounded dual LAD (Arm C). For n training rows and p columns of X, minimize −yᵀd subject to Xᵀd = 0 and −1 ≤ dᵢ ≤ 1 for all n coordinates.
- Use float64 arithmetic and the training CSR design in frozen order. Call scipy.optimize.linprog(-y, A_eq=X.T.tocsr(), b_eq=np.zeros(p), bounds=(-1, 1), method="highs-ipm") with default crossover and no solver options.
- Use the ratified EFF-C environment.lock (NumPy 2.3.5, SciPy 1.17.0, bundled HiGHS 1.8.0).
- Status other than optimal: STOP.
- Recover β = −result.eqlin.marginals. Out-of-fold prediction = X_test β, as produced by this exact formulation and environment.
- y is reported DEP_DELAY in integer minutes, with no clipping or transformation.
- LAD may have multiple optimal solutions. Equal training objectives do not guarantee equal predictions. Near zero, Δ_H can change sign across solutions. Preserve all existing strict sign tests, thresholds and labels without rounding, tolerance or alternative solution selection.

### 8.6 Folds
Fold = ISO week number of d_p, mod 4. Each fold is predicted from a fit on the other three.

### 8.7 Serialization for computational hashes
- E and P: CSV, UTF-8, LF line endings, ascending canonical order, floats via shortest round-trip repr.
- X, Y, predictions and statistics: per-column C-order little-endian int64 or float64 bytes, each preceded by the UTF-8 column name and a NUL, columns in fixed order.
- Timestamps and Git metadata are excluded from computational hashes.

## 9. Inference and classification

### 9.1 Effect and bootstrap
- Δ = MAE(smaller) − MAE(larger) on identical rows. Positive means the larger model is better.
- **Bootstrap (exact convention, Codex amendment 7, independently reproduced by Claude):**
  - NumPy 2.3.5; one fresh `Generator(PCG64(20261214))` per scoring run.
  - n = 362 day indices in ascending d_p order.
  - Draws are replicate-major, 2,000 replicates.
  - At position 0, draw `integers(0, n)` (int64).
  - At each later position, draw one `random()`. If it is < 1/7, restart with a new `integers(0, n)`; otherwise take the previous index + 1 mod n.
  - The stream continues across replicates.
  - One index matrix is shared by every host, comparison and placebo.
- **Replicate statistic.** Per day, sum the per-pair differences |e_small| − |e_large| in ascending pair_id order, and count the pairs. Accumulate daily sums and counts with multiplicity in sampled order, then divide once. A replicate with zero host pairs: STOP.
- **CI:** `np.percentile(stats, [2.5, 97.5], method="linear")`.
- The scoring generator is never advanced by audits.

### 9.2 Labels (δ = 0.5)
With CI = [L, U]:

| Label | Rule |
|---|---|
| PRACTICAL BENEFIT | L ≥ 0.5 |
| PRACTICAL EQUIVALENCE | L > −0.5 and U < 0.5 |
| PRACTICAL DETERIORATION | U ≤ −0.5 |
| INCONCLUSIVE | otherwise |

The labels are mutually exclusive and exhaustive. Statistical significance never overrides a label.

### 9.3 Primary result
Primary endpoint: Δ_H = MAE(M3) − MAE(M4) at BOS.

**HISTORY-BENEFIT** requires all of the following gates:
1. BOS Δ_H is PRACTICAL BENEFIT.
2. The Δ_H point estimate is > 0 at both LGA and DEN.
3. The placebo Δ_Hp = MAE(M3) − MAE(M4p) at BOS has L < 0.5.
4. The paired difference Δ_H − Δ_Hp at BOS has L > 0.
5. Δ_Hx = MAE(M3x) − MAE(M4x) at BOS has L ≥ 0.5.

Other results:
- **HISTORY-EQUIVALENT:** BOS Δ_H is PRACTICAL EQUIVALENCE.
- **HISTORY-DETERIORATION:** BOS Δ_H is PRACTICAL DETERIORATION.
- **INCONCLUSIVE:** everything else. The report lists **every** failed condition: I-wide (BOS label INCONCLUSIVE), I-unreplicated (gate 2), I-placebo (gates 3 or 4), I-spec (gate 5).

Every HISTORY-BENEFIT carries the §7 claim bound.

### 9.4 Secondary comparisons (labelled, BOS; LGA and DEN signs shown)
- S1: M0 → M1, with the M0 → M1p placebo alongside.
- S2: M0 → M2.
- S3: M1 versus M2.
- S4: M2 → M3.

### 9.5 Descriptive audits (no labels; read-only audit module, no feedback to X)
- T3 censoring: C1_thin share and Spearman(C1, B) in the top B decile; Kaplan–Meier versus naive estimates of recovery-episode duration.
- T4 amplification: slopes by top-decile B and by C1.
- Window and τ sensitivities.
- Cancelled share of B members.
- Selection and exclusion counts.
- D members already departed.

### 9.6 Power statement (required wording)
- **SV6** estimates the probability of composite HISTORY-BENEFIT under a synthetic alternative calibrated to a population effect of about **1.5 min**. That is power **at 1.5 min**, not at the threshold.
- **At a true effect of exactly δ = 0.5 min,** a calibrated two-sided 95% CI satisfies L ≥ 0.5 with probability about 2.5% by construction. The design is deliberately unable to declare benefit for effects at the threshold.
- The effect detectable with about 80% probability is roughly 0.5 + 2.8·SE(Δ_H). SE(Δ_H) is reported descriptively from SV5, SV6 and the real run.
- For EQUIVALENCE at a true effect of 0, the CI half-width must be below 0.5. SV5 measures this.
- None of these quantities is a gate beyond the SV thresholds in §13.

## 10. Cross-airport dependence

- BOS is primary. LGA and DEN enter only through point-estimate signs, with no pooled or independence-based inference.
- BOS and LGA share Northeast shocks, and the report must say so.
- PHX is a same-instant national-state placebo. Date-paired bootstrapping makes the placebo contrast paired.

## 11. Outcome isolation and execution order

1. **Raw manifest.** File hashes recorded at acquisition and committed.
2. **Trusted preprocessing boundary.** Builds E, runs the §3 timestamp checks and the §4 eligibility predicates, including the target integrity checks. It emits only:
   - the hashes of E and P;
   - target-free P;
   - aggregate exclusion counts;
   - the masked views of §5.2.
3. **Builder.** Produces X from P and the masked views only. Then the §12 audit runs.
4. **Predictor-freeze push.** Contains the hashes of the manifest, airport-zone table, E, P and X; the audit results; the environment lock; and the code hash.
5. **Y-extraction push.** (pair_id, DEP_DELAY_out) and its hash, after step 4.
6. **Scoring push.** One run, then the results. Nothing is refitted afterwards.

**Ban.** No extraction, disclosure or use of paired Y for prediction, fitting or outcome summaries before push 5. Building E and evaluating eligibility predicates inside the boundary is permitted.

**Ordering.** GitHub push times must satisfy push 4 < push 5 < push 6, and Y must re-hash from E and P. A violation means STOP.

**Implementation inspection.** SV11 inspection of the boundary must be repeated on the actual production implementation. A synthetic reference cannot certify unseen code.

## 12. Future-invariance audit and mutation checks

### 12.1 Scope at pair p
Rows of E where either:
- ORIGIN ∈ {host, PHX} and the scheduled departure ∈ [t − 1440, t + 1440]; or
- DEST ∈ {host, PHX} and the scheduled arrival ∈ [t − 1440, t + 1440].

The scope is visited in canonical E order. Eligibility and P are frozen before any perturbation and are never recomputed. Fields are edited directly; g is never re-derived from flags.

### 12.2 Operator, per in-scope row and in this order
1. **Departure draw.** If ORIGIN ∈ {host, PHX} and the row is the target or has g > c: draw u = `random()`.
   - If u < 0.5: g = +∞ and DEP_DELAY is missing.
   - Otherwise: g = c + `integers(1, 1441)` and DEP_DELAY = g − s.
   - For the target, g = c + 1 = t is permitted as a masked test sentinel.
2. **Flags.** Flip CANCELLED if `random()` < 0.5, then flip DIVERTED if `random()` < 0.5. This applies to observed rows too.
3. **Arrival draw.** If the row is not the anchor inbound: gate-in = c + `integers(1, 1441)`, with ARR_DELAY made consistent.

The operator never touches schedules, P, t_p, or observed (g, DEP_DELAY) on host and PHX departures.

### 12.3 Real-data audit sampling
- An audit generator `Generator(PCG64(20261215))`, separate from scoring.
- For hosts in the order BOS, LGA, DEN: `choice(sorted eligible pair_ids, 1000, replace=False)`.
- Then apply the operator for each sampled pair, in sample order.
- Required: all of X bit-identical, including H_PHX, C1_PHX and C1_PHX_thin.

### 12.4 Mutation checks
These are accessor-level injections on the masked view, not edits to E. On each sampled pair, using the first eligible key in canonical order:
- (a) |C1-set| ≥ 3: add 1 to every member's DEP_DELAY. C1 must rise by exactly 1.
- (b) An H-set member with DEP_DELAY > 15: add 1. H must rise by exp(−(t − g)/120).
- (c) A non-empty B-set: set one member's g = c and its DEP_DELAY = c − s. B must fall by 1.
- (b) and (a) are run separately on the PHX stream for H_PHX and C1_PHX.

Each mutation type must have a positive eligible count per host. Any failure means STOP.

## 13. Verification stages (Codex, independent, from this text only)

### 13.1 Stage V0: single full-size fold benchmark (separately gated; runs before V1)
- **Authorization:** explicit founder authorization for V0 alone. V0 grants no authority for V1.
- **Input:**
  - one synthetic BOS world from the SV5 generator envelope (§13.3);
  - a dedicated benchmark seed, declared before running, that is never one of the 20 evaluation seeds and is never reused;
  - 362 scored days × 220 pairs = 79,640 pairs, with the PHX stream included.
- **Work:**
  - build X;
  - fit **M4x** (the largest design) on fold 0's training rows, then predict fold 0;
  - repeat once in a clean process.
- **Recorded:**
  - wall time and peak resident memory per fit;
  - rows, columns and non-zeros;
  - HiGHS status and iteration count;
  - environment lock;
  - bit-identity of the two predictions.
- **Hard limits, fixed at V0 authorization:** proposed at 12 GB peak memory and 45 min wall time per fit.
- **Outcomes:**
  - Exhausting a limit, a non-optimal status or non-identical repeats means **HOLD**.
  - No smaller substitute is allowed: no subsampling, fewer models, a different solver or densification, without a new protocol correction.
- **Deliverable:** projected V1 cost = per-fit wall time × the planned 1,816 fits, plus build time. The founder authorizes V1 against that projection.

### 13.2 Stage V1: complete synthetic verification campaign (all gates)

| ID | Requirement | Pass |
|---|---|---|
| SV1 | 10,000 distinct synthetic pairs; operator §12.2 on fixed P, both streams; include cancelled rows with infinite g aged 120 then 121 | X byte-identical; membership then expiry as specified |
| SV1-M | §12.4 mutations, host and PHX | 100% of eligible cases; positive eligible counts |
| SV2 | Flipping eventual CANCELLED on rows not departed by c | No change to X |
| SV3 | g − t ∈ {−1, 0, −60, −61, −360, −361} with s = t → C1, future, C1, H, H, old. Infinite g with s − t ∈ {−120, −121, −1, 0} → B, stale, B, future. Early departure s > c, g ≤ c. D cases: a sole target at R ∈ {−1, 0, 59, 60} → D ∈ {0, 1, 1, 0}, with the target never in B or A | All match |
| SV4 | ≥ 30 hand clock cases: midnight crossings, 2400, negative delays, PHX in summer and winter, all four excluded dates, the scheduled-elapsed arrival, the guard band, outbound g ∈ {t − 1, t, t + 1} → reject, reject, eligible, flight-key duplicates, missing-zone rows | All match |
| SV5 | 20 fixed Markov worlds | ≥ 18 HISTORY-EQUIVALENT and 0 HISTORY-BENEFIT |
| SV6 | 20 fixed hidden-state worlds calibrated to ≈ 1.5 min (frozen, independent calibration) | ≥ 16 composite HISTORY-BENEFIT (all five gates) |
| SV7 | The SV5 panels with B and A removed from both arms | Report ≥ 16 PRACTICAL BENEFIT as a diagnostic; not a gate on real data |
| SV8 | Every ordered (L, U) pair from {−1, −0.5, 0, 0.5, 1} plus adjacent floats on both thresholds; the four BOS labels crossed with every Boolean gate vector | Exactly one label; every failed gate listed |
| SV9 | Fold week disjointness; training coverage of all 12 months and 7 weekdays; carrier × hour boundaries at 19/20 and 199/200; the empty-pool cases of §8.3 (including Codex's A/Z examples) | All hold |
| SV10 | One complete synthetic input run twice in clean processes | Computational hashes identical |
| SV11 | Target values replaced, then Y omitted entirely; the same flight used as target earlier and as legitimate history at a later t; accessor reachability inspected | X byte-identical; no other path. Repeat the inspection on production code |
| SV12 | (a) LAD points (0,1), (1,3), (2,5), (3,7), (4,40) → unique fit 1 + 2x with loss 31. (b) df 4 on 100 rows at consecutive integers with level counts **(60,40)**, (30,40,30) and (20,20,20,20,20) → 2/3/5 unique knots and 1/2/4 columns. (c) Scaling leaves predictions unchanged within 1e-9 min on the unique fit. (d) A constant nuisance column is dropped | All match (the (50,50) case is replaced; see C2 §2.8) |
| SV13 | Codex fixture (n = 8): every index and both binary64 endpoints equal `sv13_expected.txt`. Then the protocol stream (n = 362): an implementer's first 3 replicate rows and the hash of the full 2,000 × 362 index matrix equal Codex's independent computation | Exact |

### 13.3 Generator envelope (adopted from Codex)
- 366-day calendar with **362 scored dates**; 220 pairs per scored day per host (79,640).
- Generator code, parameters and the 20 seed IDs per world are committed before any gate is evaluated.
- Airport streams are separate, including an independent PHX stream.
- **SV5:** a single queue with persistent stochastic capacity outages. There are no cancellations, no outstanding non-target departure older than 120 min and no early departures; these bounds hold by design, never by discarding seeds. True queue = B. Y is a signed integer determined by B, R and independent median-zero noise, with R + Y ≥ 1 by support. Completions feed back into future history.
- **SV6:** adds a bounded persistent deficit driven by completed excess delays in the H window, with the same mechanism at LGA and DEN. The ≈ 1.5-min population MAE contrast is fixed by a disjoint calibration design before evaluation.
- No tuning on evaluation seeds. Codex may not tune δ, τ, windows, spline degrees, seeds, pooling thresholds or the V0 limits.

## 14. Consolidated STOP list

STOP on any of the following:
- duplicate flight key;
- missing-zone rows > 0.5%;
- timestamp mismatch > 0.5%;
- tails > 2%;
- integrity exclusions > 2%;
- missing month or weekday in a training set;
- non-optimal solver status;
- a zero-pair bootstrap replicate;
- any §12 audit or mutation failure;
- push-order or Y re-hash failure;
- use of paired Y before push 5;
- any protocol, seed or threshold change after data access;
- any unresolved SV failure before acquisition.

V0 limit exhaustion means HOLD, not STOP.

## 15. Resources (planning, unmeasured)

- 12 public files; sizes are confirmed from metadata before acquisition.
- V1: 1,816 planned LAD fits, of which V0 measures one.
- Real run: 9 models × 3 hosts × 4 folds = 108 fits, plus a bootstrap on fixed errors. Its int64 index matrix holds 2,000 × 362 = 724,000 entries (5,792,000 bytes).
- Raw data stays founder-local. Only hashes and derived tables are published.

## 16. Status

FREEZE-READY. Open founder and GPT decisions, none of which blocks freezing:
1. Adopt this text, including the two C2 corrections that depart from Codex's proposals (§4.1 pair date; §4.3 coverage-edge dates). SV12(b) is a fixture repair.
2. TMI: freeze without it (recommended).
3. Confirm the 120-min backlog window and τ = 120.
4. Authorize V0, then V1, then acquisition, each separately.

HFX-001 STOP preserved. Activation NONE.
