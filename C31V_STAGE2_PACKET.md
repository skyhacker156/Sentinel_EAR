# BRIDGE-001-B-C3.1-V — Codex STAGE 2 packet (reconciliation)

**Open only after your Stage 1 assessment is committed.** Activation NONE.

## Reconciliation tasks

1. Compare your Stage 1 findings with the C3 methodological review (T1) and the author's traceability (T2). Where they differ, which is correct and why?
2. Check that each correction in T2 is actually made in the operative text you reviewed.
3. Note the provenance classification (T3). The C3 methodological review was not blinded.
4. List every change of judgment from Stage 1 to final, with its cause.
5. Final PASS/HOLD for design readiness, with checksums, to codex/bridge-001-b-c3-1-v.

## T1 — C3 methodological review (non-author, non-blinded)

Source: `BRIDGE001B_C3_GEMINI_METHODOLOGICAL_RETURN.md` at `0c6c404dfd7dc3570f82257cc55ba9f5ecfc0372`, full file. SHA-256: `5379fd33bbfa34539a9e4c5e1a0a73ef1cd6ef82b26bb12420063f24985896fc`.

````text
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
````

## T2 — C3.1 finding-to-correction traceability (author)

Source: `BRIDGE-001-B-C3.1_TRACEABILITY.md` at `1d680894ccdfdeb2f9697126fb44d630c5c0df26`, full file. SHA-256: `008c45084e9c192ea4cbbf7ce302ea24b640ce9fd0f6035c77e87b5b699060af`.

````text
# BRIDGE-001-B-C3.1 — Finding-to-correction traceability

Author: Claude, who authored C1, C2 and C3. Source of findings: the C3
methodological review at `0c6c404d` (non-author, non-blinded; C3.1-5).

| # | Finding in the review | Classification there | C3.1 correction | Effect |
|---|---|---|---|---|
| F1 | c_min = 0.05 is a policy choice and needs locking before data | Material blocker (Q4, Q14) | C3.1-1: frozen as a prospective research-utility threshold, with no operational or economic meaning | Parameter fixed; no change to the estimand |
| F2 | The ε-selection rule needs a pre-data freeze. B2 is coupled to B0 | Material blocker (Q9, Q14); non-blocking clarification (Q8) | C3.1-2: definition of ε\*, units, grid, deterministic rule, ties, no-qualifying disposition; substitution clause deleted. C3.1-4(b): dependence stated, and agreement between B0 and B2 is not corroboration | Closes discretion. The grid itself was **missing** from C3 ("a pre-declared grid" was never given); this is a defect the review did not name |
| F3 | B1 must use only departures completed strictly before T | Material blocker (Q14) | C3.1-3: strict < T on the actual gate-departure timestamp; scheduled-date membership; cross-midnight rule | Narrows B1 at the boundary minute |
| F4 | The comparator gates at 0.05 are unadjusted against bridge tests at 0.05/3 | Non-blocking (Q2, Q5) | C3.1-4(a): states that P(false USEFUL) ≤ 0.05 and that no control is claimed for TRIVIAL | Documentation only |
| F5 | Check whether certified volume is concentrated on one day | Non-blocking (Q4, Q14) | C3.1-4(c): concentration measure, leave-one-day-out, CONCENTRATED qualifier, report-only | Adds a diagnostic; no gate change |
| F6 | C1-7 "scheduled wheels times" wording is understated in the rationale | Non-blocking (S2 §4) | C3.1-4(d): field list corrected, STOP and all prerequisites kept | Wording only |
| F7 | Rationale overstates by calling the additions "substantive new statistical content" | Non-blocking (S2 §4) | None. Recorded here; the claim is withdrawn in favour of the review's description ("careful testing specifications") | — |
| F8 | Serial dependence and low power limit interpretability | Disclosed boundary condition (Q13) | None. Not correctable by documentation | Unchanged |
| P | Reviewer received both stages at once | Disclosed by the reviewer | C3.1-5: classified as non-author, non-blinded | Provenance |

**Unaffected:** C3-1, C3-2 (except B1, per C3.1-3), C3-3 (except the B2 radius),
C3-4 (except step 1's ε text), C3-5 (except c_min status and multiplicity
documentation), C3-6 gates G0–G9, the V11 clearance record, acquisition holds and
the frozen methods manuscript.
````

## T3 — C3.1-5 provenance classification

Source: `BRIDGE-001-B-C3.1_AMENDMENT.md` at `1d680894ccdfdeb2f9697126fb44d630c5c0df26`, lines 130–141. SHA-256: `c8139d59d74b6913b00fb76e949e6a63990dbc5787c1ba2875a4d11600aeea9a`.

````text
## C3.1-5 · Provenance of the C3 methodological review

`gemini/methodological-returns` @ `0c6c404dfd7dc3570f82257cc55ba9f5ecfc0372`,
`BRIDGE001B_C3_GEMINI_METHODOLOGICAL_RETURN.md` (SHA-256
`14810f480be6f07309398b5ff41ebea89f55c96dca8a6543a0d84bbab858963b`).

**Classification: non-author, non-blinded methodological review.**
- The reviewer disclosed earlier exposure to the C1 and C2 reviews.
- It received Stage 1 and Stage 2 in the same turn, so its Stage 1 answers were
  written with Stage 2 available.
- **Blinding was not achieved for this review.** No blind-first claim is made
  for it.
````

## T4 — C3 companion: traceability, design changes, unresolved issues, author recommendation

Source: `BRIDGE-001-B-C3_ADJUDICATION.md` at `52b241a6c5c92e3fe03ab7cdff88b50b6e32bf4b`, full file. SHA-256: `bb3e8f03530d22b3c84a1cc04f945b3b49f73b75180033b287164aaa56542fdc`.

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

## T5 — C3 author rationale withheld from operative text

Source: `BRIDGE-001-B-C3_SPEC.md` at `52b241a6c5c92e3fe03ab7cdff88b50b6e32bf4b`, lines 184–198. SHA-256: `8678f57c29b2dbbb535d730a0d256944006c8a62b88702e3d05619747a444122`.

````text
- This is an intersection-union test, so no further multiplicity adjustment is
  needed within a bridge.
- The comparator tests are shared across bridges and run at 0.05 each.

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

## T6 — Your C2-V final return (for reference)

Source: `BRIDGE-001-B-C2-V_FINAL.md` at `2dd27d81fbe16aec418f56b01f52ac02e4752b25`, full file. SHA-256: `5b2614c8c39cbbc14c8827b56cc5d675f9fceca4d8c84dc5493b1df960b54ab5`.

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

