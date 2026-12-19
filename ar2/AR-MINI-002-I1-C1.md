# AR-MINI-002-I1-C1 — Implementation corrections (Claude)

Base candidate `936256cb9a98174783ed46b74070b589f0e935d8`; frozen protocol `566e725d6bf4c3f8d4e3b4b3c8b74f95f090988c`, SHA-256 `5397c223b87e8bbec2d9e76ae093aabd85f5b3d905a7fda1174268c1ade49431` (re-verified).
Fixture testing only. No calibration, no experimental seeds, no confirmation execution, no acquisition. `armini/` and AR-MINI-001-E1 unchanged. Activation NONE.
Scientific definitions, thresholds, decision precedence, baselines, generators, bootstrap seeds and sample sizes are unchanged.

## 1. N1-30 validator (finding 1)
`n1_check` now requires, for every one of the required rows: the exact checkpoint set {6,10,12,15,18,20,30}; exactly arms {B, C, D} at each checkpoint (missing or extra arm fails); ids 0–19 for each arm; test value present and identical to B's (gain exactly 0). Failure detail lists group, checkpoint and cause (first 50). Regression fixtures: D removed at one checkpoint (the reproduced defect), missing checkpoint, extra arm, wrong ids, 1e-12 gain, missing test value, short row count.

## 2. Section 6 diagnostics (finding 2)
Per family (F1–F5, N1-30, N2-30; H1 in the transfer file), per checkpoint, per arm B/C/D:
retention-boundary tie share; final-choice tie share (equal top v_50 inside the retained set) plus A's final-tie share; score SD and distinct scores (B's key is v_t); distinct V, S, P, D; clipped values inside the prefix and after the cutoff (values at 0 or 1, which in these generators arise only from clipping); FE share; mean gain vs B.
Threshold flags: `TIE_SENSITIVE` pooled (share of all confirmation groups > 5% for any arm at t=10/20) and by family; `SMALL_CHANGE_MARGIN`; C10 and D20 FE gate results; N1/N2 status. Family-level estimates of Δ_C, G_C10, G_C20, G_D20. H1: Δ_C, FE gate (marked reported separately), full diagnostics.
Scoring is now done once per arm and checkpoint; diagnostics reuse those scores.

## 3. Section 8 accounting (finding 3)
`timing` block (perf_counter and process_time, call counts) in the CAL seal, confirmation and H1 files: `score_<arm>_t<t>` timed around scoring alone for B, C, D (and each calibration weight D1…D15) at every checkpoint; `generate_<family>`; `evaluate_total` and `evaluation_bookkeeping_excl_scoring`; `bootstrap`; `calibration_total`.

## 4. Seed-label conformity
Protocol §2 seeds are `{P}|{family}|{g}` with families `N1-30` and `N2-30`. The I1 candidate used `N1_30`/`N2_30`, which would have derived different control seeds. Corrected to the hyphenated labels. `generate` now refuses, before any seed is derived, a prefix outside {AR2DEV, AR2CONF, AR2HOLD, AR2CTRL, AR2FIX}, a family not assigned to that prefix (DEV/CONF: F1–F5; HOLD: H1; CTRL: N1-30, N2-30), and g outside 1…n (DEV 100, others 200). Fixture tests now use the literal prefix `AR2FIX` only (I1 used `AR2FIX-*` variants).

## Regression results
33/33 pass (Python 3.13.18, numpy 2.5.3); 21 carried forward, 12 new. Real marker folder not created. Full-size fixture timing (AR2FIX): CAL ≈ 6 s, confirmation ≈ 9 s, H1 ≈ 1 s; outputs serialize.

Founder procedure is unchanged (see `AR-MINI-002-I1.md`); launcher hashes updated. Any I1 artefacts must not be used: the code SHA in a seal binds to this corrected `ar2.py`.
