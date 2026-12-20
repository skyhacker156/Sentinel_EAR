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
