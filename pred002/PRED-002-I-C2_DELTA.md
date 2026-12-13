# PRED-002-I-C2 — 50 attended 15-minute sessions (delta vs `8d47ba7`)

Branch `claude/pred-002-i-c2`, built on `8d47ba7751ccb7d533ab9f982e2c4dd90feea5c1`. New candidate digest: `a9ee8229a7decda916c80af0cc0299cc66f188f7f7d86e8b5542cca96660bce4`.
Offline only: no capture, network, broker access, execution or optimization. PRED-001A STOP and all historical holds are preserved.

## Changes

1. **Campaign.** `N_EVAL` goes from 6 to **50**. Evaluation limits are now **900 s / 500,000 frames / 1 GiB**. Slots 1–25 are training and 26–50 are held out (`k = N_EVAL // 2`, unchanged code).
2. **Schedule binding (session selection).** A new `schedule.json` lists 50 slot windows of at most 1 h, in order, each starting at least 15 min after the previous window ends, and none before 2026-12-13T00:00Z. A new authorization key, `schedule_sha256`, is required for evaluation and null for sizing. Admission requires each evaluation authorization's window to equal its scheduled slot exactly.
3. **Missed slots.** A `missed.json` marker counts as zero rows. It can only be created after the slot's window ends, must match the slot index and schedule hash, and can never coexist with a captured session. Missed slots are never replaced.
4. **Serial dependence across sessions.** Newey–West autocovariances are summed within each session only (`session_blocks`, `nw_tstat(blocks, lag)`). The lag (4), alpha (0.01) and estimator form are unchanged.
5. **Founder-local commands** (new `campaign.py`, included in the digest): `sizing`, `schedule`, `slot`, `missed`, `progress`, `evaluate`. `progress` runs integrity admission on the slots so far and reports counts only (status, stop reason, frames, raw SHA-256, decision/valid/eligible rows, and cumulative eligible rows against 1,500/1,500). It never shows features, returns or model output, and it writes `progress.json` for pushing after each slot.
6. **Sizing trial:** the run itself is unchanged (900 s, purpose `sizing`, still excluded from evaluation). Its gate is retargeted from a 4 h projection to the 15-minute design, and adds a count-only check of **≥ 68 eligible rows**.

## Unchanged

The primary hypothesis; the `nli`, `mom_bp` and `flow` definitions; the 30 s horizon and grid; the baseline and full models; A1, A2 and A3; the 1,500/1,500 minimums; and 70% coverage. `replay.py` and `capture.py` are byte-identical to C1.

## Feasibility (protocol 4b)

A clean synthetic 900 s session gives **27–28 eligible decision times per symbol** (81–84 rows). Over 25 slots that is at most **2,025–2,100 rows per half**, against **1,500 required**. Pooled eligibility must therefore reach **71–74% of the clean maximum**. The design is **feasible but marginal**: at full yield about 6 missed slots per half exhaust the margin, and at 80% yield about 3. Real-data loss is unknown until the sizing trial; the ≥ 68 gate is the check before any schedule is written.

## Tests (executed by Claude; affected suite only)

- `python -m unittest pred002.test_pred002`: **43/43 OK**. New or changed tests cover: schedule rules (count, order, window length, spacing, freeze); slot-window binding; schedule-hash binding; missed slot admitted with zero rows; wrong-index missed marker; missed marker on a captured slot; missed only after the window; slots in order and contiguous; progress reports counts only (checked for absence of feature, return and coefficient fields); NW formula and session grouping; 15-minute startup and end yield at three start offsets; the sizing limits are asserted unchanged. The evaluator tests were moved to 50 slots.
- **Mutation:** 11 C2 mutants were all killed: schedule hash, slot window, missed on a captured slot, NW crossing sessions, schedule count, spacing, slot length, missed before the window ends, slot order, gap detection, missed-marker index. Two of them (NW crossing sessions, missed-marker index) were only killed after the session-grouping and wrong-index tests were added.
- **Not executed:** the unaffected ORC/BB suites; a live connection.

## Founder actions

New sizing authorization against digest `a9ee8229…bce4`, then the sizing trial (if separately authorized), then the gate decision, then the schedule. Nothing is authorized by this delta.
