# MARKET-COUNTERPOSITION-001-D-I1-V | PASS

25 December 2026 ET · Independent implementation delta verification · Activation NONE

Eligible for separately authorized Windows readiness testing only. No material blocker. No authorization for Setup, acquisition, evaluation, pilot access or trading.

## Verified pins

- Candidate 63a0a1240b4ec30c6381a69ce169811dc346ab04
- SHA256SUMS a7b5779a121fdee16f66ad0629341402e42d1480557234c0aac72df18b39f294
- FROZEN_CODE.sha256 93113197ba5ca40c61f914880e7ae03bcc7ea24075508e327b55de8d5566fb8b
- Launcher 8dbf67e3bd32f6adff2391853a6954a8dedd88b1528f6408e8819591db80c871
- D-C1 ca34294b8a78034ee31cbfafb89c95287995c785 and PASS f01ecfe0767fe67e347d45ae6deff251ac7d5aaa
- C baseline 682bc4b17c46a7968530b82c29240b43174fe6ba and PASS 7a19b3ff6b608603c3618420252ceb88d7bf7935

## Packet answers

1. **Delta PASS.** 36/36 manifest and 24/24 frozen entries match. Packet source and ledger hashes agree. Original C folder unchanged. Only cp_const.py and cp_acquire.py differ in src. Seven other modules, vendor and requirements match. Calendar truncation, schema identity fields, launcher label and frozen-manifest binding agree with the ledger.
2. **Design PASS.** Protocol, data, stopping and design PASS pins match. First 2,246 C dates, SHA-256 7b3b18a8ecf99a522de94d637d62c58f29361541dcbb53d49f4e3a03c2702c76. 2016-01-04 through 2024-12-31. Two halves of 1,123 split between July 1 and 2, 2020. 108 contiguous monthly intervals, 324 requests total.
3. **Window PASS.** The extra check departs from the expected file list but only narrows permission. The frozen builder emits one fixed-width UTC Z pair via K.iso and a URL-encoded parameter dictionary. Lexical order equals chronological order there. All valid intervals fit the independent inclusive bounds. Missing, reversed or out-of-window dates trip before count, SEND or transport. This conclusion is specific to the frozen builder, not arbitrary caller-supplied timestamp formats.
4. **Seal and pilot PASS.** Final instant 2025-01-01T04:59:00Z is 23:59 New York on December 31, 2024. A later generated interval is blocked even with an extended LAST_DATE. I5 rejects out-of-interval timestamps and only regular minutes of listed sessions enter the table. No pilot input path. The 2026 time-zone self-check is local arithmetic. Prior counts-only exposure finding stands.
5. **Ceiling PASS.** Synthetic completion on 324 succeeds. Extra pagination, including partial pages, cannot dispatch 325. Incomplete acquisition gives A3 NO CONCLUSION, no retry or fallback. A blocked request is not a sent deviation.
6. **Preservation PASS.** Unchanged scan, statistics, benchmarks, costs and decision logic. Carry forward C findings on pagination, integrity, single-use consumption and custody. E4 binds the authorized summary to code and log, checks stored pages and rechecks integrity. Known deviations override A3 and success as A4 VOID. Preflight refusals remain distinct from consumed runs.
7. **Version isolation PASS within the documented operating procedure.** Both versions reject the other's E3 and E4 records. Shared stage locks prevent a second start in the same run folder. C still passes clean-folder E3 preflight with a C-bound record. Records are local assertions, not signatures. D cannot revoke a separate C copy or enforce locks across fresh folders. C remains prohibited. Remove any rehearsal copy per the Windows procedure, preserve existing run evidence and use only the pinned D launcher. No C authorization may be issued.

## Independent offline reproduction

Existing Linux CPython 3.12.16, 64-bit, NumPy 2.2.6, tzdata 2026.6. No package installation. Packet commands with -I -B passed. Quick 76/76, C1 29/29, C2 11/11. Differential calendar and six synthetic cases matched, including two 2,246-session cases and the planted reversal reaching B6/C3. Synthetic cross-version preflight 12/12 expected, including the C limitation. Both output logs matched the committed records byte for byte. Manifest rechecked after tests.

Reviewed the recorded 147/147 mutation result without rerunning it. All 147 distinct definitions matched the ordered killed entries and source targets across nine modules. Added cases 101–106 cover both bounds, order, cutoff, request cap and final date. The harness skips the golden digest and counts any nonzero suite exit as detection. This supports regression sensitivity, without proving exhaustive coverage or Windows behavior. Optional full suite not repeated.

No implementation changes, market access, empirical evaluation, pilot bars, sealed data or trading. Existing STOP dispositions preserved. Windows PowerShell 5.1 remains untested here.
