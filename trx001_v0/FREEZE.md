# TRX-001 | Founder adoption and targeted C2 verification

**PASS for freeze.** Adopt the sole authoritative [TRX-001-B-FC.md](../trx001_b_fc/TRX-001-B-FC.md) at b56c5ed84338a1cd3bd8327dab0f73e3002fecc4. SHA-256 verified e013af2e6b36da4952f7a31c685841f18d94d20d1a7ce715487a8b7c71afa4d7. This commit records the founder's adoption and Codex concurrence. It supersedes the earlier design HOLD at a5de525828d3cd855252f509714e26472ccdf544.

* §§2–4 specify flight number, unique keys, zones, schedule order and ties. Ratify the scheduled inbound arrival local date shared with the outbound schedule, including when actual gate-in crosses midnight. Excluding Jan 1, Mar 10, Nov 3 and Dec 31 leaves 362 dates. This is a calendar guard, not a guarantee against arbitrarily delayed events.
* §§5–6,11–12 isolate target-free metadata, both masked streams and eligibility checks. D includes the target once for R in 0…59. PHX is covered by perturbation and sensitivity tests. The audit has a finite ±1440-minute schedule scope. The six-class partition stands.
* §§8–9 specify empty pool fallback, identical interactions for M3x and M4x, sparse LP, predictor order, scaling, deterministic bootstrap draw order and the corrected power interpretation. §13 SV12(b) type-7 quantiles independently yielded [0,1], [0,1,2], [0,1,2,3,4] for the three adopted fixtures. The former equal split interpolated a third knot at the median.
* Ratify 120-minute backlog, 120-minute decay and no TMI. Point-in-time reconstruction remains unverified. Any benefit is incremental to a summary excluding traffic-management status and could reflect omitted TMI.

Only §13.1 V0 authorized. Dedicated PCG64 seed 987431620, reserved exclusively for this single benchmark world, replayed for the required repeat. Exclude it from every evaluation and future experiment. No V1, historical access, acquisition or financial activity. HFX-001 STOP. Activation NONE.
