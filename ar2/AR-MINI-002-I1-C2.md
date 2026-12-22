# AR-MINI-002-I1-C2 — Targeted implementation corrections (Claude)

- Base candidate `0171ef1cd253be70e0c3102196ede9df45a0a3ed`.
- Independent HOLD `e48103dce43413241a36d1e2c7c9d49fe85c5053` (AR-MINI-002-I1-C1-V), blockers 1–3.
- Frozen protocol `566e725d6bf4c3f8d4e3b4b3c8b74f95f090988c`, SHA-256 `5397c223b87e8bbec2d9e76ae093aabd85f5b3d905a7fda1174268c1ade49431`, re-verified and unchanged.
- AR2FIX fixtures only. No calibration stage, confirmation, experimental seeds, held-out evaluation or acquisition. Activation NONE.
- Status: author-tested. Independent Codex verification is pending; this report does not lift the HOLD.

## 1. Development manifest and calibration input binding (§8)
- The pre-future retention seal is unchanged.
- `dev_manifest` now hashes one ordered document: family F1–F5, group, checkpoint, retention seal, B's test value and, for each of the 8 weights, the test value and paired gain. Floats use exact `float.hex()`.
- The same gain arrays feed both the weight choice and the manifest.
- The seal carries `dev_manifest_sha256` and `dev_manifest_schema` (`AR2-DEV-MANIFEST-1`). `load_seal` refuses a missing or malformed value of either, before the E1 marker is reserved.
- Fixtures: independent digest reconstruction; offsetting and swapped group gains with identical means, weights and retention seals; fixed prefixes with changed test values; a one-ulp change to one weight; a common shift with zero gains; seven manifest-defective seals refused with no marker consumed.

## 2. Exact inclusive false-exclusion gates (§5, §7)
- C10, D20 and H1 share `fe_gate`. Paired differences and bootstrap totals are integers.
- The linear 0.95 quantile sits at order position 19(R−1)/20, so 20 × quantile is an integer. It is compared as `50 · q20 <= 20 · rows`, with no floating-point step.
- The observed-breach test is also an integer comparison. Division happens once, for reporting.
- Fixtures: the verifier's (1,1,7,7,4) construction driven through `confirm`, now giving 0.02 and CROSSOVER CONFIRMED; 19, 20 and 21 per 1,000 for C10 and D20; 3, 4 and 5 per 200 for H1; the smallest interpolated step above the limit (20.05 per 1,000); breach versus uncertain bound; agreement with NumPy's linear quantile.
- Reporting additions: an `exact` integer block on every gate, and `observed_diff` and `failure_type` on D20 and H1 as well as C10.

## 3. N1 invalidation and terminal result (§6)
- `n1_stage` returns the failure detail before any diagnostics are computed. `n1_check` handles malformed rows, cells, keys, ids and non-finite or non-float test values.
- An exception while collecting, checking or summarizing N1-30 also becomes INVALID_PIPELINE, with its step, type and message recorded.
- Fixtures drive `cmd_e1` itself with a temporary marker and seven malformed N1 cases, including the reproduced missing D at checkpoint 18. Each leaves a hashed `AR2_CONFIRMATION.json`, no decision, no family other than N1-30, no H1, and a refused second run that leaves the first result unchanged.
- Consequence: an invalid run no longer carries an N1-30 diagnostics block; `N1_detail` replaces it.

## Results
- **C2 code:** 51/51 pass (Python 3.13.18, NumPy 2.5.3, Linux); 33 carried forward unmodified, 18 new.
- **Same test file on the C1 code:** 14 of the 18 new tests fail, reproducing all three blockers, including the observed 0.020000000000000004. Three of the 14 fail because they call functions that C1 lacks. The other 4 cover behaviour C1 already handled.
- **C1/C2 parity on AR2FIX** (small sizes; w = 3, 9, ∞): calibration weights and table, all confirmation output outside the two FE gate blocks, and H1 output outside its gate block are identical. Gate results agree, with bounds within 1e-12.
- **Unchanged:** generators, seed labels, scoring, ranking, tie rules, bootstrap indices, T1–T4, N2 checks, decision precedence, attribution, `reserve` and single-use refusals.
- The real marker folder was not created.

## Limits
- **Not run here:** `run_ar2.ps1` on Windows. Only its two embedded hashes changed.
- **Manifest scope:** the seal holds the manifest digest, not the records. Checking the digest against its inputs requires recomputing the AR2DEV records, which needs its own authorization because recalibration is prohibited. Writing the records out would add a CAL output that §8 does not define, so it was not done.
- **Exceptions after N1-30 passes** still end E1 with a traceback and no result file, although the marker is consumed. The protocol defines no status for that case, so none was invented. This is open for a founder or verifier ruling before E1.

## Use
Follow the procedure in `AR-MINI-002-I1.md`, but check out `claude/ar-mini-002-i1-c2` at its PIN commit. That file's branch name and test counts are historical. Seals or artefacts from I1 or I1-C1 are refused by the code hash. CAL and E1 each remain separately authorized.
