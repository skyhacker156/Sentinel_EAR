# AR-MINI-001-V | HOLD for E1

Candidate 58fd1d3e50ea15ce062abbe358c6bb0b1ab3f71b  
Pin a55f4ec15f6f336ef9bb6cdb71ebfda7cb32c6a7  
Protocol fc996b45067ba9b94b89cf56a6e87ce8028c9857

## Required corrections

1. **N1 (§6).** armini.py 223–225 accepts agreement and zero gain without enforcing IDs. With FIXTURE N1 group 3 and a stub ranker returning 1–20 for both arms, evaluate_group produced zero gain. Passing 200 copies of that row to check_n1 returned PASS. The unmodified ranker correctly selected 0–19. Check both actual lists against 0–19 and require exactly 200 primary rows for E1. Reject empty or incomplete results. Lines 255–282 currently compute F verdicts and N2 before checking N1, then strip F verdicts on failure. Validate N1 first and halt on failure with only the hashed invalid status. Preserve bootstrap child assignments by original family index.
2. **Single execution (§9).** armini.py 298–302 refuses only an existing output path. run_armini.ps1 16–18 supplies a fresh timestamp. A later launch passes that guard. test_armini.py 173–175 covers only path reuse. Reserve one fixed protocol/version marker atomically before generating any experimental group, independent of the output path, including direct CLI use. Keep it after failure. Verify repeat refusal with a stub and two destinations. Retain the founder no-rerun rule across machines.
3. **Reporting and literal constants (§§5–6).** summarize_family records individual FE rates without required Wilson intervals. Only N2 gets special Wilson bounds. Include primary single-arm intervals and confirm their nominal level. check_n2 uses exact 0.05/3 and half-tail probabilities, slightly different from specified 0.0167 and 0.00833/0.99167. Align or explicitly ratify the precision before E1. Coverage is approximate. The C timer uses process_time around a separate prefix copy plus score, not the specified perf_counter for the score alone. Separate copy time and label elapsed versus CPU correctly.

## Verified scope

- Recomputed protocol and I1 document hashes. Protocol SHA-256 9f6b513ad31a09840bce10004176ba2092677169bab727d35707518ba857040e matches code. PIN.txt names the candidate. All four files match both SHA-256 lists and both launcher Python pins agree.
- Independently reconstructed FIXTURE group 3 for each family from SHA-256, four child streams, scalar curves, validation and test noise. Agreement within 1e-14. Both cutoffs matched independent doubled ranks and ID selections. Persistence counts preserve the mean ranking.
- Instrumented evaluation received an owned read-only prefix and hashed retention before final validation or test reads per call. This is a function boundary. The t20 call follows t10 evaluation.
- Fixture seed 718, child 5, 11 resamples of four rows reproduced the shared matrix and both linear intervals. Production defaults and c−b pairing checked statically. Five constructed cases confirmed verdict order, boundaries and small-gain annotation. N1 status takes priority over N2. No t20 verdict.
- Seed generation is prefix-separated. The supplied test at line 21 derives a default experimental seed integer for comparison without drawing from it. I skipped that suite and used independent fixtures only. Consider removing that derivation from fixture tests.

NumPy 2.3.5 available versus pinned 2.5.3. Component checks only, no pinned runtime certification. Launcher and single-use logic inspected statically. No main, run, experimental seeds, experimental outcomes or implementation changes. Existing holds and STOP decisions preserved. Activation NONE.
