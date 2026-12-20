# BRIDGE-001-B-C3 — Methodological review packet, STAGE 2 (reconciliation)

**Open only after your Stage 1 assessment has been saved.** Self-contained. Activation NONE.

## Reconciliation tasks

1. Compare your Stage 1 findings with the independent verification return (S1) and the earlier methodological reviews (S4, S5). Where they differ, state which is correct and why.
2. Assess whether each item in the C3 traceability matrix (S2, Part B) is actually addressed by the operative C3 text you reviewed in Stage 1.
3. Assess the ten design changes (S2, Part C): which are necessary, which change the scientific proposition, and whether any is unjustified.
4. Assess the author rationale (S3, and S2 Parts D–E) on its merits; note any overstatement or understatement.
5. List each change from your Stage 1 judgment to your final judgment, with its cause.
6. Return a final verdict: ADMIT / REVISE / STOP for design readiness (not data acquisition).

Note on provenance: commits authored under the founder's Git identity on `codex/` branches are recorded as the independent verifier's work by branch convention; the platform does not attest model identity.

## S1a — Independent verification C2-V — final return

Source: `BRIDGE-001-B-C2-V_FINAL.md` at commit `2dd27d81fbe16aec418f56b01f52ac02e4752b25`, full file. SHA-256: `5b2614c8c39cbbc14c8827b56cc5d675f9fceca4d8c84dc5493b1df960b54ab5`.

````text
# BRIDGE-001-B-C2-V | Codex final | HOLD for design readiness

SL-D-95F0CA1B6689 · Candidate f367c7b31c0105c09ef721ca9a32e323b2169f6b · Stage 1 sealed at 5fdfb7b9d97b475798e392b30bf2aa4d80e9b445 (assessment 7d160988056d58f94715c85843870eed19ba075d). No edits to Stage 1. Activation NONE.

## Material blockers

1. **The primary comparison cannot produce a defined win.** Under §6, remove-default certifies every eligible record. If it meets the ceiling its rate is 1. If it fails or is inconclusive the design supplies no constrained rate. Abstain-all does not resolve this by implication. Prespecify the baseline test, comparator and disposition in each state, including sparse data. A prospective option is to compare against a thresholded remove-only rule under the same selection and risk criteria. Revisit multiplicity for any new inferential claims.
2. **The complete decision is underspecified.** Rule 8 resolves a selected bridge's ceiling only. Make §6 subordination explicit. Define the 200-unit gate with repeat cutoffs, the 40-day requirement, no threshold, flags, mixed bridge outcomes and placebo eligibility. A supported ceiling with only 150 eligible records cannot override the data floor. Reverse remains wrong and disqualifying. All development failures keep confirmation sealed. R3 makes the bootstrap non-decisive and other airports descriptive. Neither supplies the missing primary comparison.
3. **The tested rule must be fixed independently of its test outcomes or justified.** The base fits b and chooses ε on development data. The margin, ties and earlier-day updates lack a reproducible freeze. Even iid raw days can yield dependent daily errors through shared fitting or rolling calibration. Specify scoring, ties and fit/calibration separation, or drop development FWER and treat development as selection only. For decisive confirmation freeze all fitted components and day mapping, or justify sequential dependence. Preserve the post-T replacement STOP through eligibility and tail linkage. An eventual outbound tail can determine the pairing before a feature mask is applied. Establish an as-of linkage rule or restrict the estimand explicitly to retrospective pairings.

## Manifest 1–3 | R1 and R2 reconciliation

- R1 §1 and §3.1 correctly reject an implied finite-sample guarantee. C1 said high-probability LTT-type, without literally saying finite-sample. C2 rules 4–5 and 9 withdraw it. A split alone cannot supply exact coverage. Conversely, independent confirmation of one frozen choice does not require valid development p-values. The separate development FWER claim does.
- R1 §1 and §3.2 denominator and variance concerns are resolved for the decisive test. Finite means and E[C]>0 give E[Z]=E[C](R*−.10). All days enter, including zero pairs. The ratio weights daily error rates by certification volume. Varying counts do not by themselves prove bootstrap variance underestimation. R3 describes a percentile diagnostic. Its resampling details need not decide readiness.
- R1 C1-1 and selection reuse remain conditional as above. The first true null bounds any fixed-sequence false rejection given valid marginal tests. R2 §§1–7 is persuasive on the algebra, admissibility, asymptotic studentization with iid finite positive variance, .05/3 union bound and the local partition. It goes too far if read as establishing development validity from raw-day independence or resolving all §6 outcomes. U≥0 with positive mean is a failure label, not a test proving excess risk.
- R1 C1-3 is addressed by rule 9. B1/B2 remain hypotheses. Residuals and held-share strata cannot establish exchangeability. C1-5 floors guard against sparsity, without ensuring coverage. Serial persistence, skew and seasonal drift limit interpretation. Keep week disagreement visible and non-decisive. C1-6 remains intact. C1-7 is preserved subject to the gates below.
- R1 C1-4 is **nonblocking in isolation**. Rules 1–3, 5 and 7 force a pre-data grid and the last primary rejection before the first failure. Worst-case counts cannot replace primary W or select another threshold. No explicit firewall covers indirect tuning of ε or scoring. State that worst-case results are report-only after freeze. Rule 10 alone does not list this metric.

## Manifest 4 | V11 only

Reviewed methods/CLAIMS_LEDGER.md L6/L19 and methods/METHODS_NOTE.md §6.3 at b192d696eaeecf4f3b5b3286161edb1791d36534 under methods/R1_FREEZE.md §3 at 9bb945a11f2321d56dfc4181bbf1fe84f8905a24.

**Lift the evidence quarantine for the documented finding and withdrawal.** R1 explicitly records METHODOLOGICAL HOLD and at best asymptotic justification. R3 accepts the dispatch's blocker and withdraws the wording. R7 adopts approximate inference. R2 records a subsequent methodological PASS. The contemporaneous summary and later recovered review agree on this point. The record supports a reviewer identifying the overclaim and the author responding. It does not establish exclusive causation, a measured effect, or overall design readiness.

Use “at best asymptotic” rather than asserting C1 established asymptotic control. L19 absence is historical at candidate freeze only. Update related §§6.3, 7.3, 8.4 and 10.2 accordingly in a later revision. R4 records partial acceptance on seasonality, so qualify “all findings accepted”. No manuscript edits or other verification items undertaken.

Provenance rests on the manifest-designated verbatim Git filing db647ce12b790fefd90f7e126db0d397c8dd2f54 and R5's upload attestation. R1 hash matches 2b08b550388e853fc7014b0bee33701dd43709d540b084e4435d86762a6b0a5c. The similarly named saved text is the review prompt. No independent comparison to an original Gemini session or separate upload is claimed.

## Manifest 5–6 | Author assessment and record

R5 accurately maps the main correction and its own lack of independent authority. Its “open” description understates the direct primary-only constraint. It understates the consequence of rolling dependence for marginal tests. Its summary of the split alternative must retain the caveat that splitting alone supplies no exact bound. R3's scale argument need not establish impossibility for this withdrawal to stand. See the separate changes list.

R6 documents reported fields only. Scheduled gate and actual wheels times do not establish scheduled wheels times if literally required by C1-7. Resolve that wording, as-of availability, written time zone and midnight handling, and written terms before acquisition. Retain month pins, licence, access, integrity and founder authorization gates. No implementation, simulation, acquisition, external outreach or research execution.

Stage 1 Q9 applies unchanged, including prior awareness of an unspecified gap and board title exposure. Only after sealing did I open the manifest, exposure register and released evidence. Both governance hashes and all full R1–R7 digest pins match, including the placeholder. Full spec matches the supplied prefix. All three source ranges match their hashes with C1's final blank line included.
````

## S1b — Independent verification C2-V — change list from its sealed Stage 1

Source: `BRIDGE-001-B-C2-V_CHANGES.md` at commit `2dd27d81fbe16aec418f56b01f52ac02e4752b25`, full file. SHA-256: `8599046fbcc525d97f776b21f105344c066f0c331cb70cf6e5db8c76a9c31cf9`.

````text
# Changes from sealed Stage 1 5fdfb7b9d97b475798e392b30bf2aa4d80e9b445

- Verdict unchanged at HOLD. Q1 and Q4 narrowed by R3/R7. C1-2 alone is the declared edit. The old bootstrap is expressly diagnostic and unit-cutoff counts are intended. The surviving §6 comparison, minimum and aggregation rules still need resolution.
- Q2, Q3, Q5 and Q6 unchanged. R3 clarifies independence between months, without establishing independence of fitted development scores. R6 makes the leakage exclusions and wheels definition explicit, without proving as-of tail availability.
- Q7 updated from no field assessment to documentary support for reported fields with unresolved acquisition gates under R6. No authorization.
- Q8 unchanged in substance. Explicitly classified as nonblocking by itself after comparing R1 and R5 with rules 1–7.
- Q9 unchanged. Source comparison after release confirmed the C1 blank line. V11 is a new Stage 2 finding only. The recovered filing supports lifting the narrow evidence quarantine. No other queue work.
````

## S2 — C3 companion: traceability matrix, ten design changes, unresolved issues, author recommendation

Source: `BRIDGE-001-B-C3_ADJUDICATION.md` at commit `52b241a6c5c92e3fe03ab7cdff88b50b6e32bf4b`, full file. SHA-256: `bb3e8f03530d22b3c84a1cc04f945b3b49f73b75180033b287164aaa56542fdc`.

````text
# BRIDGE-001-B-C3 — Traceability, design changes, open issues and recommendation

Companion to `BRIDGE-001-B-C3_SPEC.md`. Author: Claude, who also authored C1 and
C2. This is author work and not verification. Activation NONE.

## Part B — Three-blocker traceability matrix

| Codex blocker (final §, Stage 1 Q) | Specific defect | C3 provision | Effect on frozen design | Effect on inferential validity | Effect on original proposition |
|---|---|---|---|---|---|
| **1 Primary comparison** (Final 1; Q4) | Remove-default certifies 100%, so its rate is 1 or undefined, and no win is defined | C3-5: constant-action comparators (retain, remove); FEASIBLE / INFEASIBLE / UNRESOLVED tests; comparator coverage defined in every state; bridge coverage test with c_min; superiority as an intersection-union test | Replaces the §6 baselines; adds retain-default and c_min | Every comparison is now a prespecified test with defined states; the intersection-union test needs no extra within-bridge adjustment | **Narrowed**: "beats a default" becomes "certifies a non-trivial share where no constant default meets the ceiling". A trivial problem now yields NO ADVANTAGE instead of an undefined comparison |
| 1 (sub) | Abstain-all not resolved by implication | C3-5: abstain-all is the comparator **only** when both constant actions are INFEASIBLE (coverage 0) | Explicit | Defined | Preserved |
| 1 (sub) | Thresholded remove-only option | Assessed and **not adopted**: its score would itself be a bridge | — | — | Avoids an artificial comparator |
| **2 Verdict precedence** (Final 2; Q4) | Rule 8 resolves only the ceiling; §6 subordination, the 200-unit gate with repeat cutoffs, the 40-day requirement, no threshold, flags, mixed outcomes and placebo are undefined | C3-6: ordered gates G0–G9, per-bridge statuses, placebo rule; C3-1: minima count distinct departures | Replaces the §6 decision; C2-2 rule 8 becomes one input | Deterministic and exhaustive; no gate can override an earlier one (the "150 records" example now lands in G3, INCONCLUSIVE (DATA)) | Preserved; verdict labels kept, with qualifiers added |
| 2 (sub) | Development failure must keep confirmation sealed | G1 and G2 **STOP** with confirmation sealed | Explicit | Prevents reuse of confirmation | Preserved |
| 2 (sub) | Integrity and leakage STOP | G0 first | Explicit | — | — |
| **3 Fitting and information boundary** (Final 3; Q5–Q6) | b and ε fitted on the same days as threshold testing; margin, ties and earlier-day updates not frozen; development family-wise error control unjustified | C3-3 scores, grids and ties; C3-4 fit → select → freeze → confirm sequence; development family-wise error claim **withdrawn** (selection only); no updates in confirmation | Fixes all tunables pre-data; B0 changes from a rolling pool to a frozen development pool | Decisive inference only on frozen rules over sealed months; daily Z on confirmation is i.i.d. if raw days are | Preserved; B0's meaning is slightly narrowed |
| 3 (sub) | As-of tail linkage | C3-2: final-record linkage declared retrospective; estimand restricted to retrospective reconstructions; concealment test extended to eligibility | Narrows the claim, no new data | Removes a hidden post-T dependence from the claim | **Narrowed**: no real-time claim |
| 3 (sub) | Repeated cutoffs | C3-1: record-level estimand kept; minima by distinct departure; first-cutoff sensitivity | Clarified | Same-day repeats sit inside the day cluster, so they are allowed | Preserved |
| Non-blocking (Final, R1 C1-4; Q8) | No explicit firewall on the worst-case metric | C3-4 step 5: report-only after freeze, never used upstream | Clarification | Closes indirect tuning | Preserved |

## Part C — Unavoidable design changes

1. **Retain-default added as a comparator**, and comparator coverage defined by
   feasibility state. Without this the primary comparison is undefined or
   trivially lost.
2. **New pre-data constant c_min = 0.05** (minimum certified share), set by the
   author. The founder may choose another value before data.
3. **Development family-wise error claim withdrawn.** Development becomes a
   deterministic selection procedure. It cannot be both the fitting set and a
   valid test set at one month's size.
4. **B0 calibrates on a frozen development pool**, not a rolling earlier-day
   pool. Rolling updates would make confirmation days dependent.
5. **Records with z = 0 are ineligible.** All actions coincide there, so there is
   nothing to certify.
6. **Estimand restricted to retrospective final-record tail linkage.**
7. **Minimum-data gates count distinct departures**, while the risk estimand
   stays record-level.
8. **Concrete score, grid, tie and ε-selection definitions** (C3-3, C3-4 step 1).
   These are new content where the design was silent. The ε rule in particular is
   an author proposal.
9. **Placebo eligibility and its effect on the verdict defined.**
10. **New verdict qualifiers:** TRIVIAL, COVERAGE, COMPARATOR, PLACEBO, DATA.

## Part D — Remaining unresolved issues

1. **C1-7 wording (acquisition gate).** It asks for "scheduled and actual gate
   and wheels times", but BTS reports no scheduled wheels times. Suggested
   wording: "scheduled gate times; actual gate and wheels times". Not changed
   here: the dispatch limits C3 to three blockers.
2. **BTS terms, written time zone and cross-midnight handling** remain founder
   prerequisites before any acquisition (C1-7; Codex final).
3. **Power.** With about 30 development days, about 40–60 confirmation days,
   Bonferroni over three bridges, plus coverage and comparator tests, the most
   likely outcomes are INCONCLUSIVE or NO ADVANTAGE (TRIVIAL). The real
   difficulty of the problem is unknown before data, and C3 does not change this.
4. **Serial dependence between days** remains a stated, likely violation of the
   i.i.d.-days assumption. Week-block diagnostics are reported, not decisive.
5. **The placebo design is the author's reading.** "Units with no airborne
   inbound" was ambiguous. C3 uses arrived-inbound records with known z. A
   reviewer may judge a different placebo more diagnostic.
6. **The ε-selection rule for B2 is an author proposal** and should be reviewed
   on its merits.
7. **Comparator tests at 0.05 versus bridge tests at 0.05/3.** Because they are
   in an intersection-union test, this is conservative overall. A reviewer may
   prefer a single level.
8. **Methodological novelty of the score construction.** The conformal
   interval-inside-cell rule is standard in spirit but not checked against
   literature here.

## Part E — Recommendation

**ADMIT for another independent verification, with one sequencing suggestion.**
C3 adds substantive new statistical content: the comparator feasibility logic,
the coverage test, and the score and ε rules. The sequence that avoids another
round trip is:

1. founder decision on c_min (Part C item 2);
2. a methodological review of C3-3 to C3-5 by a non-author;
3. Codex design verification under blind-first rules.

**STOP is not recommended.** A defined, non-artificial superiority comparison
exists in the narrowed form described.

**Caveat on the expected value of the study (not a reason to stop).**
- The study has a material chance of ending NO ADVANTAGE (TRIVIAL) or
  INCONCLUSIVE.
- Under the charter that is still an acceptable completed result (goal 2).
````

## S3a — C3 spec material withheld from Stage 1: original section headings

Source: `BRIDGE-001-B-C3_SPEC.md` at `52b241a6c5c92e3fe03ab7cdff88b50b6e32bf4b`, lines 1–16. SHA-256 of extract: `f1277c23eac0952dfc463a41bf4db518d5457da5d2a478c47bb46d21ebb95621`.

````text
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
````

## S3b — C3 spec material withheld from Stage 1: multiplicity statement

Source: `BRIDGE-001-B-C3_SPEC.md` at `52b241a6c5c92e3fe03ab7cdff88b50b6e32bf4b`, lines 184–185. SHA-256 of extract: `8cc053147a844772d7bc98f40e57390613d4985c09117a4eb96a6789f7564833`.

````text
- This is an intersection-union test, so no further multiplicity adjustment is
  needed within a bridge.
````

## S3c — C3 spec material withheld from Stage 1: comparator rationale

Source: `BRIDGE-001-B-C3_SPEC.md` at `52b241a6c5c92e3fe03ab7cdff88b50b6e32bf4b`, lines 188–198. SHA-256 of extract: `2108d560c38251073f005679b68c5b8abacd1018ff39a6ff08ec8c8234be974a`.

````text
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
````

## S3d — Original C3 section headings (verbatim)

````text
### C3-1 · Eligibility, records and counting (amends §2; resolves the "200 units" ambiguity)
### C3-2 · Information boundary and linkage (amends §7; preserves the concealment STOP)
### C3-3 · Scores, ties and grids (completes §5 as amended by C2-2 rule 1)
### C3-4 · Fitting, calibration, selection and confirmation sequence (replaces the fitting language of §2 and §4; amends C2-2 rules 7 and 9)
### C3-5 · Comparator and primary decision (replaces the §6 baselines and primary-comparison language)
### C3-6 · Complete decision table (replaces §6 decision; subordinates C2-2 rule 8)
````

## S4 — Earlier methodological review of C1 (relevant to C2-2 and C3 inference)

Source: `BRIDGE001B_C1_GEMINI_METHODOLOGICAL_RETURN.md` at commit `db647ce12b790fefd90f7e126db0d397c8dd2f54` (branch gemini/methodological-returns), full file. SHA-256: `e0cbb9940e3fa80d7be4432c69d95ff5914a32d3269e53ee7fcf63da7b92c0ba`.

````text
**Verdict: METHODOLOGICAL HOLD**

All existing holds (BTS acquisition pending written confirmation of time zones/cross-midnight handling and licence/terms, no implementation/execution, and `Activation: NONE`) remain preserved. No repository verification, hash checking, or code execution was performed; this review is strictly of the transcribed packet `BRIDGE_C1_Gemini_review.txt`.

---

### 1. Priority Audit — C1-2 (Selective Risk, Fixed-Sequence Testing, and Bound Validity)

**Does C1-2 support a finite-sample guarantee?** **No.** Even for `B0` under within-season day exchangeability, the specified procedure does **not** yield a finite-sample guarantee—it yields, at best, an **asymptotic** approximation.

* **Finite-sample guarantees vs. asymptotic approximations:**
* *Finite-sample (distribution-free)* risk control requires an explicit concentration inequality, exact e-value/martingale bound, or split/holdout calibration construction whose validity holds for every fixed $D$ (e.g., Learn-then-Test / LTT using exact e-values or Bennett/Hoeffding-type bounds on bounded losses, or a held-out calibration split not used to pick $\lambda$).
* *Asymptotic* approximations include cluster bootstraps, studentized $t$-bounds, and delta-method ratios. They rely on $D \to \infty$ (and bounded/regular cluster moments) and offer **no** non-asymptotic coverage guarantee at $D_{\text{eff}} \ge 20$.


* **Misattribution of "learn-then-test":** Calling a fixed-sequence test over a day-clustered one-sided 95% upper bound "a high-probability selective-risk bound of the learn-then-test type" overclaims. LTT only controls familywise/selected risk when each candidate threshold $\lambda$ has a *valid* super-uniform p-value or e-value (or exact finite-sample upper confidence bound) combined with a valid multiplicity/fixed-sequence rule.
* **Denominator uncertainty & ratio bias:** $R(\lambda) = \frac{\sum_d W_d(\lambda)}{\sum_d C_d(\lambda)}$ is a ratio of random day-level sums. When $C_d(\lambda)$ varies with day-level shock severity (or equals zero on many days), the cluster bootstrap exhibits ratio bias and variance underestimation unless studentized/linearized (e.g., influence-function/IF-rescaled) or calibrated via a held-out split.
* **Threshold selection & reuse:** Selecting $\lambda$ on development days by fixed-sequence testing and freezing it is sound against *confirmation* peeking, *if and only if* the development selection rule itself accounts for the grid search (fixed-sequence on a descending grid with stopping at first failure is valid as a testing sequence, **not** as a valid finite-sample confidence bound on the *post-selection* $\hat{\lambda}$ unless split-calibrated).
* **Effective sample size & confirmation inference:** Requiring $D_{\text{eff}} \ge 20$ distinct certification days across $\ge 40$ calendar days is an appropriate **hold/inconclusive** guard against degenerate clusters, not a proof that asymptotic normality holds on heavy-tailed delay/cancellation days.

---

### 2. Material Blockers in Remaining C1 Corrections

* **C1-1 (Day-level calibration):** Clean conceptually—aggregating to `(certified_d, wrong_d)` per day removes within-day flight-exchangeability errors. Note that in `B0`, using *earlier days only* in a rolling/sequential way is closer to sequential/weighted exchangeability than full permutation exchangeability across the season.
* **C1-3 (`B1` residuals & held-share terciles):** Residualizing $y - b$ and stratifying by held-share tercile directly addresses diurnal confounding and selective release. Material gap: `B1`'s `0.10` ceiling remains an unverified hypothesis (as C1-2 admits), so `B1` cannot enter a "certified guarantee" claim—only a hypothesis test.
* **C1-4 (Competing events):** Removing $\Gamma$ and separating completed-flight primary from worst-case secondary resolves the prior undefined-loss blocker. Material gap: confirm that the *same* $\lambda$ grid/freeze rule is not silently tuned on the worst-case secondary metric before confirmation.
* **C1-5 (`INCONCLUSIVE` / $D_{\text{eff}} \ge 20$):** Addresses cluster-bootstrap degeneracy.
* **C1-6 (`reverse` guardrail):** Treating `reverse` certifications as `MISSPECIFICATION_FLAG` and blocking `BRIDGE USEFUL` is a clean structural guardrail.
* **C1-7 (BTS field check):** Regulatory field availability is documented, and the acquisition block on time zones/cross-midnight handling and licence/terms is properly preserved.

---

### 3. Smallest Necessary Correction (To Clear `METHODOLOGICAL HOLD`)

1. **Relabel C1-2's guarantee status accurately:** Replace the "learn-then-test finite-sample high-probability bound" phrasing for `B0` with **asymptotic day-clustered control (hypothesis/diagnostic bound)**—*or* keep the `B0` guarantee finite-sample by adding a **day-disjoint calibration/validation split** (or exact e-value/LTT p-value per $\lambda$) so the selected $\hat{\lambda}$ is not evaluated by an unadjusted cluster-bootstrap ratio.
2. **State the cluster-bootstrap ratio estimator explicitly:** Specify variance estimation for $R(\lambda)$ (e.g., day-block jackknife/IF-linearized ratio or percentile cluster bootstrap over the $D$ days, with $C_d(\lambda)=0$ contributing $(0,0)$ rather than dropping the day from the denominator).

---

### Source & Evidence Note

All findings above are based on the transcribed packet `BRIDGE_C1_Gemini_review.txt` (referencing `skyhacker156/Sentinel_EAR @ 2873d9a109bd66257b60a821f695959ea89a4174`) and prior context documents `BRIDGE-001-B_DESIGN.md` and `BRIDGE-001-LIT.md`.
````

## S5 — Earlier methodological review of C2

Source: `BRIDGE001B_C2_GEMINI_METHODOLOGICAL_RETURN.md` at commit `eb1c935ab362c865187b3126b2c9dd84045d7d8b` (branch gemini/methodological-returns), full file. SHA-256: `a5b5e8d33d09b565f181e5d7108e0b9cf84558761f092566898293f7a7c645db`.

````text
**Verdict: METHODOLOGICAL PASS**

The original C1-2 blocker—misclaiming finite-sample selective-risk control under day exchangeability using an unspecified day-clustered ratio bound—is closed without introducing a new material defect. The specification now accurately labels its inference as asymptotic, aligns the estimand with a day-level linear mean, separates development threshold selection from confirmation inference, and adds Bonferroni multiplicity control across the three bridges.

All existing holds (BTS acquisition pending written confirmation of time zones/cross-midnight handling and licence/terms, no implementation, simulation, or execution, and `Activation: NONE`) remain preserved. No repository verification, hash checking, or code execution was performed; this review is strictly of the attached files `BRIDGE-001-B-C2_SPEC.md` and `BRIDGE-001-B-C2_ADJUDICATION.md`.

---

### 1. Exact Equivalence of Population Selective Risk and Day-Level Excess-Error Mean

**Verified.** Defining $Z_d(\lambda) = W_d(\lambda) - 0.10 \cdot C_d(\lambda)$ yields an exact algebraic equivalence: when $\mathbb{E}[C_d(\lambda)] > 0$,


$$R^*(\lambda) = \frac{\mathbb{E}[W_d(\lambda)]}{\mathbb{E}[C_d(\lambda)]} \le 0.10 \iff \mathbb{E}[W_d(\lambda)] \le 0.10 \cdot \mathbb{E}[C_d(\lambda)] \iff \mathbb{E}[Z_d(\lambda)] \le 0.$$


This requires only finite first moments and linearity of expectation, imposes no independence assumption among units within a day, and handles zero-certification days cleanly by retaining them as $Z_d(\lambda) = 0$ so the target remains the population day-weighted selective risk rather than a per-certifying-day conditional average.

---

### 2. Validity of the Asymptotic Student-$t$ Procedure Under Declared Assumptions

**Consistent and properly bounded.** Under rule 4 (i.i.d. days within the season), the one-sample Student-$t$ upper bound


$$U(\lambda; a) = \bar{Z}(\lambda) + t(1 - a; n - 1) \cdot \frac{s(\lambda)}{\sqrt{n}}$$


is asymptotically valid by the Central Limit Theorem. By explicitly withdrawing the "finite-sample / learn-then-test" claim and acknowledging small-sample anti-conservatism under right-skewed $Z_d(\lambda)$ (severe shock days) at $n \approx 30$–$40$, the design removes the overclaim that blocked C1-2.

---

### 3. Consequences of Probable Serial Dependence Between Days

**Material assumption risk, properly disclosed.** Real airport days exhibit multi-day weather persistence and weekly schedule cycles, which violate the i.i.d. days assumption in rule 4. Positive serial correlation between days causes the naive sample standard deviation $s(\lambda)/\sqrt{n}$ to underestimate the true variance of $\bar{Z}(\lambda)$, inflating Type I error (making $U(\lambda; a) < 0$ easier to trigger spuriously). Because `BRIDGE-001-B-C2_ADJUDICATION.md` explicitly states this as an untested assumption and a known likely violation rather than claiming invariance, it does not constitute a methodological defect in the specification itself—it is an explicit boundary condition on what a `BRIDGE USEFUL` outcome means.

---

### 4. Whether Disagreement with Weekly-Block Sensitivity Analysis Must Trigger `INCONCLUSIVE`

**No.** Keeping the calendar-week block test as a **reported, non-decisive** secondary check is defensible. Across ~40 confirmation days (~6 calendar weeks, $df \approx 5$), a weekly-block $t$-test has severe power loss and wide critical values ($t_{0.9833, 5} \approx 2.9$). Forcing `INCONCLUSIVE` on any disagreement with a 6-block test would effectively guarantee `INCONCLUSIVE` even for a genuinely valid bridge. Reporting the disagreement transparently without allowing it to veto the primary pre-specified test is the appropriate trade-off.

---

### 5. Fixed-Sequence Development Testing and Threshold-Selection Validity

**Sound.** Testing $\lambda$ from strictest to most lenient at $a = 0.05$ and stopping at the first non-rejection controls family-wise error asymptotically on the development set without post-hoc peeking, and freezing the last rejected $\hat{\lambda}$ for a single disjoint confirmation test protects confirmation inference from selection bias.

---

### 6. Confirmation-Stage Bonferroni Adjustment and Verdict Precedence

**Sound.** Applying $a = 0.05 / 3$ across B0, B1, and B2 on the confirmation set cleanly controls family-wise Type I error across the three bridge hypotheses under the asymptotic i.i.d. assumption. The three-way confirmation precedence is mutually exclusive and exhaustive:

* **Ceiling supported:** admissible and $U < 0$
* **INVALID BRIDGE:** admissible, $U \ge 0$, and $\bar{Z} > 0$
* **INCONCLUSIVE:** inadmissible, or $U \ge 0$ with $\bar{Z} \le 0$



Requiring $\bar{Z} > 0$ to trigger `INVALID BRIDGE` prevents labeling a low-power null ($\bar{Z} \le 0$ with wide $s/\sqrt{n}$) as invalid.

---

### 7. Minimum Certification Volume, Denominator Positivity, and Low-Power Limitations

**Adequately guarded.** Rule 6 blocks the vacuous $\mathbb{E}[C_d] = 0 \implies \mathbb{E}[Z_d] = 0$ trap by requiring at least 20 days with $C_d(\lambda) > 0$, $\sum_d C_d(\lambda) \ge 50$, and $s(\lambda) > 0$ in both development and confirmation sets. Power will be modest—especially under the $0.05/3$ Bonferroni threshold and ~40 confirmation days—meaning true selective risks near $0.10$ will generally yield `INCONCLUSIVE`, as the adjudication correctly notes.

---

### Minor Non-Blocking Note

* **Record-keeping:** `BRIDGE-001-B-C2_ADJUDICATION.md` notes that the verbatim text of the prior Gemini C1 return was summarized in dispatch rather than filed directly. Filing that verbatim return on `gemini/methodological-returns` (as planned) completes the audit trail without altering this verdict.



**Activation status:** `NONE`. Documentary review only; no implementation, simulation, data acquisition, or execution performed.
````

