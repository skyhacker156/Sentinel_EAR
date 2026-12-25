# MARKET-COUNTERPOSITION-001-E2-C2-V | Independent custody verification

**PASS for implementation conformity.** The C1 custody blocker is closed. No new material defect found in the requested delta. No execution authority.

Candidate 682bc4b17c46a7968530b82c29240b43174fe6ba
C1 c95e3eaa99462e516a76718ffe9d50456f94002f
Prior HOLD bbd48f9096c79ac042e86c8b963f5bad3897425c
Version C ed4205912b1648d210592dfec0148f30b6018beb

## Integrity and scope

41/41 manifest and 24/24 frozen entries matched. Launcher SHA-256, embedded manifest pin and isolated Python identity matched the dispatch. Prior C1 report hash matched bea3d0f2436f57423fa6fc096c248ab8469d9e286ff8244af2617a363cb95504. The ledger accurately describes the production delta, including the new launcher test and changed E4 dispositions. The test harness and mutation list also changed. No mutation, calendar or full-size scientific rerun. Carry forward unaffected E2 and E2-C1 findings.

## Eight packet answers

1. **PASS.** Each E4 invocation opens the summary once. authorized_summary hashes the binary buffer against the authorization digest, then strictly parses that buffer and validates schema, terminal status, integrity PASS, code and custody. The launcher's separate read-only preflight cannot substitute for the actual invocation's check.
2. **PASS.** preflight returns the validated object. The expected log digest stays in memory. Both log reads hash the bytes they parse. The gate hashes each requested page. After consumption, read_page verifies the buffer it decodes against the authenticated log. The regenerated integrity record must match the authorized one before the resulting in-memory table reaches evaluation.
3. **PASS.** Independent offline replay used a temporary synthetic acquisition A with one bar per session, one page per month. B changed close values and used either two pages per month or one. A's authorization stayed fixed. Hooked the strict decoder immediately after hashing, the return of real preflight, and completion of real lock creation. No candidate files edited.

| Replacement | 131 to 262 requests | 131 to 131 requests |
|---|---|---|
| Summary, log and pages before summary parsing | Refused, no E4 lock | Refused, no E4 lock |
| Same files after gate return | A4 VOID | A4 VOID |
| Same files after lock creation | A4 VOID | A4 VOID |

4. **PASS.** Separate log-only and page-only substitutions before preflight were refused. After locking each gave exit 11, A4 CUSTODY_BROKEN. No rejected or void substitution reached the scientific evaluator. Timing follows detection. A swap after the last gate check can spend E4 even if made just before lock creation.
5. **PASS.** In disposable fixtures, restored original inputs and removed the synthetic report while retaining the lock. Every spent case still refused a second attempt. Local locks assume intact run state.
6. **PASS, revised reading 7.** E3 acquisition-integrity failure remains A3 absent an overriding deviation. At E4 the acquisition already passed. A later mismatch breaks continuity with those approved inputs. Refusal before consumption and A4 after consumption are consistent with Version C's deviation override. Record any known deviation even if refused. No replacement acquisition or automatic retry.
7. **PASS, reading 15.** Replacing only the on-disk summary after the gate and an unchanged control both reached the expected sparse-data B1 with original custody. The substituted summary was never used. A known deliberate deviation still requires external A4 adjudication.
8. **PASS.** Core scan, statistics, decisions, acquisition guard, calendar, sessions, package pins and vendor matched C1 byte for byte. Version-only constant and schema changes, report validation extraction and custody edits leave scientific formulas unchanged. Independent 12-case replay passed. Candidate C2 tests 11/11 and C1 tests 29/29 passed on Linux CPython 3.12. Prior corrections stand.

## Operational prerequisites and trust boundary

Before E3 verify Windows PowerShell 5.1 and pinned Windows packages locally, launcher hash, offline SelfTest and preflight. Obtain founder ENG-001-A adjudication preserving the seal and a separate explicit E3 dispatch. Check the actual cited approvals manually. Authorization fields validate form only.

Before separately authorized E4, preserve the E3 summary and request-log SHA-256 values outside the mutable run directory under independent custody. Compare both to that record and bind the exact summary digest in the founder authorization. The local authorization is the trust anchor. Replacing it and the entire chain before verification can defeat local checks. External storage alone cannot enforce comparison. The checks establish which bytes were used, not whether unused disk copies ever changed.

No market requests, E0 repeat, historical acquisition or evaluation, holdout access, trades, spending or implementation changes. ENG-001-A sealed. HFX-001 STOP preserved. Activation NONE. STOP after publication.
