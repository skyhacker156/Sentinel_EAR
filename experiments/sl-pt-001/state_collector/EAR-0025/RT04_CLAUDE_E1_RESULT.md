# RT04 E1 result (founder-run, offline)

2026-12-06. Activation NONE. Source: founder-pasted output of `rt04_extract.py` (SHA-256 `5558b5b3...`). Claude rechecked the
arithmetic; the private files themselves were not inspected. **E1: PASS. RT04 remains UNRESOLVED, certified=no.**

- RT04 closure `8453cfd96b132ea11dcaa47ccc7f8fdc917cf51d6359537ba02b83a446a77b39`, journal hash chain and anchors: OK. 35 records in the attempt, none after its end.
- RT03 predecessor `82c23a83c7da76e25e65f10da839c6c802de063991ae7e645199c48a97d53ce1` matches the RT04 marker (seq 221).

| Item | Value |
|---|---|
| Opening ledger | $3,000, 0 BTC |
| BUY | 0.000220568 BTC, limit 46177.17705, FULL, filled at 46169.75 (TERMINAL seq 240) |
| Gross cost | $10.183569418 |
| **Ledger cash at RECONCILE seq 251** | **$2,989.816430582** = 3000 - 10.183569418, exact |
| **Ledger BTC at RECONCILE seq 251** | **0.000220568** |
| Reservations / halt / unresolved orders | 0 / none / none |
| Reconciliation failures | L-2 only: cash, BTC, shortfall rule. No L-1, L-3 or open-order failure |
| EXIT proposals refused / EXIT intents | 11 / 0, all for the same three reasons |
| Broker cash and BTC at seq 251; signed deltas | **UNKNOWN** (not recorded) |
| Fee | **UNKNOWN** |

- The order filled in full, so the conditional bounds in `RT04_CLAUDE_RECONCILIATION.md` section 2 hold; the exact values above replace them.
- Closure fields `venue_reported_net_btc` 0.000220568 and `unattributed_shortfall` 0 are computed from the journal.
  They are **not** broker readings; the broker BTC differed.
- The recorded quote (bid 46145.7, about 23:06:43Z) is from near entry, not a closing price.
- Eleven identical refusals make a momentary stale read less likely. They do not establish the cause.

Next: founder decision on FD-RECON-1 (GET-only, new checkpoint). No correction pin; RT04-X not authorized.
