# OFC-069 P2 author verification

**P2 IMPLEMENTED — READY FOR INDEPENDENT VERIFICATION**

- Candidate branch `codex/ofc-069-p2`
- Candidate commit `ac66815bfd0bbabfdb71e8e62ded82db88502a6d`
- Candidate tree `20a9b4007b95ec85dda1612abcf844608ffa4aa8`
- Sole parent `feed27281feeb524b082d7e1fba2af626c9a34d3`
- Authorized proposal `1b1bd9d9d29a85ba311e71af64d71410061ac937`

## Changed-file register

- `harness/sl_pt_001i/operational.py` — apply the approved patch as published. Align the first ordinary first-contact EXIT acquisition and each eligible invalid-data retry.
- `harness/tests_i/test_ofc069_exit_alignment.py` — six offline tests covering phase boundaries, invalid-data retry and exhaustion, fresh acquisition order, refusal with zero EXIT intents/POSTs, BUY decline, legacy fixed hold, and frozen digest equivalence.

No other files differ in the candidate tree.

## Author results

Linux, Python 3.12.16, Git 2.56.1. Offline fixtures only. Existing fixture ResourceWarnings remained nonfatal.

| Command from `harness` | Result |
| --- | --- |
| `python3 -B -m unittest discover -s tests_i -p test_ofc069_exit_alignment.py -v` | 6/6 PASS |
| `python3 -B -m unittest discover -s tests_i` | 376/376 PASS (370 existing plus the six targeted tests) |
| `python3 -B -m unittest discover -s tests` | 214/214 PASS |
| `python3 -I -B <verifier-dir>/ofc041_run06_closure_verifier_selftest.py <candidate>/harness` | 11/11 PASS |

The closure verifier and self-test files matched the published hashes at `5622777ae64c306da9ae6044c301d74f30a54ed1`. The 27-field frozen Run 06 policy fixture reproduced digest `6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b`. Policy and preflight files are unchanged. Digest equivalence does not establish sizing on a fresh quote.

Archive `Sentinel_EAR-ac66815.zip`, SHA-256 `f8877d5993d7e9d19e903267a431e37b31741597f855f4c71700781d48961fa9`. Verified all 729 member paths, modes and blob hashes against the candidate tree. The remote tree hash matched the tested local index.

## Timing and authority

Under defaults the initial requested sleep is 120 to under 180 seconds after BUY settlement processing returns. At most nine aligned retries each request 30 to under 90 seconds, for a cumulative requested sleep under 990 seconds. In the exhaustion fixture, requested sleep was 935 seconds, plus 350 seconds of simulated acquisition time. Wall-clock exposure includes settlement, data latency, scheduling and human inspection and can persist after incident closure. Founder acceptance of the requested-sleep budget was for offline evaluation only.

Activation NONE. This record reports author verification. Independent exact-pin verification and operational renewal are separate. No broker connectivity, actual orders, recovery, operational adoption or Run 07 release occurred.
