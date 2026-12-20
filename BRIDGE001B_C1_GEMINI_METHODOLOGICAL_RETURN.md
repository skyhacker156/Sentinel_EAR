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