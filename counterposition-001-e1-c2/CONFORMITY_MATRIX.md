# MARKET-COUNTERPOSITION-001-E1-C2 | Protocol-to-code conformity matrix

Version C `ed4205912b1648d210592dfec0148f30b6018beb`. `3_PROTOCOL.md` = **P**, `4_DATA_REQUIREMENTS.md` = **R**,
`5_STOPPING_CRITERIA.md` = **S**. Tests are in `tests/test_quick.py` unless marked *full*
(`tests/test_full.py`) *C1* (`tests/test_c1.py`) or *C2* (`tests/test_c2.py`).

## Data, calendar and clock

| Rule | Code | Test |
|---|---|---|
| P1 SPY, SIP, raw, 1Min, 2016-01-04 to 2026-11-30 | `cp_const`; `cp_acquire.Guard` refuses anything else | `Pins`, `test_guard_refuses_wrong_shape` |
| P1 Early closes excluded by an explicit list; 𝒮 pinned (2,721 dates) | `data/CALENDAR.json`, `data/SESSIONS.txt`, `cp_calendar.load_sessions` | `test_universe`, `test_altered_list_is_rejected` |
| P1 UTC bar start to New York by IANA; m = 0 to 389 | `cp_calendar.Clock` on pinned `tzdata` | `test_clock_across_dst`, `test_i6…` (09:29 and 16:00) |
| P1 Nothing filled; usable = at most 7 missing and a bar at m ≥ 385 | `cp_core.usable` | `test_usable_session`; *full* 54 against 55 bad sessions |

## Event scan and returns

| Rule | Code | Test |
|---|---|---|
| P2 k from 30 to 374; prior 30 bars; strict breakout | `cp_core.scan_session` | `test_first_and_last…`, `test_range_uses…`, `test_equality…` |
| P2 Missing k−30..k skips one minute; missing k+1..k+15 is EXCLUDED; both kinds of event stride 16 | same | `test_missing…`, `test_stride…` |
| P2 F strict; a close at the level holds | `cp_core.measure` | `test_failure_flag_boundary` |
| P2 Date-then-k order | `cp_core.scan_all` | `test_scan_matches_second_implementation`; *full* |
| P3 A, B, B6, C, H, I₀, I₁, MAE | `cp_core.measure`, `cp_report.compute` | `test_hand_computed`, `test_all_statistics…` |

## Statistics

| Rule | Code | Test |
|---|---|---|
| P4.1 `math.fsum`, 64-bit, event order | `cp_stats.fsum`, `mean` | `test_undefined_rules`, `test_golden_report` |
| P4.1 Session-clustered SE; contrast keeps shared-session covariance | `clustered_se`, `mean_test`, `contrast_test` | `test_hand_computed_cluster_se`, `test_all_statistics…` (exact fractions) |
| P4.1 10,000 draws, PCG64, seed 20261224, int64, column i = failure i | `random_control`, in blocks of 100 rows | `test_random_control_reproduces_frozen_array` |
| P4.1 Percentile h = (n−1)p, linear; rank strictly below | `percentile` (h split in integers) | `test_percentile` |
| P4.1 Halves of 𝒮, odd middle session first | `halves` | `test_halves_put_odd_middle_first` |
| P4.1 Trim (\|𝒢\|+99)//100 sessions; earlier date first on ties; again for each κ | `trimmed` | `test_trim_count_and_ties` |
| P4.1 Net = C − κ at 0.6, 1.0, 2.0 | `cp_report.compute` | `test_all_statistics…`, `test_b6_cost_labels` |
| P4.3 Undefined is never a number and cannot be compared; nonfinite inputs and results are undefined | `Undefined`, `finite`, `cp_report.finite_only` | `test_undefined_rules`; *C1* `DegenerateStatistics` |
| P4.3 One contributing session: SE invalid | `clustered_se`, `contrast_test` | *C1* `test_three_failures…`, `test_contrast_clusters` |
| P5 Full report, whatever the label | `cp_report.compute`, `assemble` | `EventPipelines` |

## Decisions

| Rule | Code | Test |
|---|---|---|
| S A4 over A1, A2, A3, then B, then C | `cp_decide.decide` | `test_precedence` |
| S B1 to B6 with V rows, in order | `scientific` | `test_every_threshold…`; `test_all_state_combinations` (46,656 states against a separate table); `EventPipelines` |
| S C0 to C3 and "stress not evaluable" | `cost` | `test_cost_rows` |
| S A1 and A5 deadlines | `design_deadline_met`, `a5_partial` | `test_deadlines` |
| S No matching row means a defective evaluator, VOID | `cp_main.run_evaluate` | `test_code_changed_or_defect_is_void` |

## Acquisition, custody and execution

| Rule | Code | Test |
|---|---|---|
| R I1 to I7, separate from missing minutes and B1 | `cp_integrity.check` | `Integrity`; `test_complete_run_then_evaluation` (integrity passes, B1 decides) |
| R 393 ceiling; request 394 never sent | `Guard` | `test_request_394…`, `test_complete_run…` (exactly 393) |
| R No retry: a repeated interval and token is refused before sending | `Guard.sent` | *C1* `RepeatedTokens` |
| R I2 valid structure: strict JSON | `strict_json` | *C1* `StrictJson` |
| R Any 403 ends it, first request included | `Guard`, `probe.fetch_paged` | `test_strict_403_stop` (requests 1, 2, 200, 393) |
| R Thin wrapper on the verified probe; redirects refused; bars only | `vendor/probe.py`, byte-identical to `61b10d1d` | `Pins`; `vendor/test_probe.py` |
| R Keys founder-local, hidden prompt, cleared | launcher; `cp_main.credentials` | `test_credentials`, `test_no_secret…`, `launcher_check.sh` |
| R Only sanitized aggregates leave | `cp_report.dumps` against `data/OUTPUT_SCHEMA.json` | `test_schema_blocks_anything_else` |
| One acquisition, one evaluation | `cp_main.consume` (create-if-absent lock), `preflight` | `Gates`, `test_crash_and_interrupt…` |
| Code must match its verified hash, before and after E3 and after E4 | launcher; `cp_main.code_identity`, `same_code` | `test_code_identity`, `launcher_check.sh`; *C1* `CodeBinding` |
| A3 for a failed acquisition, A4 for a known deviation | `cp_main.run_acquire` | *C1* `CodeBinding` |
| Summary read once; its authenticated bytes are parsed, validated and carried into the evaluation | `cp_main.authorized_summary`, `preflight`, `run_evaluate` | *C2* `Substitution`, `Summary` |
| Log and pages checked at the gate and again when read; integrity must equal the authorized result | `read_log`, `pages_match`, `run_evaluate` | *C1* `LogCustody`; *C2* `Substitution` |

## Readings I had to choose

Version C does not spell these out. None changes a threshold. E2 and C1-V accepted readings 1 to 14, with
qualifications on 7, 8 and 13. **Reading 7 is revised and reading 15 is new. Please challenge both.**

| # | Point | Reading |
|---|---|---|
| 1 | Monthly interval edges | Whole New York days, 00:00 to 23:59, both ends inclusive |
| 2 | I₁'s exit and sign | c[k+15] and −d, as in the 001-A planning code |
| 3 | MAE sign | Reported as a size, never negative, as in 001-A |
| 4 | "Per arm" for D | D has no single sample. Its percentile and C's rank are reported |
| 5 | "Valid structure" (I2) | Fields t, o, h, l, c, v in every bar; strict JSON in UTF-8; no repeated key |
| 6 | I5 to I7 when I1 or I2 fails | NOT_EVALUATED. The result is A3 either way |
| 7 | A stored page altered after download | **Revised in C2.** At the E4 gate: refused, nothing spent. After the gate: VOID, because the authorized summary says the original pages passed |
| 8 | Interrupted run | Acquisition: A3. Evaluation: VOID. Neither can restart |
| 9 | A1 | Shown as NO_EXECUTION, because Version C gives A1 a disposition but no outcome class |
| 10 | Zero returns | Neither a win nor a loss. They count in the accuracy denominator |
| 11 | A number such as `1e999` | Valid syntax, but it decodes to infinity, so it is rejected with NaN and Infinity |
| 12 | Contributing sessions for the contrast | Undefined when each group sits inside one session, because the SE is then zero by construction. Otherwise the frozen formula stands |
| 13 | Request log not matching at the E4 gate | Refused with nothing spent. The program cannot judge intent; the founder rules on A4. A mismatch found after the gate is VOID. C2 implements this in full |
| 14 | Mean or t of C nonfinite although its SE is valid | Version C has no row for it, so the evaluator is defective: VOID, as in E1 |
| 15 | Only the summary on disk replaced after the gate | Not an input any more. The authorized log and pages are evaluated under the authorized record |

## Rows that valid prices cannot reach

**B4-V, C0 and "stress not evaluable" need a nonfinite result after B1 has already passed.** I found no way to produce one from valid
prices. They are tested on direct inputs only. Every other B and C row is reached from computed statistics.
