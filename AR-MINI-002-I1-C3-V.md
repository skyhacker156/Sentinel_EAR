# AR-MINI-002-I1-C3-V | HOLD before CAL

Candidate 09b27a724d1c584dd732bc7528bc83829c9bd2fc  
Pins d8ed1357b203c7916262e1127124d15170542b44  
Protocol 4a659ab38162be42bb5ba45cb1b3a93f50605ff7  
SHA-256 a0233d15105a8ea57ef91636dde4d9741f4955bdb5b3b268e982b6bc358315d3

**PASS for documentary adoption of B-C2. HOLD for separately authorized CAL on C3.** Two reproducible §9 violations remain in E1. CAL binds the exact code digest, so correcting E1 afterward would invalidate the seal. Resolve both before reservation.

## Independent counterexamples

Both use fresh C3Terminal.setUp temporary paths, stubbed work and the fixture seal via _e1(). Neither changes candidate files. Each returned 3 and wrote a terminal record. In both cases the confirmation JSON still matched its sidecar on independent reread.

1. **Completed invalidation misclassified.** Stub confirm to return status "INVALID_PIPELINE: halted after N1-30". Wrap os.replace to call the original and then raise KeyboardInterrupt only when the destination is AR2_CONFIRMATION.json. This models Ctrl-C immediately after final rename. Expected completed invalidation with no execution failure, since H1 is inapplicable. Observed EXECUTION_FAILURE at confirmation_seal alongside STANDS AS SEALED. At ar2.py 873–874 the completion flag changes after publish returns. Lines 785–786 only recognize H1 as E1's last file in that interval. The supplied interrupt test triggers later at console output. Recognize the final file appropriate to the decision before entering publication. Retain failure handling for interruptions before rename and for nonterminal confirmations.
2. **Sealed confirmation misreported during H1 failure.** Keep the default successful confirmation stub. Set transfer to raise RuntimeError. Make file_sha raise PermissionError only for the published confirmation during error handling. This models a transient read denial with writable output. Expected the known publication digest and a clear indication that rechecking was unavailable. Observed h1_transfer failure, confirmation "NOT PUBLISHED", null digest and sidecar_matches false. Lines 718–750 infer publication from a successful reread, losing the hash already returned at line 873. Preserve publication evidence across H1 and distinguish failed revalidation from absence. The decision remains sealed. No overwrite occurred.

## Consolidated checks

- Compared B-C1 at 566e725d6bf4c3f8d4e3b4b3c8b74f95f090988c with B-C2. All 10,333 bytes from the §1 heading through old EOF match. Only front matter, a separator newline and §9 differ. Section 9 governs terminal evidence, completion, publication, prior results, failures and no retries. No scientific amendment.
- Verified the earlier independent C1-V report against e48103dce43413241a36d1e2c7c9d49fe85c5053. Carry forward unaffected generator, stream, prefix, ranking, inference, N2, precedence, timing and conditional transfer findings. No author check counted as verification.
- All three findings addressed by C2 are closed. Ordered development records bind retention and per-weight inputs and gains, including offsetting changes. Seal loading requires schema and manifest digest. Integer paired counts and exact linear percentile interpolation preserve inclusive equality and adjacent decisions for C10, D20 and H1. Malformed N1 returns invalidation before ordinary summaries, including missing D at 18. Ordinary N1 exceptions retain detail.
- Compared ar2.py directly against 60ad33565993b6cf0507a943779810c7ce8e1bfe. Scientific routines unchanged. Changes concern identity, reservation, output and execution handling. Both protocol digests and sidecars verified. All nine candidate hashes match SHA256SUMS.txt and PIN.txt. Launcher code, tests and requirements hashes agree. Pins commit changes only PIN.txt.
- Independently ran C2Manifest, C2Gate, C2N1Terminal and C3Terminal, 35/35 passed. Covered CAL and E1 errors, interrupts, failed writes, fallback storage and console, ordinary H1 failure with preserved confirmation, completion and reuse refusal. Linux Python 3.12.16 / NumPy 2.3.5 refused production version checks as expected. Stubbed env_ok only in the isolated fixture process for these tests and the two extra probes. Windows PowerShell 5.1 and pinned Python 3.13 / NumPy 2.5.3 runtime unverified.
- Same home-relative markers and B-C1 identifier 5397c223b87e8bbe, exclusive creation and no cleanup or retry route in normal CLI use. Fresh output directory and existing result/sidecar refusal protect serial use. Final JSON follows sidecar. Existence check plus os.replace assumes no competing external writer. Marker retention, same home and external digest provenance remain operator controls.
- Documented exceptions include forced termination, crash, power loss, unavailable storage plus console, second interrupt and reservation gap. Directory entries lack durability guarantees. An unexplained consumed marker still forbids retries. Neither probe falls under those exceptions.

Fixture data and stubs only. No implementation edits, experimental stages, experimental seeds or acquisition. Activation NONE. STOP.
