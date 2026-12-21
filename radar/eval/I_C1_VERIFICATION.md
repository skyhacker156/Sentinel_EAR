# MARKET-RADAR-001-B-I-C1-V — PASS on the seven static delta checks

Candidate 2fc466d6f322545fd4b1eec93bda1519d689f1f2 against a173596 (de9c56a). Claude's summary was visible before review. All five SHA256SUMS.txt entries matched. Evaluator SHA-256 deadae5dd81cc91b499ae3b6e3d6ad52cf0df7409897c481bc7a10ca4f5f1777.

1. PASS — In-window days with 250 valid bars check missing/nonpositive ATR first, then missing BW, BW percentile or ATR percentile before classification.
2. PASS — Only gated OHLC enters the price formulas. Through the cutoff, explicit TR with high minus low on missing prior close and RMA(14) matches the Radar ATR definition. This is formula review, not numerical execution.
3. PASS — Both dates and both warm-up counters are present. A first loaded date later than 2017-01-01 fails integrity. Partial warm-up is reported, not rejected. See below.
4. PASS — chart.is_standard is required alongside the daily timeframe and symbol checks.
5. PASS — Analysis results (rows 10–22) are suppressed unless finalized, integrity OK and class valid. Invalid displays retain coverage diagnostics and constants. External review must verify all 27 rows.
6. PASS — No expected compile failure identified in the requested types, declarations, explicit half-year loop bound, typed na, date formatting or reassignment scopes. Actual compilation remains unchecked.
7. PASS — Git diff of the two hash-verified Pine sources shows only scoped corrections and provenance. Statistical rules, hypotheses and thresholds are unchanged.

## Interpretation for a future separately authorized run

The two previous findings are closed. Carry forward unaffected checks. Coverage is weaker than a guarantee of full prehistory. With a first loaded bar on 2017-01-01 and no gaps, the first 249 days would be ineligible and the status could still say FINAL · ACCEPTABLE. C1 requires warm-up per eligible bar. The delta packet requires reporting lost days, with automatic failure only for a late history start. Record both dates and both counters independently for each symbol. If prehistory losses occur, disclose the shortened eligible period and do not claim complete start coverage. Never retry to improve coverage after seeing results.

The source cannot prove screenshot completeness. Read all 27 rows across both columns and the console. A missing or clipped result is not evidence of a complete table. Use the C1 hash above and C1_DELTA_PACKET.md for this freeze. VERIFICATION_PACKET.md still identifies the previous candidate.

No compilation, TradingView session, data access or execution. A3 remains static only. HFX-001 STOP preserved. Activation NONE.
