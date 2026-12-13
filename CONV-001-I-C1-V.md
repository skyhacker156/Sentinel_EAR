# CONV-001-I-C1-V | PASS for isolated offline preparation, HOLD for elicitation

Candidate 086ca3c04c40353b49b3141cb6cabb46e4063dd9 against frozen protocol 12eed9aa43be063e937647e89850077615559ba3. Separate founder authority required. No release issued.

## Material blocker B1 — published freeze and mapping

Sections 5–6 and 8 require VOID on a mismatch with published hashes. The README publishes the run manifest and sessions.csv. conv.py:106–134 hashes the mapping.sha256 file, not the private mapping itself. The published manifest alone therefore omits the direct mapping digest. seal prints that digest but the workflow does not require publishing it separately. score compares local files only to the local manifest.

Independent synthetic counterexamples:
- Sealed a private A/B/C mapping, froze the run and swapped A/B in the private file. manifest_ok returned true. Scoring returned NOT SHOWN instead of VOID. The original digest file stayed unchanged.
- Changing P1 alone failed integrity. Updating its local manifest entry too passed integrity and yielded a non-VOID result despite divergence from the original freeze.

Before session 1, require an external anchor for the exact frozen manifest and order and publish the direct mapping SHA-256 separately, keeping the mapping private. Verify the run against that anchor before elicitation and scoring. Require founder-local private mapping verification with only match/mismatch disclosed to the blinded scorer. Any mismatch must force VOID. Never replace the published reference. This can be a separately verified procedural control. No primary scoring change indicated.

## Independent checks

- Python 3.12.16, 15/15 candidate tests passed. Five source manifest entries matched, including the protocol obtained at its frozen commit. Manifest SHA-256 32b9879f78177fb66ae987ba0b48362ffe1d0fb05dde683c7956b960a05016e0.
- All 54 synthetic session references matched independently rendered frozen prompt bytes across 16 texts and six repeats. Missing response and BOM-only file refused. UTF-8 BOM/CRLF preserved, invalid UTF-8 refused. Windows itself untested.
- Independent rational recomputation used determinant-based LOSO, all valid other-scenario training observations and identical complete-triple denominators for all four MAEs. Per-scenario P, B, D, RI, baseline selection, F and M matched. Positive 24 points R1 F8 M0.975735 SHOWN. Negative 24 R3 F3 M−0.027135 NOT SHOWN. Incomplete 15 R3 F2 M−0.137500 VOID. Additional seven-triple fixture used 21 points and selected LOSO. Exact framing ratio 2 did not trigger the strict greater-than flag.
- Descriptive pilot only. NOT SHOWN is not evidence of absence.

## Bounded workflow limitations

The scorer needs labels only. Keep the private mapping and unredacted replies founder-local, as replies may self-identify. Fresh isolated chats, memory/projects/files/repository access off, exact clipboard transfer, no retries, and one-time scoring are operator controls. Nonempty files do not prove distinct sessions. Preserve original replies and their hashes before scoring. Section 7 repeat differences are keyed individually but codes are aggregated. Retain paired codes with the six differences for reporting. The next command and tests emitted unclosed CSV ResourceWarnings.

Synthetic checks only. No implementation change, actual elicitation, PRED-002 data access, acquisition, paid resources or financial execution. All existing holds preserved.
