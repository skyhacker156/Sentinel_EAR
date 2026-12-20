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
