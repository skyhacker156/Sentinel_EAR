# BRIDGE-001-B-C2 — Targeted correction of C1-2 (selective-risk inference)

Sentinel Labs / Subutai / BRIDGE-001 · 19 December 2026 · Claude.
Candidate corrected: `claude/bridge-001-b-c1` @ `2873d9a109bd66257b60a821f695959ea89a4174`.
Trigger: Gemini return on C1, verdict **METHODOLOGICAL HOLD** (primary blocker
below). Scope: **C1-2 only**. All other C1 provisions (C1-1, C1-3 to C1-7) and the
uncorrected parts of the BRIDGE-001-B design stand unchanged.
Documentary only: no implementation, simulation, data acquisition, execution or
external communication. BTS acquisition remains deferred. Codex verification
reserved. Markets downstream only. Activation NONE.

**Gemini's return.** The founder's dispatch summarises it; the verbatim text was
not in the repository or in the dispatch. It will be filed unchanged on
`gemini/methodological-returns` once the founder relays it. This adjudication
answers the blocker as the dispatch states it and must be re-checked against the
verbatim text when it is filed.

---

## 1. The blocker, and ruling

> The specified day-clustered confidence bound does not establish finite-sample
> selective-risk control under day exchangeability alone.

**Ruling: accepted.** C1-2 called the B0 procedure "a high-probability
selective-risk bound of the learn-then-test type". That was wrong. Learn-then-test
gets finite-sample family-wise control only from **finite-sample valid p-values**
for each threshold (e.g. from a concentration inequality on a bounded loss). A
day-clustered bootstrap or delta-method upper bound on a ratio estimator is an
**asymptotic** approximation: it has no finite-sample guarantee under any
assumption, and day exchangeability does not supply one. The fixed-sequence
structure was sound; the per-threshold test inside it was not finite-sample valid.

---

## 2. Notation and the target

For day d and threshold λ (fixed descending grid):
- C_d(λ): number of certified unit-cutoff records on day d;
- W_d(λ): number of those that are wrong (C1-4 primary definition);
- N_d: number of eligible unit-cutoff records on day d.

The quantity C1-2 estimated, Σ_d W_d / Σ_d C_d, is a ratio estimator of the
**population selective risk**

  R*(λ) = E[W_d(λ)] / E[C_d(λ)],

the probability that a certified record drawn at random from the deployed rule's
output (days weighted by their certification volume) is wrong. The correction
keeps this estimand. It changes only how it is tested.

---

## 3. Alternative B — the day-level excess-error transformation

Define Z_d(λ) = W_d(λ) − 0.10 · C_d(λ).

**Equivalence.** If E[C_d(λ)] > 0, then

  R*(λ) ≤ 0.10 ⇔ E[W_d] ≤ 0.10 · E[C_d] ⇔ E[Z_d(λ)] ≤ 0.

This holds exactly, by linearity of expectation, for any joint law of (W_d, C_d)
with finite means. It needs no independence between units within a day, and it
turns a ratio into a mean: H0(λ): E[Z_d(λ)] > 0 is tested on one number per day.

**Denominator positivity.** If E[C_d(λ)] = 0 the rule certifies nothing, R* is
undefined and E[Z_d] = 0 satisfies the inequality vacuously. A threshold that
certifies on no day, or on too few, must therefore never be "accepted" on the
strength of Z alone (handled in §5, rule 3). Days with C_d = 0 are kept with
Z_d = 0: they belong to the day population, and dropping them would change the
estimand to a per-certifying-day quantity.

### 3.1 Can B give finite-sample control here?

Finite-sample valid one-sided p-values for E[Z_d] need two things.

**(a) Sampling assumption.** Concentration bounds (Hoeffding, Bentkus,
betting-based such as Waudby-Smith–Ramdas) need days that are **independent and
identically distributed**, or sampled without replacement from a fixed finite
population. Exchangeability of the observed days is not enough by itself:

- For an infinite exchangeable sequence, de Finetti makes the days conditionally
  i.i.d. given a directing law. The bounds then hold conditionally, and the
  guarantee concerns that directing law's mean.
- That reading is acceptable only if future days come from the same sequence.

Real airport days are serially dependent (weather persistence, schedule cycles).
Neither a finite-sample nor an asymptotic method in this design removes that; it
stays a stated assumption.

**(b) A prospective bound on Z_d.** Z_d ∈ [−0.10 · N_d, 0.90 · N_d]. A
finite-sample bound needs a cap N_max fixed **before** development data are seen,
with Z_d / N_max ∈ [−0.10, 0.90].

- A defensible N_max can be set from the published BOS schedule (departures ×
  30-minute cutoffs).
- Days above the cap would need a fixed truncation rule, which alters the
  estimand.
- The cap is set by peak-schedule capacity, so it is typically far larger than a
  day's actual certification volume.

**Power — the decisive problem.** Let r = E[C_d]/N_max be the certification
volume as a share of the cap, and ρ the true selective risk.

- The normalised mean is E[Z_d]/N_max = −(0.10 − ρ) · r.
- A one-sided 95% Hoeffding test over n days (range 1.0) rejects H0 only if
  (0.10 − ρ) · r > √(ln 20 / 2n), that is, n > ln 20 / (2 · ((0.10 − ρ) · r)²).

Illustrative arithmetic (not a simulation):

| True risk ρ | Volume share r | Days needed (Hoeffding) |
|---|---|---|
| 0 | 1.0 (cap fully used) | ≈ 150 |
| 0.05 | 0.5 | ≈ 2,400 |
| 0.05 | 0.2 | ≈ 15,000 |

Development is one month, about 30 days; confirmation is at least 40 days (C1-5).

- Variance-adaptive bounds (empirical Bernstein, betting) improve on Hoeffding
  when Z_d varies little. Here day-level common shocks make Z_d heavy-tailed, so
  the gain does not approach the two to three orders of magnitude needed.
- At this sample size every finite-sample test would fail at every threshold.
- The procedure would then select nothing and certify nothing. That is valid but
  uninformative: "abstain-all" by construction.

**Conclusion on B.** Finite-sample selective-risk control is achievable in
principle under i.i.d. days with a prospective cap. It is **impractical** at the
design's scale, and enlarging the sample to fit it would be a new study.

Following the dispatch, the explicitly asymptotic alternative is adopted. B's
transformation is kept as the estimator, because it is exact for the target,
avoids the ratio's delta method and handles zero-certification days cleanly.

---

## 4. Alternative A — explicitly asymptotic, adopted with B's estimator

**Assumption (stated, not tested).** Days within the season are independent and
identically distributed, conditional on the season. This is stronger than C1's
"exchangeable" wording. Serial dependence is a known likely violation and is
reported through the sensitivity analysis in §5, which does not decide the
outcome.

**Frozen estimator.** For each λ: the day mean Z̄(λ) and day-level sample
standard deviation s(λ) over all n days in the set (development or
confirmation), including days with C_d = 0. Upper bound:

  U(λ) = Z̄(λ) + t(1 − a; n − 1) · s(λ) / √n.

H0(λ) is rejected (ceiling supported) iff U(λ) < 0.

- This is a one-sample Student-t test on day-level values, valid by the central
  limit theorem as n grows.
- Its small-sample coverage is **approximate**. With right-skewed Z_d (bad days)
  it may be anti-conservative at n ≈ 30.
- No claim of exact or finite-sample coverage is made.

**Why not the C1 bootstrap.** The day-cluster percentile bootstrap of the ratio
is also asymptotic. It adds resampling choices without improving the guarantee.
It is retained only as a reported secondary.

---

## 5. Remaining items the dispatch asked to address

**Development/calibration separation.**
- λ is selected on development days. The decisive test is a single pre-specified
  test at the frozen λ on disjoint confirmation days.
- The split protects confirmation from selection bias, given independence
  between the months.
- It does **not** create finite-sample validity. Confirmation inference is
  asymptotic, as above.
- Residual seasonal shift between the months remains a stated assumption (C1).

**Fixed-sequence error control.**
- Testing H0(λ_1), H0(λ_2), … in the pre-declared strict-to-lenient order at
  level a = 0.05 each, and stopping at the first non-rejection, controls the
  family-wise error at a when each per-test p-value is valid.
- Here the p-values are asymptotically valid, so the control is
  **asymptotic**.
- The selected λ is the last rejected one. If the first test fails, no λ is
  selected and the bridge certifies nothing.

**Confirmation-stage inference.**
- On confirmation days, compute U(λ̂) for the frozen λ̂ of each bridge, with the
  per-bridge level in the multiplicity item below.
- The ceiling is supported iff U(λ̂) < 0.
- INVALID BRIDGE if U(λ̂) ≥ 0 and the point estimate Z̄(λ̂) > 0. The bound
  touching 0 with Z̄ ≤ 0 is INCONCLUSIVE.
- For B1 and B2 the test remains a test of the bridge **hypothesis**, as C1
  already states.

**Multiplicity across bridges.**
- Three bridges (B0, B1, B2) are tested on the same confirmation days, and
  "BRIDGE USEFUL" needs only one.
- Each bridge's confirmation ceiling test uses a = 0.05/3 (Bonferroni, one-sided).
- Development selection is per bridge at a = 0.05, because only confirmation
  decides.
- LGA, DEN and PHX remain descriptive, as designed, with no adjustment.

**Statistical power and conservatism.**
- Power depends on certification volume and day-to-day variance of Z_d. It
  cannot be computed without data, and no simulation is authorised.
- Expected direction: at ~30 development days and Bonferroni-adjusted
  confirmation, power is modest. A bridge with true risk near 0.10 will usually
  be INCONCLUSIVE, not supported.
- The test is conservative in Bonferroni and anti-conservative in small-sample
  skew. These do not cancel predictably.
- **Recommendation, not a spec change:** before acquisition, a coverage check of
  the t-bound under a realistic day-level generator could be run if separately
  authorised.

**Zero-certification and degeneracy (rule 3).** A threshold may be accepted on
development, and a bridge evaluated on confirmation, only if all of the
following hold:
- at least 20 days in the set have C_d(λ) > 0 (C1-5's D_eff floor, applied to
  both sets);
- Σ_d C_d(λ) ≥ 50;
- s(λ) > 0.

Otherwise development stops the sequence there, and confirmation is INCONCLUSIVE.

**Sensitivity (reported, non-decisive).**
- The confirmation test repeated with calendar-week blocks as units, which gives
  few blocks and low power.
- The C1 day-cluster bootstrap of the ratio.
- Disagreement with the primary is reported and does not change the decision.

---

## 6. Status

**Corrected:** C1-2 only, replaced by C2-2 in `BRIDGE-001-B-C2_SPEC.md`.

**Claims withdrawn:** "high-probability … learn-then-test type" for B0. Every
bridge's 0.10 ceiling is now an **asymptotic, approximately 95%** claim under
i.i.d. days. B1 and B2 additionally depend on their bridge assumptions.

**Needed next:** targeted independent review of C2-2 (Codex and/or a Gemini
re-check), and filing of Gemini's verbatim return. No acquisition request until
then.

### References (methods named, not newly cited for claims)
- Angelopoulos, Bates, Candès, Jordan & Lei, *Learn then Test* (2021):
  finite-sample family-wise control from valid per-threshold p-values.
- Hoeffding (1963): bounds for bounded i.i.d. variables, and for sampling
  without replacement.
- Waudby-Smith & Ramdas (2024): betting confidence sequences for bounded means.

These are cited from memory as standard results and were not re-verified for this
documentary correction.
