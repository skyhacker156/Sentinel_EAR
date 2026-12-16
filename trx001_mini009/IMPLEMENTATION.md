# TRX-001-MINI-009-I-C1 | Implementation candidate with targeted corrections (not executed on experimental seeds)

2026-12-15 · Claude · founder-direct "SUBUTAI — TRX-001-MINI-009-I". Synthetic control fixtures only. **MINI-009 experimental seeds (k = 1, 2, 3) were not built or consumed.** No optimization, no historical acquisition, no financial activity. HFX-001 STOP preserved. Activation NONE.

**Corrects:** candidate `76a6bb902f7aa50de614a70aa69b94782e5eb2fc` after Codex verification `8277fb4813eafcbedfde68a4cdc0c4e4f2ff5453` (HOLD: B1–B3). Scientific definitions, experimental seeds, scoring rules and resource limits (1,200 / 1,080 / 1,170 s, 3.2 GB, one thread, 108 fits) are unchanged.

**Design:** `PLAN.md` @ `51c8c48e1ad769687d00de15226289dd0782c463`. **Independent design verification:** `20e9ba1a378c46bcb09dec778d72de2104da2ca9`. **Inherited code (pinned by SHA-256 at run time):** `trx001_mini008/mini008.py` = `72e15914fa2d082202ce5c6db6775997336a2fc14ed08043f9c45c5305a3c002`.

## Files

| File | Role |
|---|---|
| `mini009.py` | Implementation: frozen fit/apply, transfer scoring, controls, statistics, gated supervisor/child/aggregate |
| `test_mini009.py` | 54 tests (53 run by default, 1 opt-in historical replay) on fixture worlds and dummy workers |
| `requirements-lock.txt` | Pinned environment: numpy 2.3.5, scipy 1.17.0 (HiGHS 1.8.0), psutil 7.2.2, CPython 3.13.x |
| `SHA256SUMS` | Checksums of the files above and of the pinned inputs |

## C1 corrections (delta from 76a6bb9)

| Finding | Change | Regression tests |
|---|---|---|
| **B1** frozen drift accepted: expected digest was derived from the bytes being checked | The supervisor captures the P120 digest **once**, from the successful source record (`_anchor_of`), writes `anchors.json`, and passes it as `--anchor` to each destination child. `process_world` refuses a destination without an anchor, rejects a frozen file whose SHA-256 differs from the anchor **before any destination work**, scores with the anchor as the expected hash, and records `anchor_sha256` and `frozen_digest_verified`. Both clean scorers receive the anchor via a mandatory `--expect` (CLI refuses without it); `leakage_challenge` records `digest_equal`. P120 also checks its file reads back to its digest. | `C1B1Anchor` (changed valid coefficient rejected through the real destination path; unchanged positive control passes; no-anchor refusal; both clean scorers reject tampered bytes and a wrong anchor; CLI requires `--expect`) |
| **B2** partial or corrupted evidence received verdicts | `aggregate` now runs `verify_evidence` first: all 12 records and error arrays must exist; checksum of each `errs_*.npz` must equal the record; identity fields, key hashes (record vs arrays), lengths, finiteness, pinned environment (packages **and** Python), the supervisor anchor (source digest, destination `frozen_digest_verified`), identity control, fidelity (P120, P480), leakage challenge with `digest_equal` and the anchor (P480), P120 frozen = matched, and cross-world keys and ordered days. Any problem gives `status: HOLD`, decisions `WITHHELD`, partial analyses only under `partial_seed_results_NOT_FOR_VERDICTS`. The supervisor reports COMPLETE only if every child succeeded **and** `aggregate.json` says COMPLETE. | `C1B2Evidence` (the Codex reproduction; missing record; altered array checksum; NaN with a consistent checksum; length; each failed control flag; anchor mismatch or missing; unverified destination digest; swapped world; pin enforcement) |
| **B3** cutoff covered only the immediate child; aggregation unbounded | `supervise()` starts every child and the aggregator in their **own session** and kills the whole process group at 1,170 s (clean scorers and any other descendants included) and sweeps stragglers after a normal exit. Aggregation runs as a bounded subprocess under the same 1,170 s cutoff and is not started after it; the final 30 s only persist `summary.json`. The wall-clock cutoff is also exported as `MINI009_DEADLINE`, and `leakage_challenge` refuses to start (or times out) past it. No new child starts at or after 1,080 s. | `C1B3Deadlines` (scaled limits 9/4/6 s with dummy workers: hung child and grandchild killed; straggler swept; slow aggregator killed; no aggregation after cutoff and HOLD persisted inside the budget; child deadline; anchor captured once and passed; aggregate HOLD prevents COMPLETE; deadline honoured by the clean scorer launch) |
| **Python runtime** (`require_pins` omitted Python) | **Intended runtime: CPython 3.12.16**, the locked MINI-008 runtime and the one Codex verified on. `PY_PIN = '3.12.16'`; `require_pins` (used by `child`, `run` and `verify_evidence`) now compares Python as well as numpy, scipy, HiGHS and psutil. `requirements-lock.txt` states it. | `test_require_pins_checks_python`, `test_environment_pins_enforced_in_evidence` |

**Python runtime evidence and limit.** Only CPython 3.12.3 and 3.13.18 were available here, not 3.12.16. With the pinned packages, the same fixture produced an identical frozen-artefact SHA-256 and identical SBA_H and RH15@nat prediction hashes on both (`9e912225...148d`; `258d9c4b...3d3a`; `73bcdcf8...29d2`). This supports cross-runtime determinism but does not substitute for running on 3.12.16; a pre-execution check on 3.12.16 (Codex's environment) is still needed. The default suite was run here on 3.12.3.

## How the frozen design is implemented

| Plan item | Implementation | Test |
|---|---|---|
| Inherit MINI-008 generator, solver, cross-fitting, RH | The generator block, `design()`/`fit_predict()`, stage-1 loop and RH closure are **extracted as text** from the SHA-pinned `mini008.py` and executed (reference path and generator); `derived`, `u_path`, `label` are imported from it. The native path re-implements fit/apply and is checked bytewise against the extracted original. | `Inheritance`, `Controls.test_refactor_fidelity_to_mini008_code` |
| Fresh seeds k=1,2,3 `TRX-001-MINI-009\|world\|P\|{k}`, literal P shared, seed isolation | `exp_seed`, `check_seed_isolation` (distinct from each other, from MINI-008 seeds and from every fixture seed). `exp_world` raises unless the supervisor sets `MINI009_EXPERIMENT=1`. | `test_seed_isolation`, `test_experimental_seeds_cannot_be_consumed_here` |
| R1 fit_transform / apply split, serialised frozen bytes | `fit_transform` stores means, population SDs, scaling flags, knots, included/skipped masks (exclusions kept as `included:false`), C1 thin rule, missing indicators, categorical levels and references, column order, β (hex floats). `freeze` writes canonical JSON of outer stage-1, SBA_H and RH15@nat plus the P120 training median and RH statistics; solver timings are excluded so bytes are deterministic. Every transfer, **including identity**, hashes and reloads these bytes (`load_frozen`). Unseen category, schema or dtype mismatch, missing feature, non-finite input, hash drift and in-scoring mutation are `Stop`. | `Stops.*` (7 tests) |
| No destination fitting; destination residuals from the frozen outer stage-1; reset per day; g_j ≤ t_i − 1; j ≠ i; τ = 15; natural availability only | `score_frozen` (destination rows are sliced to fold 0 **before** scoring; RH built by the MINI-008 RH text). | `test_identity_control`, fidelity |
| R2(a) leakage challenge, with A1 | See "A1" below. | `Controls.test_leakage_*`, `test_leaky_scorer_would_fail_the_challenge`, `test_shift_touches_only_training_rows` |
| R2(b) refactor fidelity vs pinned MINI-008 `fit_predict`, including inner stage-1 | `fidelity_check` compares all-fold stage-1 predictions (inner folds 1–3 and outer), RH, RH_none, SBA_H and RH15@nat predictions as little-endian float64 bytes. Required for matched P120 and P480 at every k. | `test_refactor_fidelity_to_mini008_code`, `test_native_matched_equals_reference_all_arms_bytes` |
| Identity: native vs transfer at P120 | `identity_check` (predictions and errors, scored from reloaded frozen bytes). | `test_identity_control` |
| Contrast table; one shared bootstrap index draw per k (`TRX-001-MINI-009\|boot\|{k}`), 2,000 replicates, mean block 7 | `contrasts`, `BootDraws` (same algorithm as MINI-008, verified equal to MINI-008's `bootstrap` for an identical label); ordered test-day hash asserted before sampling; `B_minus_B120` uses the same draws. | `test_bootstrap_matches_mini008_algorithm`, `test_shared_draws_*`, `test_cross_world_day_mismatch_is_a_stop` |
| R3 scoring map | `prediction_verdict`, `decisions`: all three lower bounds > 0 gives SUPPORTED, any upper bound < 0 gives NOT SUPPORTED, else MIXED/UNRESOLVED; primary uses −B(P480); matching uses the loss contrast; P60/P240 use B(P120) − B(dest) (descriptive); practical labels need unanimity separately; fewer than three seeds can never be SUPPORTED. | `Statistics.*` |
| N1 inversion centre | Frozen inversion uses the **P120 training median** (stored in the frozen bytes); Spearman uses raw available RH. Matched inversion uses the matched training median (MINI-008 definition), logged separately. | `diagnostics` |
| N3 source gate | CONFIRMED / WEAK / UNCONFIRMED exactly as amended; interpretation is a downstream decision on that label. | `test_source_pattern_gate` |
| N4 descriptive log | Frozen RH linear, spline and RH_none coefficients with exclusions; available-RH mean and population SD for source training, matched training and each destination under frozen stage-1. | `process_world` record |
| N5 order and reload | Per k, P120 is fitted and frozen first (`ORDER`), destination children reload from bytes. Serial worlds, one solver thread, no new world at or after 1,080 s, kill at 1,170 s, HOLD with partial records, no retries. | `test_plan_is_pure_and_constants_are_frozen` |
| N6/N7 | Stated in the aggregate output note; no safety inference from equivalence. Alternative LAD optima are not controlled. | n/a |
| Stop conditions | Mismatched keys (checked against the frozen source **before** any destination work), leakage challenge failure, solver failure or relative objective gap > 1e-9 (C-1 below), mutated fits, non-finite values, missing cells, resource overrun. | `Stops.*` |

### A1 (leakage challenge at the post-construction feature-matrix and label level)

The challenge acts on the finished `World` object (feature matrix, labels, folds), **never on generator inputs**, so it cannot disturb fold-0 features that the generator builds from ±480-minute event windows crossing week boundaries.

1. `shift_training` deterministically perturbs only rows with `fold != 0`: continuous features `C1, H, C1_PHX, H_PHX` ← 1.5·v + 17; count features `R, B, A, D` ← v + 9; labels ← y + 13. Keys, folds, categoricals, times and every fold-0 row are untouched.
2. The world matrix is written to disk and the frozen P120 bytes are scored twice (original, shifted) by a **fresh `python -I` interpreter** (no cache, no shared fit objects). The scorer slices fold 0 first.
3. Required: training-input hash changed, fold-0 input hash unchanged, and byte-identical hashes of the stage-1 outer predictions, SBA_H, RH15@nat and RH predictions.
4. Positive control (isolated diagnostic): training-derived means of `C1`, `H`, `R` really change under the shift, so a leak would be visible.
5. A deliberately leaky scorer (re-derives transforms from destination training rows) is shown to **fail** this test (`test_leaky_scorer_would_fail_the_challenge`).
The plan's caveat stands: this challenge targets leakage but cannot exclude every possible leak.

## Test results (pinned environment: numpy 2.3.5, scipy 1.17.0, HiGHS 1.8.0, psutil 7.2.2, CPython 3.13.18)

- `python -m unittest test_mini009`: **54 tests, 53 run, 1 opt-in skipped, all OK** on CPython 3.12.3 with the pinned packages (about 78 s; the C1 run). The earlier 30-test run (about 50 s) was on 3.13.18. Fixture worlds: 366 days × 32 turns, same generator family (alternating-u impairment through `u_path`), fixture seeds `TRX-001-MINI-009-FIXTURE|fx*`. Native path equals the extracted MINI-008 code byte for byte on fixture P120 and P480.
- Opt-in `MINI009_SLOW=1 ... SlowHistorical` (**run once, OK, 43 s**): rebuilds MINI-008's published P120 k=1 world with the extracted generator and reproduces the published `pair_key_sha256` and the published `pred_sha256` of SBA_H and RH15@nat from the native fit. This uses the **MINI-008** seed (already published), not a MINI-009 seed. It sits outside a strict reading of "fixtures only"; Codex may disregard it or re-run it. It also gives one informal timing observation: a real-scale world (build plus 6 fits) took about 43 s here, which is not a benchmark of the planned 1,200 s run.

## Clarifications and limits (for Codex to accept or reject)

- **C-1** Solver check threshold: relative objective gap ≤ 1e-9 (MINI-008's maximum was 1.7e-15) in addition to `status == 0`. The plan names the check but no number.
- **C-2** Fixtures are an analogue (same impairment mechanism, simplified feature builder), not replicas. `thin` is near-constant (mean 0.97) in fixtures, so C1 curvature is only lightly exercised; the real generator path is covered by the opt-in replay.
- **C-3** `run` refuses unless `--authorize` equals the SHA-256 of `mini009.py`. This is a pin gate, not an authorization to execute; `child` cannot build experimental worlds outside the supervisor.
- **C-4** Any child failure or wall cap sets HOLD and stops the queue (no retries or replacements). Completed worlds are kept; the aggregate runs on what exists and cannot return SUPPORTED without all three seeds.
- **C-5** Not exercised by design: the supervisor loop (timing, kill, memory cap, ledger), `child` on experimental seeds, and any run on MINI-009 seeds. `child` and `aggregate` are exercised on fixtures through a provider hook; the supervisor's own timing logic is exercised with dummy workers at scaled limits, not at 1,200 s.
- **C-6** Byte-identity claims depend on the pinned packages; `require_pins` (now including CPython 3.12.16) is enforced in `child`, `run` and evidence verification. The historical replay was run once on 3.13.18 (before C1) and not re-run.
- **C-7** Paired-seed statistics in tests only check plumbing and algebra; fixture contrast values carry no scientific meaning.

## Next gate

Independent Codex verification of this candidate (suggested: diff `mini009.py` against `PLAN.md`, re-run the fast tests, optionally the historical replay, and inspect the leakage challenge and the verdict map). Then a separate founder authorization for execution with the pinned file hash. This implementation authorizes nothing.
