# TRX-001-MINI-010-I-C1 — targeted corrective candidate

Against candidate `055125775a12d54629ad6dfe3593749382d3bc4f`; independent verification `2c6d36dd80ec4e4139155d7f73b907b677a5de36` (HOLD: B1, B2).
Holds: HFX-001 STOP. Activation NONE. No experimental execution, no MINI-010 experimental seed consumed, no optimization or historical acquisition.
Unchanged: experimental definitions, classification rules, thresholds, experimental seeds, `PLAN.md`, `FIXTURE_PARAMS.json` (1c6aada1…), `FIXTURE_PARAMS_ADDENDUM.json` (4e208c7c…).

## Publication order (verifiable in git)
1. `ca9cd05` — F8 spec (`FIXTURE_PARAMS_C1.json`), acceptance A1–A5, single-attempt rule, corrective code. No F8 outcome existed.
2. `F8_ATTEMPT.json` (this branch, next commit) — the one F8 attempt, run once with `fixtures010.py --attempt-f8`; the ledger refuses a second attempt.
3. Full tests, regenerated report, this document, checksums.

## B1 — F3 shortfall, F3b status, prospective validation
- **F3 is preserved as a historical shortfall.** The plan expected MAGNITUDE (SHRINKAGE); the first evaluation returned PREMISE-NOT-REPLICATED (P0 MIXED: seed-1 harm lower bound −0.00112). The test now asserts that outcome exactly instead of accepting either; it can no longer be read as certifying the plan's requirement.
- **F3b stays supplemental** (added after the shortfall; s 0.25, amp 6). It is recorded as such in the report and is not the clearance evidence.
- **F8 is the single prospective attenuation validation.** s_true 0.30, amp 5.0, planted/bootstrap noise labels `TRX-001-MINI-010-FIXTURE-C1|…|F8|{k}` (distinct from every other fixture), seeds 1–3. Acceptance fixed beforehand: A1 label exactly MAGNITUDE (SHRINKAGE) and one class; A2 P0,P3,PM,PS,P5 SUPPORTED and P1 NOT SUPPORTED; A3 forward and reverse source CONFIRMED; A4 s* 95% interval strictly inside (0,1) every seed; A5 no CONTROL-FAILED/EVIDENCE-HOLD.
- **Result (attempt 1 of 1): accepted, A1–A5 all true.** Label MAGNITUDE (SHRINKAGE); harm lower bounds +0.367/+0.333/+0.499; s* estimates 0.334/0.313/0.290 with intervals inside (0,1); source CONFIRMED both directions. No parameter, threshold, seed or classifier was adjusted.
- **Disclosure:** F8's parameters were chosen with F3/F3b outcomes in view (stated in `FIXTURE_PARAMS_C1.json`). Its independence is in the noise labels, the pre-publication of parameters and acceptance, and the one-attempt rule, not in ignorance of F3. A passing F8 shows the classifier can return the class on a planted attenuation of this size; it does not show power at F3's size.
- Revised F7 acceptance and the F4 coverage check (≥2 of 3 seeds, s* gate SHIFTED) are recorded as explicit refinements (`refinements` in the report). **They need an explicit founder decision**, as does the F8 validation itself.

## B2 — complete report validation
`mini010.validate_report` replaces the old gate. `run` now requires `--report-sha256` (the reviewed report digest), and the aggregator re-validates. A report passes only if all of: schema `…FIXTURE-REPORT-2` and required keys; reviewed digest matches (one extra byte fails); `report_digest` self-consistent; `all_passed`; code digests (driver, fixtures, tests, PLAN, mini009, mini008) match current files; three parameter-file digests match values hard-coded in the driver; the test list equals the AST-derived list from the test file, each passed or a named environment skip; every fixture entry's digest valid and its outcome **re-derived** from the recorded per-seed intervals; approved labels; F3 historical-shortfall and F3b supplemental records present; F4 coverage; F7 no positive class; F5/F6 injection evidence; all five refinements; truth table (38,016 cases) recomputed; F8 ledger present, digest-valid, attempt 1, produced by this driver/fixtures/params, equal to the report entry, A1–A5 recomputed; environment packages equal the pins.
Tests (class `ReportValidation`, intact positive control versus mutations): the verifier's stripped report (`driver_sha256` + `all_passed` only) fails, as does dropping any required section; a changed fixture result with unchanged summary fails with and without a recomputed report digest and with a repaired entry digest (re-derivation catches it); failed/missing/extra/illegitimately skipped tests fail; the two environment skips pass only with their reason; any code/param/environment digest change fails; removing F3/F3b/F8 records fails; truth-table and ledger mismatches fail; reviewed-digest mismatch fails; aggregation with a stripped or wrong-digest report yields CONTROL-FAILED (C9). `main()` assembles the report and runs the same validator before writing it.
Code edits after the F8 attempt would invalidate the ledger binding by design; none were made.

## Results
64 tests passed, 0 skipped (git history available), 89.5 s. Report self-validated. `python_matches_pin` is **false**: tests ran on CPython 3.12.3 with the pinned numpy/scipy/HiGHS/psutil; the pin is 3.12.16. The report is therefore not evidence from the pinned host; the verifier should re-run there (the verifier's host did match the pin).
Resources unchanged: ≈68–90 s tests, child peak RSS ≈186 MB at fixture scale; production estimate (unmeasured) ≈620 s (480–800 s) for three seeds against a 1,080 s child deadline.

## Independently verified vs author-reported
Everything above is author-reported. Not independently checked: F8 result, the new validator, the regenerated report.
Execution would need a separate authorization quoting the driver SHA-256 and the reviewed report SHA-256 listed in `SHA256SUMS`.
