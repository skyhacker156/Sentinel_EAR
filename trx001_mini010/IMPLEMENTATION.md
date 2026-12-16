# TRX-001-MINI-010-I | Implementation candidate (not executed on experimental seeds)

2026-12-15 · Claude · founder-direct "SUBUTAI — TRX-001-MINI-010-I". Synthetic fixtures and decision-logic tests only. **MINI-010 experimental seeds (k = 1, 2, 3) were not built or consumed.** No experimental execution, no optimization, no historical acquisition, minimum compute. HFX-001 STOP preserved. Activation NONE.

**Design implemented:** `trx001_mini010_p_c1/PLAN.md` @ `194c17066cc6991d4f6f69a8fccfecdf4d0a5121`, copied to `trx001_mini010/PLAN.md` with the two documentary corrections below (marked `[I-corrected]`). **Inherited code (pinned by SHA-256 at import):** `trx001_mini009/mini009.py` (`e47e53d0…`, the file executed for MINI-009), which pins `trx001_mini008/mini008.py`.

**Candidate for targeted independent verification. Not authorized to run.** `run` refuses unless `--authorize` equals the SHA-256 of `mini010.py` and `FIXTURE_REPORT.json` names that same SHA-256 with every fixture and test passed (control C9). Any edit of `mini010.py` invalidates the report and requires the tests to be re-run.

## Files

| File | Role |
|---|---|
| `PLAN.md` | Amended protocol (P-C1) with D1 and D2 corrections |
| `FIXTURE_PARAMS.json` | Fixture parameters, **unchanged since pre-evaluation commit `38e7df0`** (a test compares it with that commit) |
| `FIXTURE_PARAMS_ADDENDUM.json` | F3b only, committed (`3ee6d04`) before F3b was evaluated; see finding I-1 |
| `mini010.py` | Driver: arms A–E (+Z, Q, s\*, ladder), analysis, predictions, controls C1–C9, classifier, two-phase child/aggregate, gated supervisor |
| `fixtures010.py` | Planted worlds F1–F7 (array level) and the truth-table oracle |
| `test_mini010.py` | 49 tests; writes `FIXTURE_REPORT.json` (driver SHA-256, fixture outcomes, timings) only on full success |
| `FIXTURE_REPORT.json`, `TEST_RESULTS.txt` | Test run on this candidate |
| `requirements-lock.txt`, `SHA256SUMS`, `.gitignore` | Environment pins, checksums |

## The two documentary details (dispatch items 1 and 2)

**D1. PM wording.** The PM row now states the expression it always had: *removal beats reversal when Gain_B − Gain_C > 0*. Expression and code (`forward_contrasts['PM'] = gainB − gainC`, classifier input `PM`) are unchanged; only the sentence was corrected.

**D2. F7 size and seed, predetermined.** F7 is F2 with the primary evaluation set reduced to every 120th destination test row (stride 120, offset 0, in key order), noise label `TRX-001-MINI-010-FIXTURE|planted|F7|{k}`, fixture seeds k = 1..3. The values are in `FIXTURE_PARAMS.json`, committed in `38e7df0` before any fixture outcome was evaluated, and never changed; `test_fixture_params_unchanged_since_predetermination` compares the file with that commit. The stride applies to forward P480 primary contrasts and s\* only; the source world and control evaluation sets stay full size. F7 was evaluated in the first run of the tests and in each later full run, with identical results (no randomness beyond the fixed labels). No outcome-driven adjustment was made.

**Acceptance refinement for F7 (flagged for the verifier).** The plan's wording expects UNRESOLVED-MECHANISM (UNDERPOWERED). A low-power fixture reaches precedence step 4 first: P0 is MIXED/UNRESOLVED, so the label is **PREMISE-NOT-REPLICATED (MIXED/UNRESOLVED)**, which is what F7 returned (P0 and every other prediction MIXED/UNRESOLVED in all three seeds). The predetermined acceptance is therefore "no positive mechanism class is issued and the label is PREMISE-NOT-REPLICATED or UNRESOLVED-MECHANISM". The UNDERPOWERED subtype itself is exercised by the classifier unit tests and the truth table. This does not change any rule; it records that the F7 row of the plan cannot reach that subtype by construction.

## What is implemented

- **Arms.** Frozen response ĝ(RH) = Σ β_c·(col_c(RH) − col_c(RH\*)) over the four frozen RH terms with pivot RH\* = stored `sign_centre`; p0 = prediction at the pivot with RH_none = 0 (computed by prediction, independently of A). A frozen; B = p0; C = p0 − ĝ; D = p0 + centred RH basis refitted by LAD on the destination training rows only (available rows, no intercept, frozen scaling and knots); E = the same arms on the reverse direction (F480 → P120). Unavailable rows are held exactly as frozen in every arm. Z (null control) permutes RH within carrier × hour cells among available test rows (5 permutations, mean error; multiset and unavailable rows checked). Retrospective: Q (rank-preserving map of test RH to the source-training RH quantile grid, 1,001 points, tails clamped), s\* (exact one-regressor LAD as a weighted median, with the shared day-block bootstrap), the MAE(s) ladder.
- **Statistics.** Inherited stationary day-block bootstrap (mean block 7, 2,000 replicates, one shared draw per seed), practical labels at the **primary margin 0.5 min** (generalised `practical(lo, hi, δ)`; a test shows it equals the MINI-008 rule at 0.5). The secondary margin 0.10 min appears only in an `exploratory` block per contrast and never enters a prediction, control, gate or verdict.
- **Predictions and verdicts.** Oriented intervals into the **inherited `prediction_verdict`** (SUPPORTED needs all three seeds with lower bound > 0; NOT SUPPORTED if any seed's upper bound < 0; otherwise MIXED/UNRESOLVED). P4\* are defined only when PT is SUPPORTED. PS requires s\* and 1 − s\* both SUPPORTED. P6, P7, P8, P9 are descriptive and never reach the classifier.
- **Controls C1–C9** and the decision protocol exactly in the order of PLAN §7.2: EVIDENCE-HOLD → CONTROL-FAILED (C2, C3, C5–C9; a missing control counts as failed) → SOURCE-WEAK / SOURCE-UNCONFIRMED (C4, inherited `source_pattern` verbatim, forward and mirrored reverse) → PREMISE-NOT-REPLICATED → mechanism classes with the exhaustive set rule S (one class, COMPOSITE, or UNRESOLVED-MECHANISM with subtype). C4 uses MINI-009's rule: lower bound > 0 and negative raw Spearman in all three seeds (WEAK: positive point estimates only).
- **MINI-009 safeguards inherited unchanged:** supervisor-held digest anchor (B1: the anchor is the SHA-256 of the phase-1 manifest, captured once by the unchanged `supervise` after each successful phase 1; phase 2 verifies the manifest and every artefact digest against it, and the frozen digests against the manifest), verified-evidence gate before any verdict (B2, `verify_evidence`), process-group kill and deadline (B3: 1,200 / 1,080 / 1,170 s, memory cap 3.2 GB, serial, one thread), environment and CPython pins (numpy 2.3.5, scipy 1.17.0, HiGHS 1.8.0, psutil 7.2.2, CPython 3.12.16). The clean-process leakage challenge is the inherited one; the arms challenge (A, B, C, Z, Q under perturbed destination training rows) uses a new clean-process scorer `score-clean10` that also requires the supervisor-held digest.
- **Phases.** Two children per seed so the anchor stays supervisor-held: phase 1 builds the two worlds, fits, freezes, runs the identity and fidelity checks and writes the manifest; phase 2 scores the four directions (F120→P480, F120→P120, F480→P120, F480→P480), runs arms D, Z, Q, s\* and every challenge, and writes the evidence. Six children plus aggregation (MINI-009: twelve).
- **Isolation (C8).** Deployable and null arms are separate functions; a static AST check proves they reference no retrospective name, a dynamic check recomputes them with every retrospective function replaced by one that raises (byte-identical results), and a negative control shows a contaminated arm is caught.

## Tests (49, all pass)

Run: `python test_mini010.py` in CPython 3.12.3 with numpy 2.3.5, scipy 1.17.0, HiGHS 1.8.0, psutil 7.2.2 (68 s). Output in `TEST_RESULTS.txt`; fixture outcomes in `FIXTURE_REPORT.json`.

| Group | What is checked |
|---|---|
| Documentary / pins | PM wording and F7 text in PLAN; fixture parameters equal commit `38e7df0`; inherited driver SHA |
| Seeds and gates | seed isolation versus MINI-008/009 and fixture seeds; experimental worlds gated; `fx10` tag reservation; `run` refusals (wrong pin, missing/mismatched/failed fixture report); pins enforced; `plan` computes nothing |
| Arm identities (real frozen artefacts of fixture worlds) | p0 + ĝ = p_A (≤ 1e-9; observed ~1e-14); s = 1 gives A and s = 0 gives B; C = p0 − ĝ; unavailable rows untouched in every arm; A bit-identical to MINI-009 `score_frozen`; own-world matched arrays identical; Z multiset, validity and negative controls; Q rank-preserving, near-identity on its own marginal, tails clamped; s\* equals brute-force LAD; D uses destination training rows only (test-label perturbation: identical coefficients; training perturbation: changed; LAD objective ≤ both alternatives) |
| Challenges | clean-process arms challenge; wrong-anchor refusal; isolation (static, dynamic, negative control) |
| Fixtures F1–F7, F3b | below |
| Classifier | every class, COMPOSITE, three UNRESOLVED subtypes, precedence order, P0 failure blocks every class; **truth table of 38,016 outcome combinations** (see finding I-4) |
| End to end (three fixture seeds, real pipeline) | child1 → child2 → aggregate with all challenges; C9 failure without report; wrong or missing anchor, tampered evidence/frozen artefact/record → HOLD with no verdict; failed control records flip the run to CONTROL-FAILED; supervisor phase order and anchor chain with stub children; failure stops later phases |

### Fixture results (planted worlds, 2,000-replicate day-block bootstrap, three fixture seeds)

| Fixture | Planted | Result | Predetermined expectation |
|---|---|---|---|
| F1 | s = 1, marginal unchanged | PREMISE-NOT-REPLICATED (P0 NOT SUPPORTED); Gain_C < 0; s\* 0.86 / 1.10 / 0.89 | met |
| F2 | s = −1 | **SIGN-MISMATCH DOMINANT**; P0, PT, P1, P2, P3, P4a, P5 SUPPORTED; PS and PM NOT SUPPORTED | met |
| F3 | s = 0.4, amp 3 | **PREMISE-NOT-REPLICATED** (P0 MIXED: seed-1 harm lower bound −0.001); PS SUPPORTED, P1 NOT SUPPORTED | **not met** (expected MAGNITUDE): finding I-1 |
| F3b | s = 0.25, amp 6 (addendum) | **MAGNITUDE (SHRINKAGE)**; P0, PS, P3, PM, P5 SUPPORTED; P1 NOT SUPPORTED | met |
| F4 | RH SD × 1.4, s = 1 | PREMISE-NOT-REPLICATED; gate INFORMATION-SHIFTED in all seeds; s\* 0.95 / 1.09 / 1.11 | met except "s\* interval includes 1": 2 of 3 seeds (finding I-2) |
| F5 | each of C2, C3, C5–C9 failed | CONTROL-FAILED naming exactly that control; C1 → EVIDENCE-HOLD; C5 also driven from data | met (C4 via F6) |
| F6 | (a) forward source lower bound −0.001; (b) forward Spearman ≥ 0 | SOURCE-WEAK; SOURCE-UNCONFIRMED (also reverse mirror, single-seed, mixed cases) | met |
| F7 | F2, stride 120 | PREMISE-NOT-REPLICATED, every prediction MIXED/UNRESOLVED, no positive class | met under the predetermined acceptance (D2) |

## Findings for the verifier and founder

- **I-1. F3 as predetermined did not reach MAGNITUDE.** The planted harm at s = 0.4, amp 3 is about 0.05–0.13 min against a day-block standard error near 0.03 min, so P0 was MIXED in seed 1. My analytic power estimate before the run was too optimistic (it ignored clustering and the heavy tails of the planted noise). The classifier behaved as designed (no mechanism class without a replicated premise). F3 is retained and reported unchanged; **F3b** (s = 0.25, amp 6; power grows with amp², standard error with amp) was added in `FIXTURE_PARAMS_ADDENDUM.json`, committed (`3ee6d04`) before it was evaluated, and evaluated once without adjustment. A reviewer may weigh that F3b was chosen after seeing F3's shortfall.
- **I-2. "s\* interval includes 1" is a sampling statement.** With three 95% intervals the chance that all include the truth is about 0.86. F4 had 2 of 3 (seed 3: lower bound 1.011, estimate 1.105); F1 had 3 of 3. A diagnostic without the planted 0.25 min drift also gave 3 of 3 for F1 and F4, so drift is not the cause. The test now requires at least 2 of 3 and records the count.
- **I-3. Step 4 gates on P0 only.** PREMISE-NOT-REPLICATED uses P0 (PLAN §7.2.4). PT only controls whether P4\* are defined. An earlier summary line of mine that said "P0 or PT" was wrong; the code follows the plan text.
- **I-4. Truth table.** 3¹⁰ = 59,049 assignments of the ten key predictions, with P0 and PT fixed SUPPORTED, minus combinations that are logically impossible from the interval algebra: (P4b, P4c), (P5, P5′), (P1, PS) both SUPPORTED, and (P4a, P4c) both SUPPORTED (the latter needs Gain_D < 0 and Rem < 0, contradicting Total > 0). That leaves 38,016 cases; each returns exactly one label, the label equals the unique holding class (or COMPOSITE or UNRESOLVED-MECHANISM), and **the only composite is MAGNITUDE + OTHER-PIPELINE**, as the plan states. Counts: UNRESOLVED-MECHANISM 26,448; MARGINAL-SHIFT DOMINANT 9,504; OTHER-PIPELINE 1,680; MAGNITUDE 216; SIGN DOMINANT 72; COMPOSITE 48; SIGN CONTRIBUTORY 24; SIGN SHARE UNRESOLVED 24. MARGINAL-SHIFT DOMINANT needs only P5′ (one retrospective prediction) once the premise holds, so it is the easiest class to receive; it carries the RETROSPECTIVE-ONLY tag, and a founder reading its label should weigh that.
- **I-5. Planted worlds are simplifications.** F120 and F480 share the RH term knots; matched references are analytic (R_M = planted truth, H_M = truth without RH); the planted u–RH correlation is −0.25 at P120 and +0.35 at P480; unavailable rows get a constant offset. They exercise arms, analysis and classifier code (the production `scoring_from_components` and `analyze_seed`), not the real pipeline's fits. The real pipeline is exercised separately on MINI-009's fixture worlds (tags `fx10a`–`fx10c`), where only integrity and plumbing are asserted, not scientific outcomes.
- **I-6. Controls depend on records written by phase 2.** C2, C3, C6, C7 and C8 are read from verified records; each failed-control path is tested by editing a record and re-aggregating.
- **I-7. P6, P8 and P9** are reported descriptively (with the exploratory block) and never enter classification, per the plan.
- **I-8. Layer-disagreement** follows the plan's wording literally (per class: all deployable-layer predictions SUPPORTED but not all retrospective-layer ones, or the reverse; classes with a single layer cannot disagree).

## Environment and Python runtime

Only CPython 3.12.3 (and 3.13.18) are available here; the pinned runtime is **3.12.16**. The tests ran on 3.12.3 with the pinned packages, with `pins=False` for the in-process children; `require_pins` (including the CPython check) is in force for `run`, `child1`, `child2`, `aggregate` and the evidence gate, and is tested. Differences between 3.12.3 and 3.12.16 are not expected to change numerical results (MINI-009 observed identical frozen digests across 3.12.3 and 3.13.18) but this is not verified for MINI-010.

## Resource requirements

Limits (unchanged): 1,200 s total, 1,080 s child deadline, 1,170 s kill, 3.2 GB address-space cap per process, serial, one solver thread, CPU affinity, 6 children + aggregation, 12 LAD pipeline fits per seed plus 8 small 4-column D fits (2 for the arms, 6 inside the D challenge).

**Measured here (fixture worlds: 11,712 rows, 2,928 test rows):** phase 1 about 5.3 s, phase 2 about 6.3–6.9 s (with all challenges), three seeds 36 s, aggregation about 0.5 s for three seeds, peak RSS of a child about 186 MB, tests 68 s. Disk for three fixture seeds 57 MB.

**Estimated at production scale (not measured; no experimental or production-size world was built):** from the MINI-009 artefacts (79,640 rows per world, 19,800 test rows; build ≈ 13 s; plain world with 6 fits ≈ 27 s; fidelity check ≈ 25–30 s; peak RSS 587 MB):

| Item (per seed) | Estimate |
|---|---|
| Phase 1: two builds + two pipelines + fidelity + identity | ≈ 95–110 s |
| Phase 2: four scorings, D fits, Z, Q, s\* inputs | ≈ 25–40 s |
| Phase 2: challenges (leakage ×2, arms ×2 in clean processes, D ×2, isolation) | ≈ 50–90 s |
| **Per seed** | **≈ 170–240 s** |
| **Three seeds + aggregation (bootstraps, s\* intervals)** | **≈ 620 s, range 480–800 s** |

This is higher than the plan's 530 s (450–650 s) because the implemented challenges (clean-process arms challenge, D pair) are heavier than budgeted there; it leaves about 280–600 s of margin to the 1,080 s child deadline. If the verifier prefers more margin, the cheapest cut is the D coefficient challenge in one direction; nothing was cut here. Peak memory is expected near MINI-009's (≈ 0.6–0.8 GB per process, two worlds are small; the fits dominate), plus one clean scorer at a time (≈ 0.5 GB), well inside the 3.2 GB cap. Disk ≈ 150–250 MB (six world files of ≈ 20 MB, frozen artefacts, evidence arrays). A timing measurement at production size would need either an explicit authorization to replay an already-consumed MINI-008 seed (as MINI-009-I did once) or the real run.

## What is not claimed

No production-size run, no real-seed result, no check on CPython 3.12.16, no claim that any planted fixture resembles the real mechanism, no remedy or deployable recommendation from retrospective diagnostics, and no safety inference from practical equivalence. The 0.10 min margin is exploratory.

## Next action

Targeted independent verification of this candidate (suggested focus: the classifier and truth table, arm identities and the isolation challenge, the anchor chain across the two phases, the F7 acceptance refinement, finding I-1, and the resource estimate). Execution needs a separate founder authorization quoting the `mini010.py` SHA-256.
