# MARKET-COUNTERPOSITION-001-E2-C1-V | Independent delta review

**HOLD for implementation conformity. One remaining material custody defect.** E3 closed. No change to Version C requested.

Candidate c95e3eaa99462e516a76718ffe9d50456f94002f
Previous E2 31c41e2175c55453596e26f5930b70ccdd1d78e0
Version C ed4205912b1648d210592dfec0148f30b6018beb

## Blocking reproduction | E4 can evaluate a different acquisition

cp_main.py preflight hashes INTEGRITY_SUMMARY.json at 127, reopens it at 129, then run_evaluate discards the verified context and reads custody from another open at 219–220. The log read at 224 is bound to that last digest. It can differ from the digest in the authorized summary.

Independent offline fixture, two temporary directories, same synthetic code identity and one synthetic regular bar per required session. A used one page per month (131 calls), B two (262), with different volume. Both passed synthetic integrity. E4 authorization in A named only A's summary. A test wrapper let the real preflight finish, then simulated concurrent file replacement before returning to the unchanged evaluator. Replacing pages and log alone caused a fresh preflight to refuse as expected. Replacing the summary as well before run_evaluate reopened it left the E4 authorization untouched and its pinned SHA-256 unequal to the summary on disk. The real evaluator consumed E4, returned rc 0 and B1 COVERAGE, and its report counted **262 requests**. A second fixture with identical counts also reached B1. No real stage or historical data was used.

This requires coordinated replacement during a narrow window. It does not show an ordinary static mismatch passing the gate. It defeats the stated after-gate protection and can spend the one evaluation on unapproved inputs. A B1 decision instead of refusal or VOID is material regardless of sample quality.

**Correction:** read the summary once as bytes, verify the authorized digest on those bytes and parse those same bytes. Carry the validated custody record from that check into evaluation. Never source the expected log hash from an unverified reopen. Keep the digest check on the actual log bytes parsed. Regress both summary-read boundaries, including same-count replacement. Refuse before consumption or issue A4 after consumption for detected substitution. No repeat of a consumed stage.

## Packet answers

1. **PASS.** Independent dummy transport saw exactly 2, 3 and 4 distinct calls for token sequences T,T and T,U,T and T,U,V,U respectively. All ended DUPLICATE_REQUEST / A3 before duplicate dispatch. Same token across 131 months passed with 262 calls. Ceiling and strict 403 protections preserved.
2. **PASS.** Injected bare NaN, Infinity, -Infinity and 1e999 on the second response with continuation. Each stopped there, INVALID_PAGE / A3, E4 refused. Both receive and stored-page paths use strict_json. Stored-page checks passed in the targeted suite.
3. **PASS.** Replayed E2's three failures with entry 3 and exits 4, 5, 11 in one session. SE now SINGLE_CLUSTER, t undefined. Entry 1e-310 with exit 3 left mean, accuracy and conditional win/loss means undefined. Direct nonfinite arms also passed. Both groups individually confined to single clusters gave undefined contrast SE.
4. **PASS for E3.** Pre-lock identity mismatch refused with zero calls and no lock. Post-run mismatch over successful integrity or a first-call 403 gave A4 / exit 11. Ordinary acquisition failure gave A3 / 10. Both blocked E4. As before, hard termination can leave a spent lock without a final record.
5. **FAIL overall.** Independently matched the raw log SHA-256. Missing or changed log at the gate is refused. The original E2 substitution is closed. The additional summary replacement above breaks the chain.
6. **PASS.** 38/38 manifest and 23/23 frozen entries matched. Reviewed production diff against verified E1 02ae6e1b63be9e77c0a5afcc423c5fbbc8b57a4b. Ledger accurately describes edits, with the custody guarantee qualified above. Core, calendar, date list, calendar data, package pins and vendor unchanged. Only version changed in constants. Launcher hash and embedded pin matched. Replayed independent 43-session seed 723 fixture on both versions, 388 events, 137 failures, 48 exclusions. Identical sorted results JSON digest 431df26d7f2d5f9b1c6d6b86e46a7c2fccbea8c605e36d1b2feec746ef9a8205. Independent calculations still matched. Linux CPython 3.12.16, NumPy 2.2.6, tzdata 2026.6. Identity passed and 29/29 C1 tests passed. Unaffected E2 findings carried forward. No mutation, calendar or full-size suite rerun.
7. **Readings 11–14.** Accept 11, rejecting floating overflow as unrepresentable. Accept 12, each group confined separately implies zero theoretical contrast variance under the specified formula. Accept 13 as a rule, implementation incomplete as above. Accept 14, uncovered inconsistent primary inputs trigger evaluator VOID via the outer exception path.

**Holding-arm concentration** is a disclosed inferential limitation under §§4.1–4.3. With C values 1,3 in separate sessions and H values 4,6 together in a third, H residuals cancel. Contrast −3, SE sqrt(0.5), t −4.24264 reproduced. H's own t is undefined. B3-V requires a defined contrast with valid SE and nonempty H, without a separate H cluster minimum. A finite contrast cannot establish adequate sampling of H. Keep the frozen arithmetic and floor. No new gate. No other material delta defect found in this bounded review.

## Operational prerequisites separate from conformity

After correction, refreeze and obtain targeted independent PASS. Verify the launcher, pinned Windows wheels, offline SelfTest and preflight on founder-local Windows PowerShell 5.1, untested here. Obtain explicit founder ENG-001-A adjudication preserving the seal and separate E3 authorization. Verify real dispatch and commit references manually. Record summary and log digests independently before any separately authorized E4.

No implementation edits, market requests, E0 repeat, historical acquisition or evaluation, holdout access, trading or expenditure. ENG-001-A sealed. HFX-001 STOP preserved. Activation NONE.
