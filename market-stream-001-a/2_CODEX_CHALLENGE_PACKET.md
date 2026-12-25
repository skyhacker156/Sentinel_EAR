# MARKET-STREAM-001-A | Minimal methodological challenge packet for Codex

**Low priority. After the Version D design check, on founder dispatch.** One documentary pass. No market data, capture, returns, pilot or sealed data.
Files: `1_ASSESSMENT.md` §3, §6, §7 and `3_order_vs_amount_check.py`.

1. **Identity.** Confirm: entropy rate = H(mix) − I(next; current), with matching marginals. Does filling empty rows with a uniform distribution, as arXiv
   2512.15720 does, change the conclusion that entropy moves without any order?
2. **Source.** In that paper, verify the absence of controls for past volatility, time of day and overlapping windows. **If controls exist, S1 loses its main
   motivation.**
3. **Shuffle validity.** Under what null is within-minute shuffling of whole one-second records exact? Name one ordinary market feature that would still
   produce a false positive.
4. **Bounce.** Can bid-ask bounce be separated from "order" using trades alone? If not, should S1 stop?
5. **Baseline.** Name one missing aggregate variable that would plausibly absorb the effect.
6. **Gate.** Is "stop if over 90% explained" defensible as an outcome-free first test?

**Return:** CONFIRMED, REFUTED or UNRESOLVED per item, one reason each; then **RETAIN HOLD / STOP S1**. Activation NONE.

## Added with the quiet-regime supplement (file 5)

7. **Quiet restriction.** Is S1-Q anything more than S1 with a condition added? Can the real-versus-shuffled comparison fail to remove the volatility confound
   shown in `6_quiet_regime_check.py`? If so, state how.
