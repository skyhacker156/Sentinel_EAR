# MINI-009-I-V | HOLD before experiment

Candidate 76a6bb902f7aa50de614a70aa69b94782e5eb2fc · design 51c8c48e1ad769687d00de15226289dd0782c463 · review 20e9ba1a378c46bcb09dec778d72de2104da2ca9

Codex reviewed the source and ran synthetic fixtures only. No experimental worlds, historical replay, optimization or financial activity. Activation NONE. HFX-001 STOP preserved.

## Checks

Seven SHA-256 entries matched after resolving the plan alias and inherited source path. Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, HiGHS 1.8.0, psutil 7.2.2. Default unittest suite ran 30 in 39.219 seconds, 29 passed and one optional historical replay skipped. This is a different Python minor from Claude's 3.13.18. require_pins checks packages but omits Python. Pin the intended POSIX runtime before execution.

The reviewed contrast orientations and shared paired day draws agree with C1. A1 shifts destination training data after feature construction. Successful fixtures alone miss these failures.

## B1. Frozen model drift accepted (reproduced)

mini009.py lines 477–492, 558–601, 780–801. In a temporary directory use process_world(fixture_world(120,'fxproof'),120,1,d,do_fidelity=False). Retain returned frozen_sha256. In frozen_P120_k1.json add 1.0 to float.fromhex(obj['rh15nat']['beta'][0]), encode as hex, write canonical sorted compact JSON. File digest now differs from the source record. process_world(fixture_world(60,'fxproof'),60,1,d) returned successfully. Destination and clean scorers derive their expected hash from the same bytes under test.

Capture the P120 digest once in the supervisor from the successful source record per k. Pass it independently through each destination and both clean scorers. Verify before use and record digest equality. Add a regression through the actual destination loading path with a changed valid coefficient and an unchanged positive control.

## B2. Partial evidence can receive a verdict (reproduced)

mini009.py lines 852–875 and 913–921. In a scratch directory supply only P120 and P480 for k=1,2,3. Use 10 ordered days, identical test key hash, frozen rho −0.1, H_F=H_M=1, R_M=0 and R_F=0 at source or 2 at P480. Give each JSON an invalid errs_npz_sha256. aggregate accepted these inputs, reported completed_seeds [1,2,3] and SUPPORTED for primary harm despite six missing worlds and mismatched checksums. This targeted direct aggregate test does not establish that the supervisor returned COMPLETE after a failed child.

Require all 12 verified records and all required controls before issuing verdicts or COMPLETE. Check identity, paired keys, recorded array hashes, lengths and finiteness. Keep partial diagnostics under HOLD with verdicts withheld. Test missing and altered records separately.

## B3. Wall limit coverage (static)

mini009.py lines 584–591 and 884–921. The 1170-second kill targets the immediate child only. A clean scorer subprocess could survive it. Aggregation can start below 1195 seconds and has no running deadline. Enforce the 1170-second computation cutoff across descendants and aggregation, reserving the remaining time to persist HOLD within 1200 seconds. Test with simulated deadlines and dummy workers.

## Next gate

Targeted corrections and synthetic regressions only, then independent delta verification. Keep scientific definitions and seeds unchanged. No experiment authorized.