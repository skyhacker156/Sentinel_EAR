## Prior Exposure Disclosure

I have prior conversation exposure to earlier `BRIDGE-001-B` reviews (including the original `REVISE` review, the `C1` `METHODOLOGICAL HOLD`, the `C2` `METHODOLOGICAL PASS`, and the manuscript/comparative assessments in this thread). Both `BRIDGE_C3_GEMINI_STAGE1.md` and `BRIDGE_C3_GEMINI_STAGE2.md` were attached in this turn, so I present the complete Stage 1 assessment (Q1–Q14 and provisional verdict) first, followed by the Stage 2 reconciliation and final verdict, without revising the Stage 1 answers. All holds remain intact (`Activation: NONE`; no implementation, simulation, acquisition, manuscript modification, or execution).

---

# Stage 1 Assessment (Neutral Evidence Only)

### Q1. Scientific Question, Scope, and Material Changes

The narrowed question is coherent and honest about its limits: whether a frozen bridge on retrospective BTS reconstructions (using final-record tail linkage and eligibility restricted to $z > 0$ at cutoffs $T$) can certify a non-trivial share ($\ge c_{\min}$) of `retain`/`remove` decisions under an asymptotic 0.10 selective-risk ceiling when no constant default meets that ceiling. Material changes from E1 are: (a) dropping real-time as-of aircraft-assignment claims (E5), (b) restricting eligibility to $z > 0$ (E4), (c) replacing the "beats remove-default certification rate" comparison with a feasibility/dominance gate against both `retain-default` and `remove-default` (E8a), and (d) turning `B0` from rolling earlier-day calibration into a frozen development pool (E7).

### Q2. Constant-Action Comparators and Comparator Coverage

`retain-default` and `remove-default` are sensible static baselines for checking whether the 0.10 ceiling is already trivial. Their `FEASIBLE` ($U^c < 0$), `INFEASIBLE` ($L^c > 0$), and `UNRESOLVED` states are well defined in E8a, and mapping comparator coverage to $\{1, 0, \text{undetermined}\}$ is coherent—with one subtle caveat: `FEASIBLE` uses one-sided $a = 0.05$ per constant action without explicit multiplicity adjustment across the two comparators, making the triviality gate slightly more permissive than a joint test.

### Q3. Equivalence of $R^*(\lambda) \le 0.10$ and $\mathbb{E}[Z_d] \le 0$

Correctly stated and applied in E3 when $\mathbb{E}[C_d(\lambda)] > 0$, with zero-certification days retained as $Z_d = 0$. In E8a, the comparator test replaces $C_d$ with $N_d$ ($Z_d^c = W_d^c - 0.10 N_d$), which matches constant-action certification of all eligible records.

### Q4. Coverage Estimand $K_k$ and $c_{\min} = 0.05$

$K_k = \mathbb{E}[C_d]/\mathbb{E}[N_d]$ is a clean ratio-of-means definition of actionable coverage, and testing $\mathbb{E}[V_d] > 0$ for $V_d = C_d - c_{\min} N_d$ avoids delta-method ratio variance in the test. As a pending proposal, $c_{\min} = 0.05$ is a **policy/utility choice**, not a statistical theorem; it should be founder-approved pre-data and paired with a check that certified volume is not concentrated on a single anomalous day.

### Q5. Significance Levels and Multiplicity Across Bridges and Comparators

Bridge-level ceiling and coverage tests each use $a = 0.05/3$ (Bonferroni across B0, B1, B2), while the two shared comparator tests each use $a = 0.05$ (E8a–E8b). Under the intersection-union superiority rule, requiring all three conditions (ceiling, coverage, both comparators infeasible) does not inflate the family-wise false-positive rate for `BRIDGE USEFUL` above the union of the bridge-level tests, though mixing $0.05/3$ and $0.05$ makes the comparator leg comparatively lenient in `G4` (`NO ADVANTAGE (TRIVIAL)`).

### Q6. Completeness, Determinism, and Gate Precedence in G0–G9

G0–G9 is deterministic, ordered, and prevents data/ceiling results from overriding `G0`–`G3` (`STOP` or `INCONCLUSIVE (DATA)`). Two minor edge-case checks are worth noting: (a) `G2` stops on development if no bridge has a selected $\hat{\lambda}$ or every selected bridge is `FLAGGED` on development, and (b) `G6`–`G8` assume `G3` already filtered out insufficient confirmation data, which holds by strict ordering.

### Q7. Fit $\to$ Select $\to$ Freeze $\to$ Confirm Sequence

Sound against post-hoc peeking and selection bias. Withdrawing development-stage family-wise error claims and treating development selection as deterministic is the right move; confirmation validity still depends on frozen artifacts plus the stated (untested) i.i.d.-days assumption.

### Q8. Scores, Decision Cells, Grids, Ties, and Conformal Interval Rule

The pinball $\alpha = \beta = 1$ decision cells (`reverse`, `remove`, `retain`) and boundary tie rules are explicit and reproducible. However, requiring $I_\gamma$ to lie **strictly inside** a cell (and taking the largest $\gamma$ on a discrete grid) is a conservative *margin score* rather than a direct risk-calibrated decision rule; for `B2`, using the B0 median to pick $\hat{m}$ before computing $\varepsilon^*(\hat{m}) - \hat{\varepsilon}$ couples `B2` to `B0`'s location estimate.

### Q9. $\varepsilon$-Selection Rule for B2 and Cross-Bridge Dependence

Selecting $\hat{\varepsilon}$ on development so `B2`'s certified share is $\le$ `B0`'s certified share at $\gamma = 0.90$ is heuristic and introduces **data-dependent coupling** between `B2` and `B0` in their frozen thresholds/margins (E7). Because `B2` is subsequently tested against the 0.10 ceiling on *disjoint* confirmation days, this coupling does not invalidate the confirmation test's nominal level, though it does correlate which bridges pass or fail together.

### Q10. Information Boundary, Retrospective Tail Linkage, and Concealment

E5's separation of as-of cutoff inputs from retrospective final-record tail linkage is clear, and extending the concealment test to eligibility is strong. The remaining limitation is conceptual rather than a leak: final-record pairing can reflect post-$T$ aircraft swaps, which is why the estimand must stay strictly retrospective.

### Q11. Record-Level Estimand with Distinct-Departure Minima

Counting distinct departures for the 200-unit floor while keeping record-level $W_d, C_d, N_d$ preserves consistency with C2-2 and avoids denominator mismatch (E4). Repeated cutoffs on the same flight induce within-day correlation, which is acceptable only insofar as day-level inference absorbs it—and the first-cutoff sensitivity check is an appropriate safeguard.

### Q12. Placebo Design (PHX) and Verdict Effect

Using PHX departures after $T$ whose linked inbound *already arrived* at or before $T$ with $z > 0$ is a reasonable structural placebo for "no airborne inbound," and elevating a qualifying PHX hit to `INCONCLUSIVE (PLACEBO)` is appropriately cautious (E9). Its main limitation is that it tests for spurious propagation signal rather than matching BOS's shock distribution.

### Q13. Threats to Validity (i.i.d. Days, Seasonality, Serial Dependence, Small Samples)

Explicitly disclosed in E3, E7, and E9, and **not** solved by C3. Multi-day weather persistence, cross-season drift, heavy-tailed shock days, and $n \approx 30$–$60$ days remain real threats that can inflate Type I error of the Student-$t$ bound or push outcomes into `INCONCLUSIVE`.

### Q14. Material Blockers vs. Non-Blocking Improvements

* **Material blockers (Stage 1):** Pending founder lock on `c_min = 0.05` (and pre-data freeze of the $\varepsilon$-selection rule); explicit confirmation that `B1`'s within-day residual weighting uses only strictly pre-$T$ completed departures.


* **Non-blocking improvements:** Unifying comparator vs. bridge multiplicity notation; clarifying `B2`'s dependence on the `B0` median in E6; adding a day-concentration check alongside $c_{\min}$.



**Stage 1 Provisional Verdict: REVISE**

---

# Stage 2 Reconciliation & Final Review

### 1. Comparison Against S1 (Codex C2-V) and S4/S5 (Prior Gemini Reviews)

* **Where they agree:** All prior reviews agree that finite-sample guarantees are absent, `Z_d` is algebraically sound for the target mean under day-level aggregation, `G0`–`G3` subordination is essential, and serial dependence/low power remain unremoved boundary conditions.


* **Differences & resolution:**
* *C2-V vs. C3:* Codex's C2-V blockers (missing primary comparison, underspecified decision table, unfreezed fitting/linkage) are **correctly addressed** in C3-1 through C3-6; Stage 1 is right that `B2`'s $\varepsilon$ selection couples `B2` to `B0` and that `c_min` still awaits founder approval.


* *S4 (C1 HOLD) vs. S5 (C2 PASS):* S5's `PASS` on C2-2 was conditional on C2-2's narrow scope; C3-5/C3-6 properly closes the broader design gaps C2-V flagged.


* *C3-5 multiplicity note (S3b):* Claiming "no further multiplicity adjustment is needed within a bridge" for an intersection-union test is **mathematically accurate** for controlling the *conjunctive* superiority error rate, though the two shared comparator tests (`0.05` each) are not Bonferroni-adjusted relative to `0.05/3`.





### 2. Traceability Matrix (S2 Part B) Verification

Every blocker in S2 Part B maps to an operative provision in the Stage 1 text (`C3-1`–`C3-6`, `C3-4` step 5 firewall), with two minor caveats: `C3-3` couples `B2` to the `B0` median (not explicitly noted as cross-bridge coupling in Part B), and `c_min = 0.05` remains a pending founder decision.

### 3. Assessment of the Ten Design Changes (S2 Part C)

* **Necessary:** (1) `retain-default` comparator, (3) withdrawing development FWER, (4) frozen `B0` pool, (5) $z > 0$ eligibility, (6) retrospective tail-linkage restriction, (7) distinct-departure minima, and (10) verdict qualifiers.


* **Narrows/changes the scientific proposition (justified):** (1) and (6) turn the study into a retrospective, non-triviality-gated benchmark.


* **Unjustified / under-specified as authored:** (2) `c_min = 0.05` and (8) the $\varepsilon$-selection rule are ungrounded author proposals needing founder lock (and/or scrutiny for `B0`-coupling), while (9) PHX placebo is a defensible diagnostic rather than a proof of non-propagation.



### 4. Assessment of Author Rationale (S2 Parts D–E, S3a–S3c)

Accurate on scope, low power, and `STOP` not being warranted. Mild **overstatement** in calling the comparator/coverage/score additions "substantive new statistical content" (they are careful engineering/testing specifications rather than new theory); mild **understatement** of `B2`'s dependence on `B0` and of the `C1-7` "scheduled wheels times" wording discrepancy in Part D.1.

### 5. Changes from Stage 1 to Final Judgment

* **No verdict flip** (`REVISE` $\to$ `REVISE`); **no material blocker added or removed**.


* **Cause:** S1/S2 confirm that C3 resolves the C2-V blockers structurally, while also confirming that `c_min` is still pending founder approval, `C1-7` retains its documented wording/acquisition gates, and serial dependence/low power remain unmitigated.



### 6. Focused Review of C3-3 to C3-5 & Decision Table (Items 1–8)

1. **Constant-action comparators:** Feasible/infeasible tests are well-posed; `UNRESOLVED` cleanly blocks superiority claims.


2. **IUT & multiplicity:** Within-bridge IUT needs no extra adjustment; across-bridge `0.05/3` is sound; shared `0.05` comparator tests are acceptable if documented as unadjusted marginal gates.


3. **Coverage $> c_{\min} = 0.05$:** Statistically testable via $V_d$, but `0.05` itself has no mathematical derivation (pending founder lock).


4. **Verdict precedence:** Complete and consistent under G0–G9.


5. **Dev selection / freeze / confirmation:** Sound against peeking; does not cure small-$n$ skew.


6. **Retrospective linkage:** Properly restricts claims to retrospective pairings; cannot support real-time dispatch claims.


7. **$\varepsilon$ selection & placebo:** Defensible as pre-frozen heuristics/diagnostics, not theorems; `B2` couples to `B0`.


8. **Serial dependence & low power:** Do **not** invalidate the design's internal integrity, but *do* sharply limit interpretability (high odds of `INCONCLUSIVE` or `NO ADVANTAGE (TRIVIAL)`).



### Worth Pursuing?

Yes, **only** as a bounded, low-cost retrospective audit of certification mechanics—not as a high-yield discovery line. Before any acquisition, lock `c_min` (and freeze the $\varepsilon$ rule/C1-7 wording), preserve all existing holds, and accept that `INCONCLUSIVE` is a likely, valid terminal outcome.

**Final Verdict (design readiness only): REVISE**