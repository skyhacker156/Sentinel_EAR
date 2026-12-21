# MARKET-RADAR-001-B-I — Independent static verification packet (Codex)

Blind-first: the frozen source and the specification only (C1 `66a55e9`, C2 `6444eba`, clarifications
`07ef366`). **Do not run** the evaluator on a chart. PASS / FAIL / CANNOT CHECK, one line each, to
`codex/market-radar-001-b-i-v`.

Artifact: `radar/eval/mr001b_evaluator.pine`, SHA-256 `a6b07e8f665eec143e0012a8fcb7e9f942aeb1e940fa9cc8263fcb8a1d0383b5`.

1. Hash matches the manifest?
2. Do the BW, BW-percentile and ATR formulas equal the Radar's (`7ad72d3`), with all parameters frozen
   constants and no inputs?
3. Invalid vs zero-range (C2-1): does the gap/OHLC test match the spec, with zero-range bars kept?
4. Eligibility: start/last-event dates, 250 consecutive valid bars, non-na checks, nonpositive ATR made
   ineligible at t and counted?
5. Event = first bar with BW% ≤ 20 after a bar > 20; baseline = BW% > 20; no window reservations?
6. Frozen at t: are cell (quarter×quintile) and A_t = 5·ATR14(t) stored at t and never revised (C2-2)?
7. Resolution: only at bar_index t+5; window validity from bars t+1..t+5; S = Σ TR; Y = ln(max(S/A_t, 0.01))
   including small positive ratios; floored count reported (C2-3/4/5)?
8. Any read of data after 2026-11-30? Does finalisation happen on the cut-off bar, or on the first later bar
   using no data from it?
9. Quarter blocks: usable cell = ≥1 event and ≥10 baseline; D_q event-weighted; unmatched counted;
   unweighted mean, sample SD, t(0.95, B−1) table correct?
10. Precedence exactly: INVALID (integrity) → events < 50 → unmatched > 20% → B < 20 → POSITIVE →
    NEGATIVE → NO MATERIAL EFFECT (CI within ±0.10) → INCONCLUSIVE; LOW-N for 50–87?
11. Is every undefined table cell shown as "N/A"? Does a non-final run display INVALID RUN?
12. No strategy, alert, request.security, order or webhook call?

**Known limitation to assess:** the script was **not compiled**. Compiling needs "Add to chart", which A3
excludes. A pasted copy showed no editor error markers, which is weak evidence only. A compile error at run
time would make the run INVALID.
