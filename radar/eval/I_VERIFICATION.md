# MARKET-RADAR-001-B-I-V — HOLD before execution

Static review of a173596d2641fda7095e077d5064f7b80added00 against C1 66a55e9, C2 6444eba, clarifications 07ef366 and A3 3585821. Claude's summary was visible before review. No chart, compilation, market data, evaluator execution or outcome inspection.

1. PASS — All four manifest entries match. Pine SHA-256 a6b07e8f665eec143e0012a8fcb7e9f942aeb1e940fa9cc8263fcb8a1d0383b5.
2. PASS — L10–29,41–45 match Radar 7ad72d3 BW20, percentile 200 and ATR14 defaults. No inputs.
3. PASS — L49–51 implement OHLC validity and gap checks and retain valid flat days.
4. FAIL — L114–116 omit the explicit nonmissing bbw requirement. Missing ATR never reaches cNonPos, and percentile guards can suppress that diagnostic. Dates and 250-bar streak match.
5. PASS — L118–120 use first crossing and all noncompressed controls without reservations.
6. PASS — L121–130 freeze UTC quarter, quintile, group, index and denominator at t.
7. PASS — L46,52–53,85–112 resolve at index t+5 using the five subsequent bars, validate windows, floor the ratio and count floors by group. A late index invalidates the run.
8. FAIL — L41–53 evaluate OHLC globally beyond 2026-11-30. L79 gates accumulation only. L133–151 finalize on the cutoff or flag its absence. No path found from later prices into the frozen estimates.
9. PASS — L152–181 implement eligible cells, event weighting within quarter, unmatched counts, equal block weights and sample SD. All 42 t values match independent SciPy t.ppf(0.95, df) at four decimals.
10. PASS — L219–237 order the specified branches and LOW-N correctly for detected errors. Diagnostic coverage is separate.
11. PASS — L240–269 use N/A for undefined statistics and INVALID RUN before finalization. FINAL alone does not certify validity.
12. PASS — No strategy, order, alert, security request or webhook calls.

## Targeted closure before a new freeze

- Check missing/nonpositive ATR after date and warm-up gates, before percentile checks. Require all four defined series for admission.
- Prevent post-cutoff OHLC access in all derived series, including implicit OHLC inside ATR. Keep causal history through the cutoff and use only control metadata afterward. Pine global scope runs on each executed bar (https://www.tradingview.com/pine-script-docs/language/execution-model/).
- Coverage risk at L207–218: a chart starting in 2020 and ending at the cutoff could pass integrity while silently losing 2017–2019. Record first loaded date and verify start coverage including the 249 prior daily bars needed at study start. Distinguish unavailable prehistory from observed invalid bars. Require standard daily candles, since symbol and timeframe alone do not exclude transformed OHLC.
- For invalid or unfinished states suppress numerical results and retain diagnostic status only. L247 currently permits FINAL alongside INVALID RUN. Require FINAL, integrity OK, non-invalid class and a complete table in instructions. No salvage.

Compile status unknown. No independent compiler result is implied. Preserve unaffected checks, HFX-001 STOP and activation NONE.
