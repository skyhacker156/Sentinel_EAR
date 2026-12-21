# MARKET-RADAR-001-B-E — Independent results-verification packet (Codex)

Blind-first: evidence files and spec only. No re-run unless the founder separately authorizes one.
PASS / FAIL / CANNOT CHECK, one line each, to `codex/market-radar-001-b-e-v`.

1. Does every value in `MR001B_E_RESULTS.md` (both columns) match the screenshots in `btc/` and `eth/`?
   Do any cells remain illegible in all captures?
2. Do both title cells read "FINAL · ACCEPTABLE", with Integrity "OK" and symbol, TF and candles correct?
3. Recompute each 90% CI from mean, SD, B and t crit. Does it match?
4. Classification rule (C1 §5 as amended): are INCONCLUSIVE and LOW-N correct for each symbol, given
   events, unmatched share, B and CI?
5. Replication (C2-6): is "NOT ASSESSED" correct when BTC is INCONCLUSIVE?
6. Accounting: does classified = resolved + excluded hold, and matched + unmatched = resolved, for both?
7. Is the ETH "no prehistory = 26" consistent with a first loaded bar of 2016-05-23 and a first eligible bar
   of 2017-01-27?
8. Does the results text make no economic, trading or selector claim, and no "no effect" claim from
   non-rejection?
