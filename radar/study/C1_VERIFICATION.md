# MARKET-RADAR-001-B-C1-V — HOLD implementation

Documentary delta review of 66a55e922090f853bbd496331de3a60787a32fa9 against 20c44a8. Claude's summary was visible before review. Both SHA-256 values recomputed and matched C1.sha256.

1. PASS — Ordered primary classes avoid accepting H0 by non-rejection. A CI of [0.01, 0.05] is POSITIVE by precedence and also within the equivalence margin. Direction alone says nothing about materiality.
2. PASS — Quarterly contrasts carry within-quarter overlap and shared controls into block dispersion. Windows can straddle quarters. The stated approximate SE omits cross-quarter covariance and targets equally weighted valid quarters.
3. PASS — About 69 independent units is a one-sided normal approximation only. No power guarantee survives.
4. FAIL — Reservations are gone and group labels are deterministic, but §3(d) excludes a day when any future bar has zero range. A valid flat day can therefore remove an observation using the outcome path itself.
5. PASS — The requested event, matching, block and LOW-N rules are ordered. Separately, §5 makes evaluator errors INVALID while §7 allows runtime failure to trigger descriptive output. Resolve that conflict before use.
6. PASS — 250 consecutive valid days and nonmissing inputs cover the stated rolling histories for ordinary valid OHLC data.
7. PASS — The endpoint is log cumulative five-day TR divided inside the log by five times ATR14(t). Correct “ratio is computed at t” to “freeze denominator at t, resolve Y at t+5.”
8. PASS — Dates, gap and maturity rules, BTC primary and ETH daily replication are specified. The 1h test is removed. Replication labels still omit directional versus equivalent pairs and invalid runs.

## Minimal closure

Freeze event/control labels at t. Separate missing or invalid OHLC from valid flat days. Include valid zero-range days in TR, account separately for incomplete windows in both groups, and predeclare what happens if the five-day numerator is zero or ATR is nonpositive. Never silently drop a valid zero outcome. Score only at t+5. Complete replication labels and resolve the fallback precedence before freezing. A runtime abort cannot be assumed to yield a table. Carry forward unaffected findings.

A2 design only. No browser, implementation, data access or study execution. HFX-001 STOP preserved. Activation NONE.
