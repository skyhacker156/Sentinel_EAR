# SENTINEL-ORDERFLOW-003 | Primary paper trade, recorded before the outcome

**BTCUSD, GREEN at 21:35:07 ET, 27 December 2026 (02:35:07 UTC).** Chosen automatically by PLAN.md, seconds after the hunt opened at 21:35:01.

- **Signal: selling absorption.** Coinbase, 3 minutes: $867k bought, $2,046k sold, imbalance -0.40. Price -1.7 bp, and last trade more than 5 bp above the window low. Buying confirmation was not present (last 60 s: -0.51, -1.9 bp).
- **Execution:** Binance.US, bid 48,651.47, average price to buy $3,000 **48,655.63**, round-trip cost 5.7 bp.

| Version | Target | Shared stop | Deadline | Chance |
|---|---|---|---|---|
| T15 | 48,728.61 | 48,533.99 | 21:50:07 ET | 52% ORANGE |
| T25 | 48,777.27 | 48,533.99 | 21:50:07 ET | 38% RED |
| T40 | 48,850.25 | 48,533.99 | 21:50:07 ET | 20% RED |

At last sight (21:35:08) the bid was within 2 bp of entry and nothing had been hit.
Also at the trigger: ETH RED (buying exhaustion), XRP YELLOW (heavy selling, price still falling). The hunt continues for shadows only.
Trading activation NONE.
