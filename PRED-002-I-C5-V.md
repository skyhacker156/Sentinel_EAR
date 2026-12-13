# PRED-002-I-C5-V | HOLD for prospective 15-minute campaign acquisition

Candidate `2e12aff67ebdfdb42e44d63dd09dc56556e9c40a`  
Candidate digest `454a66707f8021d12c423934cfb192aae299ee47f5308425adec973fe76079f0`  
Manifest SHA-256 `e53a5c4963269cffbf324675fb82323a4e85f5429409d44a4ae913bf8d183d1a`

## B1. Existing slot authorization can bypass pre-acquisition binding

In pred002/campaign.py, cmd_slot derives the expected authorization but reuses an existing auth/slotKK.json without comparing its contents. The capture admission check validates digest syntax but does not compare the schedule and sizing hashes to the current campaign files.

Independent offline reproduction used a synthetic passing sizing archive, a valid 50-slot schedule and a clock inside slot 1. A test substitute for capture called the actual capture.admit and stopped before connection. The fresh authorization matched both SHA-256 values. Replacing only schedule_sha256 and sizing_raw_sha256 with different well-formed values in the existing authorization and repeating slot 1 passed admission again. Both comparisons were false. No slot was recorded. Later schedule checks can reject a session after its window has been spent.

The minimum correction is to compare the complete existing authorization to the newly derived record before capture. Refuse any mismatch without overwriting evidence. Verify exact reuse and separate schedule-hash and sizing-hash mismatch refusals before connection.

## Targeted results

- 13/13 manifest entries matched. Capture and replay were byte-identical to C4 `780aead3464798b8ebbaef96f152f941ea97daf7`.
- 10/10 targeted tests passed across Holds, SizingCompatibility, schedule rules, schedule/window and missed-marker binding, and ordered count-only progress.
- HOLD-TS1 closed. Protocol section 3 adopts receipt time strictly before the grid cutoff. A tied update enters the next snapshot.
- C4 compatibility is restricted to offline sizing evidence while both file pins match. C4 authorizations cannot start new captures or authorize evaluation. Missing, failed and wrong-raw sizing checks were refused.
- Campaign evaluation refused an incomplete campaign before invoking the predictive evaluator. Progress exposed counts only. No predictive evaluation ran.

## Disposition

Resolve B1 before acquisition. Founder-local SZ-2 raw hash verification, C5-compatible sizing revalidation and publication of the frozen schedule remain prerequisites. No new sizing capture indicated by this delta. No founder-local archive verification claimed.

Carry forward unaffected C4-V findings from `187f4fcbd6efe45895c187017d3043b204563079`. Preserve PRED-001A STOP and all unrelated holds. Activation NONE. Offline verification only. No implementation, broad regression, live acquisition, optimization, broker access or financial execution.
