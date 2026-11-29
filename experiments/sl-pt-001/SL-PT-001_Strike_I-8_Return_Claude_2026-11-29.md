# SL-PT-001 Strike I-8 Return: Bounded Evidence Closure

**From:** Claude  **To:** Founder  **CC:** GPT
**Baseline:** EAR-0015 (tree `132e9128`; GPT reviewed `4bea81d`)  **Patch:** EAR-0016
**Network, credentials, orders, push and expenditure:** none. Built and tested offline.

## 1. I8-G11 first: the mutation evidence was invalid

GPT was right. The mutation runner copied `harness/` into a scratch folder but left out `tests_i/results/`. Two economics tests read a stored sample from that folder, so **the unmodified scratch copy failed with errors=2**. Any mutation therefore "failed", and every one was counted as detected.

| Report | Baseline | Validity |
|---|---|---|
| Strike I-2, I-3 and I-4 (12, 28 and 44 detected) | clean (no baseline-error signature) | stands |
| Strike I-5 onward: 61/61, I-7 74/74, EAR-0014 87/87 | **contaminated** | **withdrawn** |

**Corrections:**
- **Runner:** it now runs an **unmodified scratch-copy control first**, with the same command, working directory and environment as every mutation. It aborts if the control has any failure.
- **Detection rule:** a mutation counts as detected only if a **named test that passed in the control fails**. The detecting tests are recorded on every line.
- **The two economics tests:** they now build their scan from the fixture with the current code, rather than reading a stored sample, which could also hide defects in the code under test. Every test module now also runs on its own.
- **Invalid mutants:** a mutant that does not compile is reported `INVALID_MUTANT` and counts as a campaign failure. A test-module import failure (`_FailedTest`) is never counted as detection. This rule was added after the first corrected run showed one detection, "I6-G01 truncated wait", that came only from a mutant left uncompilable by a truncated pattern. That pattern is fixed.

**Corrected result for EAR-0014 as shipped:** 85/87 against a clean control of 243 tests. Two mutations were never actually detected:

1. **I2-G06 "completed without exit"** in the Mode A milestone. If a position became flat without any Sentinel exit fill (for example, closed manually at the venue), nothing prevented ROUND_TRIP_COMPLETED. The code was correct, but no test protected it. It was genuinely detected in Strike I-3, and the coverage was lost when the milestone was tightened in I-4. **New test added; the mutation is now detected.**
2. **I7 "change attributed across a gap"**: my mutation was equivalent to the original code, so it changed nothing observable. **It is replaced with a non-equivalent mutation, which is now detected.**

**EAR-0016 result:** see §5. It is a single full campaign on both Pythons, run against a clean control.

## 2. Corrections

| ID | Change | Falsifiers (`test_i8_closure.py`, 17 tests, unless noted) |
|---|---|---|
| **I8-G01/G02** | In a snapshot that is not rankable, valid instruments record economic state and setup as `NOT_EVALUATED`. Economic summaries record `failing: null` and `gates_evaluated: false`. Economic and setup transitions are counted only between evaluated states. The display shows "gates not evaluated" and "not comparable". | Unrankable slot: every valid instrument is NOT_EVALUATED, failures are null and the display has no "failing: spread 0". No economic or setup transition appears into or out of an unrankable slot. |
| **I8-G05** | Deadlines and cooldowns are enforced on **monotonic** time. Wall time is mapped onto it once, when a deadline or an HTTP wall time is received. A slot with a clock discontinuity is recorded; no transition is attributed into it, and persistence runs are censored across it. | A forward wall jump of 600 s neither expires a 120 s cooldown nor ends a 30 s deadline. An 8 s suspend within the lateness tolerance: the slot runs and is flagged, its transitions are None and it is not comparable, and the AVAX run splits, censored on both sides. |
| **I8-G06** | Retry-After is parsed as delay-seconds **or an HTTP-date**; an unusable value falls back to backoff. The final backoff after an incomplete response is kept as a cooldown for the next call. The cooldown loop is bounded, so a sleeper that returns early never shortens it. | An HTTP-date 90 s ahead is held across calls with a cooldown of at least 88 s. An HTTP-date 10 s ahead is honoured. "soon" falls back to 2 s backoff. After three incomplete responses, the next call waits at least 8 s. |
| **I8-G07** | When a qualified instrument becomes invalid in a rankable snapshot, the record says `QUALIFICATION_UNOBSERVED`, not `QUALIFICATION_LOST`, and the run is censored. A new run after an unobserved slot starts censored. | SOL is invalid at slot 2: UNOBSERVED and not LOST, end censored, next run start-censored. |
| **I8-G08** | The precision guard applies to the **reference actually used**. Every outcome carries `reference_provenance`: RAW_CLOSE, LEGACY_6DP or DEADLINE_BAR_CLOSE. Fresh deadline-bar closes are never classified as legacy. A zero or negative reference gives `REFERENCE_INVALID`, without crashing. | Legacy record with PEPE at 3e-6: the comparison outcomes are OBSERVED with DEADLINE_BAR_CLOSE, the scan-time outcome is REFERENCE_PRECISION_INSUFFICIENT, and a zero reference is REFERENCE_INVALID. A current record is RAW_CLOSE / DEADLINE_BAR_CLOSE. |
| **I8-G09** | Pre-flight adds a required check, **"BTC/USD 1-min bars complete and valid"**, because complete pagination is not complete bars. A second required check, **"execution-readiness evidence present"**, covers account state, account binding available, policy digest and minimum exitable size; fresh quote age is reported. **The account id is never recorded, not even hashed.** | One BTC bar missing: the pagination check passes, the bars check fails, verdict PREFLIGHT_FAIL. Full fixture: PASS, and the fake account id does not appear in the report. With no id: readiness fails. |
| **I8-G10** | The session records `acquired_slots`, `artifact_committed_slots` and `uncommitted_slots`. An interrupted write removes its temporary file. | Interrupt during slot 2's data write: no partial file, acquired [0, 1], committed [0], uncommitted [1], and every manifest line verifies. Interrupt during slot 2's manifest write: no partial file, committed [0], and the complete files are listed by the final manifest. |
| **I8-G03** | Descriptive `vol_concentration` per instrument: largest single-return share of variance, top-3 share, that return, its bar time and its volume. Labelled `DESCRIPTIVE - NO AUTHORITY`; nothing reads it. | A spike gives max share above 0.4 and top-3 share above 0.9, with the bar located. Scores, ranks and reasons are identical with the field disabled, and it is not in WEIGHTS. |
| **I8-G04** | `SL-PT-001_I8-G04_Final_Quote_Refresh_Evaluation_PROPOSED_2026-11-29.txt`: one unconditional final batched quote refresh, predeclared evaluation and adoption rule. **Not implemented.** FEED_LIMITATION is documented as an operational attribution, not proof of provider malfunction. | — |
| **§6 outcomes** | The outcome report adds `status_summary`, giving reference provenance and every non-observed status for both records. The CLI prints them, with the hypothetical cost assumption. | A current record gives RAW_CLOSE at scan time and DEADLINE_BAR_CLOSE from the deadline. |

**TRUMP: the historical cause remains UNCONFIRMED.** The recorded scans do not contain the bars, and nothing has been fetched to recover them. Future scans record the concentration fields.

**The defective I7-D01 transitions** in session `observe_2026-11-29T053544Z_481725` stay as recorded and are superseded. They must not be used as research inputs.

## 3. Unchanged

Thresholds, weights, setups, indicators and execution safeguards are unchanged, and there was no scanner redesign. No historical artifact was modified. Ripeness and Market Interpretation Mapping remain hypothesis-only.

## 4. Operational track (D11, D2, D15; D13 separate)

The pre-flight now lists **15 checks**. All 14 required ones must PASS; the quote-age check may report INFO. A PASS now also shows that the following were present:
- account state;
- account binding;
- policy digest;
- minimum exitable size;
- complete BTC bars.

Execution closure (Stage 9) is unchanged. The commands are in the Founder steps.

## 5. Standing

| | |
|---|---|
| New suite | **263/263** on Python 3.12.3 and 3.13.18 |
| Frozen suite | **214/214**; frozen listing verifies; frozen paths untouched |
| Mutations | **103/103 detected on Python 3.12 and 3.13** against a clean control of 263 tests; every detection names its tests; no invalid mutants or import-failure detections. 16 new for I-8, 7 re-targeted, 1 equivalent mutation replaced. EAR-0014 as shipped, re-measured: 85/87 (`mutation_EAR0014_CORRECTED_control_py3.12.txt`). |

## 6. Remaining limits

- **Absolute request termination:** a socket blocked inside one operation is bounded by its timeout, not by the slot. An overdue snapshot is rejected.
- **Windows monotonic clock:** whether it advances during system sleep is platform-dependent. Wall time still detects missed slots.
- **Manifest gap:** a hard kill between a file's swap and the manifest's swap leaves that file unlisted. `uncommitted_slots` records it.
- **TRUMP:** the historical volatility cause remains unconfirmed.
