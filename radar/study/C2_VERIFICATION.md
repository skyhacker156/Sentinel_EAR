# MARKET-RADAR-001-B-C2-V — PASS on eight documentary checks

Reviewed 6444eba6a366affe419ae2974a3801dee45dca61 against 66a55e9 and carried forward unaffected eb3fdbe findings. Claude's summary was visible beforehand. Both C2.sha256 entries independently matched.

1. PASS — Missing or inconsistent OHLC and calendar gaps are distinguished from valid flat days.
2. PASS — Group, quintile, quarter and denominator freeze at t. Only data validity and maturity govern subsequent window completion. C1 matching remains a separate aggregation step.
3. PASS — Flat days contribute true range including any move from the previous close.
4. PASS — Missing or nonpositive ATR precludes entry at t. The log uses max(S/A_t, 0.01), retaining zero outcomes and flooring positive ratios below 0.01 as well. Count all affected observations per group.
5. PASS — The denominator is fixed at t and Y enters once at confirmed t+5.
6. PASS — All inferential BTC/ETH class pairs have labels, including the BTC not-assessed rule. Coverage does not validate the stronger interpretation discussed below.
7. PASS — Mode freezes before use. Invalidity takes priority and no aborted output can be salvaged.
8. PASS — C1 is byte-identical (SHA-256 fe82e82ea99138ac0458816659acc5765338c7f9476f49ea2b94adfac374c83e). No unrelated hypothesis or parameter changed. The ratio floor is new within the requested endpoint correction.

## Constraints for any separately authorized evaluator

- Use the written ratio floor, not a floor on raw S or a zero-only substitution. It changes the endpoint for small positive ratios.
- “Not replicated” denotes different assigned classes only. Withdraw “rules out” from reporting. A 90% interval [0.01, 0.05] is positive by precedence and entirely within the equivalence margin. A second interval [-0.02, 0.06] is equivalent and compatible with the first. Keep the label without inferring incompatibility.
- Interpret completion as processing the final permitted bar (2026-11-30 UTC) then marking completion on that bar. Do not require or read a later observation. Use explicit N/A cells for undefined quantities under insufficient data.

C1 selection HOLD closed. No guarantee of power or interval coverage. No implementation, TradingView access, market data or execution. A2 design only. HFX-001 STOP preserved. Activation NONE.
