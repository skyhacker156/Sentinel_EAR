**Verdict: REVISE**

The design is clean, well-scoped, and properly disciplines its non-claims (no reporting-delay claims, explicit post-$T$ concealment tests, frozen parameters). However, it contains three structural flaws that prevent the certification procedure from delivering what it promises: (1) an invalid error-ceiling guarantee under unit-level conformal risk control with day-level dependence, (2) a conflation of competing events with sensitivity-bounded delay, and (3) a non-identifiable link between `B1` same-day weights and the unobserved common shock. Below is the point-by-point adversarial review, followed by the smallest necessary corrections.

---

### 1. Do same-day resolved outcomes provide identifiable incremental information about pending outcomes under a shared disturbance?

**No—not without a structural sign/monotonicity assumption linking the shock across released and pending units.**

Let $S_d$ be the latent day-level common shock (weather/ATC state) on day $d$. For a cutoff $T$ on day $d$:

* Released outcomes are $R_{d,T} = \{Y_i : \text{actual\_dep}_i \le T\}$.
* Pending outcomes are $P_{d,T} = \{Y_j : \text{scheduled\_dep}_j > T,\; \text{inbound}_j \text{ airborne at } T\}$.

If $Y_i \perp Y_j \mid S_d$, then $R_{d,T}$ carries **identifiable incremental information** about $P_{d,T}$ *only if* the mapping $S_d \mapsto \mathbb{P}(Y \mid S_d)$ is shared (or directionally ordered) between the morning/released flights $R_{d,T}$ and the later/pending flights $P_{d,T}$. Even then, two identification gaps remain in `BRIDGE-001-B`:

1. **Unobserved $S_d$ confounding with time-of-day:** Because $R_{d,T}$ occurs *earlier* than $P_{d,T}$, same-day residuals mix the transient shock $S_d$ with deterministic diurnal congestion. Unless $S_d$ is modeled as a stationary or decaying latent state *after* removing carrier-hour-day effects, `B1`'s exponential weight $w = \rho^{\text{age}}$ ($\rho = 0.8$) conflates shock persistence with diurnal drift.


2. **Tail/recovery selection:** Flights that completed before $T$ are *conditionally selected* on not having been held indefinitely or cancelled. Thus, $R_{d,T}$ is a **left-truncated / selectively released** view of $S_d$ when the airport is in severe disruption. Treating $R_{d,T}$ as an unbiased draw from the same shock distribution biases the inferred shock *downward* precisely when certification matters most.

---

### 2. Is historical exchangeability necessary, defensible, or replaceable?

* **Necessary?** Yes, for `B0` and `B2` to inherit finite-sample guarantees without an external physical model. Without some form of invariance across days, historical $(R, P)$ pairs give zero guarantee about a new day.


* **Defensible?** Only at the **day level** (across independent calendar days after conditioning on month/season), *not* at the **unit (flight) level**. Flights within the same day share $S_d$ and are strongly dependent. Furthermore, `B0` assumes exchangeability across *earlier days* while BTS data spans one development month and two disjoint confirmation months—meaning seasonal regime shifts between months can violate even day-level exchangeability.


* **Replaceable?** Partially. In `B1`, exchangeability is replaced by **weighted non-exchangeability** ([Barber et al., 2023](https://doi.org/10.1214/23-AOS2276)). However, Barber et al.'s bound degrades by $\sum w_i \, d_{\text{TV}}(Z, Z^i)$, where the total-variation term is *unbounded and unestimated*—which the design explicitly acknowledges is "stated, not estimated". That means `B1` replaces an assumption of exchangeability with an unverified assumption on the TV penalty. In a certification study, that is an honest trade-off only if the empirical evaluation treats the 10% error ceiling as a **hypothesis to be tested at the day level**, not as a theorem guaranteed by the construction.



---

### 3. Do the proposed sensitivity parameters adequately distinguish censoring, competing events, and common-shock dependence?

**No.** The design cleanly *names* the three kinds of incompleteness, but its mathematical parameterization collapses them:

* **Pending outcome (right-censoring):** Treating the inbound's duration as administratively right-censored given start time is correct for the *inbound leg*. However, the unit's actual outcome is the **departure delay** of the *outbound leg*, which is not merely censored—it is unobserved and coupled to $S_d$ and turn-time compression.


* **Competing events ($\Gamma \in \{1, 2\}$):** Using a Rosenbaum/marginal sensitivity parameter $\Gamma$ borrowed from unmeasured confounding in causal inference ([Jin et al., 2023](https://doi.org/10.1073/pnas.2214889120); [Yin et al., 2022](https://doi.org/10.1080/01621459.2022.2102503)) is mismatched for cancellations and diversions. If a cancellation occurs, the unit has *no realized delay* $Y_j$ under the pinball loss; bounding the odds ratio of cancellation $\Gamma \in \{1, 2\}$ does not define the loss of a cancelled flight unless you explicitly specify the worst-case imputed delay (or exclude cancellations from the denominator and apply a Manski-style bound). Currently, the design states "never imputed as a delay" yet evaluates certified-error against "the realized-loss minimizer". That leaves the target estimand undefined on cancelled/diverted units.


* **Common-shock dependence ($\rho = 0.8$ and $\varepsilon$):** Neither $\rho$ nor the TV ball radius $\varepsilon$ distinguishes *drift over time* from *within-day correlation*. A single scalar $\varepsilon$ absorbs both model misspecification in $b + mz$ and same-day shock shift.

---

### 4. Can the certification procedure support the declared 10% error ceiling under day-level dependence?

**No, not as currently specified.** There are two technical breaks:

1. **Unit-level Conformal Risk Control (CRC) violates independence:** [Angelopoulos et al. (2022)](https://doi.org/10.48550/arXiv.2208.02814) proves finite-sample risk control assuming the calibration points and test point are *exchangeable*. Even if `B0` uses "earlier days only," pooling all *flights* from earlier days yields correlated residuals within each day. More critically, the primary evaluation checks:



$$\text{certified-error} = \frac{\sum_{i \in \text{certified}} \mathbb{I}(m_i \neq m_i^*)}{\vert{}\text{certified}\vert{}} \le 0.10$$



This is a **ratio of random sums (conditional error given certification)**, not an unconditional expected loss. Conformal risk control bounds $\mathbb{E}[L]$ over *all* units, not $\mathbb{P}(m \neq m^* \mid \text{certified})$ over a *selected subset* of certified units unless the selection rule itself is embedded in the monotone risk functional.
2. **Cluster bootstrap under severe dependence:** Using a one-sided 95% upper bound via cluster bootstrap by day is much better than i.i.d. unit intervals, *provided* there are enough independent days (e.g., 60 days across two confirmation months gives $df \approx 59$). However, if certified units cluster heavily on calm days (or chaotic days), the effective sample size of *days with certifications* can drop far below 60, making the bootstrap anti-conservative.



---

### 5. Do `retain`, `remove`, and `reverse` constitute a meaningful decision set under the proposed loss function?

**Partially—`retain` and `remove` are meaningful; `reverse` is structurally degenerate here.**

Under pinball loss with $\alpha = \beta = 1$ (which is simply absolute error, $\ell(p, y) = \vert{}y - p\vert{}$, targeting the conditional median) and $p_m = b + m z$ with $z = \max(0, \ell_T - s) \ge 0$:

* `retain` ($m = +1$) asserts the median departure delay is closer to $b + z$ than to $b$.
* `remove` ($m = 0$) asserts the base prediction $b$ is better than adding the propagation term $z$.
* `reverse` ($m = -1$) asserts the median departure delay is closer to $b - z$ than to $b$—meaning an **already-late inbound aircraft** causes the outbound flight to depart *earlier* than scheduled-covariate expectations by an amount proportional to its lateness.

Because $b$ is fitted on schedule-time covariates only, the only way `reverse` could legitimately be optimal is if carriers systematically over-buffer flights with late inbound legs or run aggressive turn-time recovery that overshoots $b$. That is fine as a **negative/sanity check** ("expected never to be certified"), and you should keep it explicit as a *guardrail check* rather than treating it as a symmetric alternative to `retain`.

---

### 6. Is the surviving literature distinction substantive or merely a combination of established methods?

**It is a modest, honest combination of established methods—and `BRIDGE-001-LIT` correctly frames it that way.**

As noted in `BRIDGE-001-LIT`, the individual axes map cleanly to:

* [Barber et al. (2023)](https://doi.org/10.1214/23-AOS2276) (non-exchangeable weighted conformal),
* [Angelopoulos et al. (2022)](https://doi.org/10.48550/arXiv.2208.02814) / [Lekeufack et al. (2023)](https://doi.org/10.48550/arXiv.2310.05921) (conformal risk control and conformal decision theory),
* [Candès et al. (2023)](https://doi.org/10.1093/jrsssb/qkac004) / [Sesia & Svetnik (2024)](https://doi.org/10.48550/arXiv.2412.09729) (censored conformal), and
* [Jin et al. (2023)](https://doi.org/10.1073/pnas.2214889120) (sensitivity-model conformal).



Combining discrete decision certification with same-day common-shock weighting on censored units is a legitimate **applied-methods benchmark**, not new foundational theory. The framing in Section 9 ("No claim about... novelty of theory") is properly calibrated.

---

### Smallest Necessary Design Corrections (Before `ADMIT`)

To advance `BRIDGE-001-B` from `REVISE` to `ADMIT` without expanding scope or adding experiments:

1. **Make the unit of exchangeability explicit in calibration:** For `B0`, calibrate at the **day level** (or apply hierarchical/cluster-weighted conformal calibration across days) rather than treating individual flights from earlier days as exchangeable units.
2. **Fix the conditional error-rate mismatch:** Redefine the conformal risk-control loss in Section 5 as the **joint (unconditional) error event** or explicitly use a **selective-risk / fixed-sequence test** so the theoretical control target matches the evaluation endpoint (`certified-error <= 0.10`).
3. **Define the realized outcome for competing events:** Specify how cancellations/diversions enter the denominator and numerator of `certified-error`. The cleanest choice is: treat a competing event as an **automatic loss = 1 (error)** if certified as `retain`/`reverse` (worst-case Manski bound), or restrict the primary estimand strictly to *completed flights* while reporting the cancellation fraction separately as a $\Gamma$-sensitivity stress test.
4. **Report effective day count:** Add a secondary threshold to `INCONCLUSIVE` requiring at least e.g. $D_{\text{eff}} \ge 20$ distinct calendar days containing certified units, so the day-level cluster bootstrap is not degenerate.
5. **Explicitly demote `reverse` to a sanity check:** Clarify in Section 2/6 that certifying `reverse` on $>0\%$ of units is a diagnostic trigger for model misspecification in $b$ (not merely an alternative action class).

---

### Primary Literature References Cited

* Angelopoulos, A. N., Bates, S., Fisch, A., Lei, L., & Schuster, T. (2022). Conformal risk control. *arXiv:2208.02814*.


* Barber, R. F., Candès, E. J., Ramdas, A., & Tibshirani, R. J. (2023). Conformal prediction beyond exchangeability. *Annals of Statistics*, 51(2), 816–845.


* Candès, E., Lei, L., & Ren, Z. (2023). Conformalized survival analysis. *JRSS Series B*, 85(1), 24–45.


* Jin, Y., Ren, Z., & Candès, E. J. (2023). Sensitivity analysis of individual treatment effects: A robust conformal inference approach. *PNAS*, 120(6).


* Lekeufack, J., Angelopoulos, A. N., Bajcsy, A., Jordan, M. I., & Malik, J. (2023). Conformal decision theory: Safe autonomous decisions from imperfect predictions. *arXiv:2310.05921*.


* Scharfstein, D. O., Rotnitzky, A., & Robins, J. M. (1999). Adjusting for nonignorable drop-out using semiparametric nonresponse models. *JASA*, 94(448), 1096–1120.


* Sesia, M., & Svetnik, V. (2024). Doubly robust conformalized survival analysis. *arXiv:2412.09729*.


* Yin, M., Shi, C., Wang, Y., & Blei, D. M. (2022). Conformal sensitivity analysis for individual treatment effects. *JASA*.



**Activation status:** `NONE`. Review only; no implementation, data acquisition, or execution performed.