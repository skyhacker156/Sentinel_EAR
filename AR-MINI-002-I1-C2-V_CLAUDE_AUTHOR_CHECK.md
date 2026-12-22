# AR-MINI-002-I1-C2-V | HOLD before CAL (author check, NOT independent)

**Provenance:** performed and written by Claude, the author of C2, and published to this codex/ branch on founder instruction. It is not a Codex return and does not satisfy independent verification. The name `AR-MINI-002-I1-C2-V.md` is left free for the Codex record.

Candidate 60ad33565993b6cf0507a943779810c7ce8e1bfe  
Execution pins 0af1ca8d59228de8e867326dd5fa41e6f5727f77  
Frozen protocol 566e725d6bf4c3f8d4e3b4b3c8b74f95f090988c

## Record recovery
All origin branches were searched on 21 December 2026 by branch name, filename, commit message and pin; pin content was searched on the 15 most recent branches. No C2 verification record was found. The founder-relayed summary (PASS for separately authorized calibration, 18/18, eight checksums) is recorded as reported only.

## Targeted checks (author-executed; Python 3.13.18, NumPy 2.5.3, Linux)
- Eight file hashes match PIN.txt, and all match SHA256SUMS.txt. The pin commit adds only PIN.txt.
- Protocol SHA-256 matches: 5397c223b87e8bbec2d9e76ae093aabd85f5b3d905a7fda1174268c1ade49431.
- The 18 targeted C2 fixtures pass, 18/18.
- No technical defect was found in the three corrections. The same author wrote the code and the fixtures, so this is weak evidence.

## Post-N1 exception limitation: CAL or E1?
Checked with stubs only; no seed derived.
1. **Execution: E1 only.** `cmd_cal` never calls `confirm` or `transfer`. In E1, an exception after the marker is reserved leaves the marker spent and no result file.
2. **Sequencing: the ruling is needed before CAL.** The seal binds the SHA-256 of `ar2.py`. Any later edit to that file, even an E1-only fix, makes `load_seal` refuse the seal ("seal code mismatch"), and a second CAL is refused and prohibited by section 8. Running CAL therefore freezes this limitation into E1.

This corrects the C2 report, which said the ruling was needed before E1.

**Related, not previously documented:** an exception inside CAL after its marker is reserved also leaves no seal and a spent marker.

## Verdict
**HOLD for calibration.** No C2 implementation defect is asserted. To clear:
1. Publish the original Codex C2 record, or have Codex perform a fresh independent check.
2. Founder ruling before CAL: (a) accept the E1 and CAL exception limitations as they stand, or (b) authorize a protocol amendment and code correction first, with re-verification.

Under 2(a), the exception limitation does not block CAL.

No calibration, confirmation, experimental seeds, implementation changes or acquisition. Windows launcher not executed. Activation NONE.
