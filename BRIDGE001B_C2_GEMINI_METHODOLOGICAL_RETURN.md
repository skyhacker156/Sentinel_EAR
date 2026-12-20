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