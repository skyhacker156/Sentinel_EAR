SL-K-0002 · DRAFT · TRX-001-MINI-009 persistence transfer of a frozen observer
Grade: E2 (systematic, limited). Not independently reviewed. Author disclosure: Claude implemented MINI-009 and wrote its assessment; Codex executed it.

CLAIM. In the synthetic TRX generator, a pipeline whose RH observer was fitted at persistence P120 loses its observer benefit at other persistences, and at P480 the frozen observer is worse than the equally frozen baseline. All four preregistered predictions SUPPORTED in 3/3 seeds; source pattern CONFIRMED.

CONDITIONS. Persistences P60, P120 (source), P240, P480; fold 0 test; 3 paired seeds with common random numbers (one world family, not three independent samples); 12 worlds, 19,800 test pairs each; paired stationary day-block bootstrap, 95% intervals. Units: MAE minutes.

PRESPECIFIED (verdicts @28c7313; seeds 1/2/3)
• P480 frozen harm 0.220/0.183/0.230 (lowest LB 0.156)
• P480 loss of observer benefit 0.438/0.358/0.439 (lowest LB 0.273)
• P60 decline vs P120 0.073/0.059/0.085; P240 decline 0.102/0.118/0.134 (descriptive, unadjusted)
• Source B at P120 +0.032/+0.030/+0.043 (lowest LB 0.008) with raw Spearman −0.168/−0.147/−0.184: the raw signal was inverted while the fitted observer helped
• Frozen B: P60 −0.029 to −0.042; P240 −0.070 to −0.091; P480 −0.183 to −0.230

PRACTICAL. All 12 B intervals lie inside ±0.5 min, so PRACTICAL EQUIVALENCE. The margin was inherited from BOS delay, is ~10% of baseline MAE and 2–3× the largest effect: the label does not mean "shown not to matter" and supports no safety inference.

EXPLORATORY (review @86180df3, read from stored artefacts, no new fit). ρ(RH, u) on test rows ≈ +0.01, −0.17, +0.08, +0.38 at P60, P120, P240, P480; RH SD moves only +5–8% at P480. Favours concept shift over covariate shift as a plausible, not demonstrated, mechanism. P60 harm with ρ ≈ 0 shows a non-sign component.

SCOPE. Synthetic only; one generator, fold 0, three paired seeds; within-world bootstrap only (no world-to-world variation). Precursor to MINI-010 (SOURCE-WEAK, preserved) and MINI-011 (SIGN-MISMATCH DOMINANT; SL-K-0001 E2). Series CLOSED. HFX-001 STOP; Activation NONE.

GRADE. Prespecified rule, frozen code, independent pinned execution, all controls passed, intervals clear of 0 → E2. Not E3: same team and generator, no independent replication. No downgrade: margin weakness affects only the practical label and is disclosed.

PROVENANCE. Executed candidate a36005b2 after independent candidate verification (3c2c5224); one serial run, 575.3 s of 1,200 s; results 28c7313 (2026-12-15 21:36 −0500). Python 3.12.16, numpy 2.3.5, scipy 1.17.0, HiGHS 1.8.0, 1 thread.

SOURCES @28c7313: trx001_mini009_e/{README.md, VERDICTS.md, environment.json, run/aggregate.json}; trx001_mini009/PLAN.md. Assessment: trx001_mini009_r/REVIEW_TRX-001-MINI-009-R.md @86180df3.

MISSING. Independent review of this record; candidate verification 3c2c5224 not re-read here.
NEXT CANDIDATE. HFX-001 economic STOP (Ripeness 90215c84; verifier cc4d75d7).
