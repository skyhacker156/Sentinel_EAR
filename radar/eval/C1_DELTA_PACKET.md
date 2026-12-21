# MARKET-RADAR-001-B-I-C1 — Delta verification packet (Codex, static)

Candidate: `radar/eval/mr001b_evaluator.pine`, SHA-256 `deadae5dd81cc91b499ae3b6e3d6ad52cf0df7409897c481bc7a10ca4f5f1777`. Base: `a173596` (HOLD 10/12, `de9c56a`).
The 10 PASS findings carry forward. Check only these items, statically; **do not add the script to a chart**.
PASS / FAIL / CANNOT CHECK, one line each, to `codex/market-radar-001-b-i-c1-v`.

1. Eligibility order: inside the date window and after the warm-up gate, a missing or nonpositive ATR is
   counted first (`cNonPos`), then undefined BW, BW% or ATR% (`cUndef`). Classification needs all four
   series defined?
2. Cut-off: OHLC enters calculations only through the gated `pO/pH/pL/pC` (na after 2026-11-30). ATR is
   computed as `ta.rma(trTrue, 14)`, with no implicit-price `ta.atr`. Only `time` (control metadata)
   is used afterwards. Is the result identical to `ta.atr` on bars ≤ the cut-off, so the Radar's
   definition is preserved?
3. Coverage:
   - first loaded bar and first eligible bar are recorded;
   - window bars short of warm-up are split into unavailable prehistory (`cPreHist`) and invalid-data
     resets (`cWarmInv`);
   - integrity fails if no history exists at the study start.
4. Is `chart.is_standard` required, with a "non-standard-candles" integrity failure otherwise?
5. Acceptance needs FINAL, integrity OK and a non-INVALID classification. Otherwise are all numeric result
   cells shown as "SUPPRESSED" and the classification as INVALID RUN?
6. Pine v6 static review: types, declarations, `int(NQ / 2)`, na typing, `str.format_time`, scope
   of reassigned `var` globals. Any construct you expect to fail compilation?
7. Is anything outside items 1–6 changed? Check with
   `git diff a173596 -- radar/eval/mr001b_evaluator.pine`.

Residual limitation, unchanged: the source is **not compiled** (A3 excludes chart installation). The
"OHLC series exist for every bar" point: the built-in series are defined by the platform, but no value
after the cut-off enters any computation.
