# SL-PT-001 Strike I-9 Return (Claude, 2026-11-29)

Baseline `11fcb3b` (EAR-0018). Patch EAR-0019. **No network, credentials, orders, push or expenditure.** Thresholds, weights, setups and execution authority are unchanged. No SL-RP-002 material is incorporated.

## 1. Closure status

| Finding | Status | Change | Falsifier (tests_i/test_i9_closure.py) |
|---|---|---|---|
| I9-G01 headers lost on body failure | **CLOSED** | `transport.py`: kept headers captured immediately after `getresponse()`; an INCOMPLETE_RESPONSE now carries them. The fixture supports `read_error`. | 429 + `Retry-After: 120`, then a body timeout: header retained; nothing sent at +60 s (NOT_SENT_WAIT); sent at +121 s. |
| I9-G02 in-flight clock divergence | **CLOSED** | `observe.py`: skew re-measured after acquisition; a divergence over 2 s turns a COMPLETED slot into REJECTED_TEMPORALLY_AMBIGUOUS (not rankable, no instruments, no comparison). `preflight.run_session`: deadline and attempt spacing on monotonic time. | A 10 s wall jump during slot 4's acquisition: slot rejected, no transitions across it, persistence censored on both sides. Wall set back 3600 s, and separately moved forward 3600 s, mid-session: the session neither extends nor shortens; no wait over 60 s. |
| I9-G03 PREFLIGHT_PASS without fresh quote | **CLOSED** | `preflight.run_check`: "quote age <= 15 s" is required; a stale or absent quote adds `fresh_quote` to the missing readiness evidence. All 15 checks are required. | Quote 60 s old: FAIL, required, verdict PREFLIGHT_FAIL, `fresh_quote` missing. The fresh fixture still passes. |
| I9-G04 re-observation counted as emergence | **CLOSED** | `observe.transitions`: ranked after a slot in which the instrument was not VALID becomes QUALIFIED_AFTER_UNOBSERVED. It is reported separately and excluded from `entries_into_qualifying`. | SOL invalid in slot 1, ranked in slot 2: QUALIFIED_AFTER_UNOBSERVED, not QUALIFIED. |
| I9-G05 invalid retrospective retrieval | **CLOSED** | `preflight.retro_volatility`: RETRIEVAL_INVALID on INVALID completeness, conflicts or invalid bars; NOT_REPRODUCED if the terminal bar differs from the scan's; output keeps `terminal_bar_utc` and the 60-entry `return_sequence`. | Out-of-window bar refused; terminal-bar mismatch on a complete retrieval gives NOT_REPRODUCED; terminal bar and sequence retained (test_i8r_volatility.py, 9 tests). |
| I9-G06 mutation specificity | **DOCUMENTED, open** | See §3. | — |
| I9-G07 hard-kill recovery | **DOCUMENTED, open** | See §3. | — |

## 2. Tests

- tests_i: **279 OK** on Python 3.12.3 and 3.13 (271 at the baseline, plus 7 I-9 falsifiers and 1 terminal-bar test).
- Frozen suite (`harness/tests`): 214 OK on both. No frozen path modified.
- Mutation: clean-control campaign on a frozen snapshot, 115 mutants (107 earlier, plus 8 for I-9). **114/115 detected on both Pythons**, against a clean control of 279 tests.
  - The first campaign found 3 survivors. Two were weak I-9 tests and were strengthened: run_session with a wall setback and with a forward jump, both at 50 attempts; and a terminal-bar mismatch on a complete retrieval. Each was confirmed to fail on its mutant.
  - The remaining survivor, "I8R window filter removed", is **equivalent after I9-G05**. Completeness marks any out-of-interval bar INVALID, and the new refusal fires before the filter is reached. The filter stays as defence in depth, and the mutant stays in the record as a miss.
- Transcripts: `tests_i/results/mutation_strikeI9_py3.1{2,3}.txt`, `sandbox_strikeI9_*`.

## 3. Limitations (kept open, not repaired)

- **I9-G06.** DETECTED means a clean control passed, the mutant compiled, and at least one *named* test newly failed. It does not show that the failing test was *written for* that defect. Some mutants are caught by broader tests. The verdict is "the suite notices", not "the specific falsifier is sufficient".
- **I9-G07.** Per-slot artifacts are written atomically (tmp file, then `os.replace`) and appended after each slot. A SIGKILL or power loss therefore leaves only complete files for committed slots. It can also leave a stray `.tmp` (no `finally` runs), and it never produces `observation_session_report.json`. There is no resume: an interrupted session is evidence of an interrupted session and must be re-run, not reconstructed.
- **I9-G02 granularity.** The skew is sampled before and after each acquisition. A jump that reverses itself within one acquisition is not detected. The run uses a 2 s threshold.
- **GPT's analysis** (633 common-deadline outcomes, 17 positive, 4 positive in rankable slots, all LINK at 15 min; TRUMP 0 of 12): accepted as correlated discovery observations. There is no threshold change and no claim of predictive superiority.

## 4. Remaining operational blockers

1. Is EAR-0018 on the remote? It was not verified after the last push, so the combined EAR-0018+0019 patch is supplied.
2. D11 live read-only pre-flight: not yet run with I-9 freshness enforcement.
3. Second ten-minute observation: not yet run on EAR-0019.
4. TRUMP retrospective decomposition (rv30 about 385): not yet run.
5. D2 (adopt the digest) depends on the D11 numbers. D15 follows D2. D13 is **not** authorised by this dispatch.
