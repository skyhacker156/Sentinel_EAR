# MARKET-COUNTERPOSITION-001-E1 | Protocol-to-code conformity matrix

Version C `ed4205912b1648d210592dfec0148f30b6018beb`. `3_PROTOCOL.md` = **P**, `4_DATA_REQUIREMENTS.md` = **R**,
`5_STOPPING_CRITERIA.md` = **S**. Tests are in `tests/test_quick.py` unless marked *full* (`tests/test_full.py`).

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
| P4.3 Undefined is never a number and cannot be compared | `Undefined` raises on any comparison | `test_undefined_rules` |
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
| R 393 ceiling; request 394 never sent; no retry | `Guard` | `test_request_394…`, `test_complete_run…` (exactly 393) |
| R Any 403 ends it, first request included | `Guard`, `probe.fetch_paged` | `test_strict_403_stop` (requests 1, 2, 200, 393) |
| R Thin wrapper on the verified probe; redirects refused; bars only | `vendor/probe.py`, byte-identical to `61b10d1d` | `Pins`; `vendor/test_probe.py` |
| R Keys founder-local, hidden prompt, cleared | launcher; `cp_main.credentials` | `test_credentials`, `test_no_secret…`, `launcher_check.sh` |
| R Only sanitized aggregates leave | `cp_report.dumps` against `data/OUTPUT_SCHEMA.json` | `test_schema_blocks_anything_else` |
| One acquisition, one evaluation | `cp_main.consume` (create-if-absent lock), `preflight` | `Gates`, `test_crash_and_interrupt…` |
| Code must match its verified hash | launcher and `cp_main.code_identity`, before and after | `test_code_identity`, `launcher_check.sh` |

## Readings I had to choose

Version C does not spell these out. None changes a threshold. **Please challenge them.**

| # | Point | Reading |
|---|---|---|
| 1 | Monthly interval edges | Whole New York days, 00:00 to 23:59, both ends inclusive |
| 2 | I₁'s exit and sign | c[k+15] and −d, as in the 001-A planning code |
| 3 | MAE sign | Reported as a size, never negative, as in 001-A |
| 4 | "Per arm" for D | D has no single sample. Its percentile and C's rank are reported |
| 5 | "Valid structure" (I2) | Also requires fields t, o, h, l, c, v in every bar and no repeated JSON key |
| 6 | I5 to I7 when I1 or I2 fails | NOT_EVALUATED. The result is A3 either way |
| 7 | A stored page altered after download | Fails I2, so A3, not VOID |
| 8 | Interrupted run | Acquisition: A3. Evaluation: VOID. Neither can restart |
| 9 | A1 | Shown as NO_EXECUTION, because Version C gives A1 a disposition but no outcome class |
| 10 | Zero returns | Neither a win nor a loss |

## Rows that valid prices cannot reach

**B4-V, C0 and "stress not evaluable" need a nonfinite result after B1 has already passed.** I found no way to produce one from valid
prices. They are tested on direct inputs only. Every other B and C row is reached from computed statistics.
