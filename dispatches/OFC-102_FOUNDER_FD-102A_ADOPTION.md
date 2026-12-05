# FD-102A — Founder parameter adoption
Founder explicitly stated: "I adopt FD-102A as specified in OFC-102, including all seven proposed P2.1 parameters. Record my founder adoption. Activation NONE."

Chat-relayed founder decision recorded by GPT, not a cryptographic signature.
Normative specification: 97991511451a9bc761a44242e3e2427361efd5e4; Claude review f34d37e7c17162fdb49646291e69c27a2eb2ff2c; GPT reconciliation fda34cda8ec8d1b991d8790d0f81ee59e5b87f0f.

## Adopted engineering parameters
1. Inclusive upper BUY metadata bound Q_hi=0.000050 BTC.
2. Lower predicate strictly positive valid attributable metadata; no arbitrary positive lower rail.
3. Metadata maximum age T_meta=15 seconds from complete valid receipt to wire boundary.
4. Configured metadata total request timeout=4 seconds maximum, clipped to remaining existing authorization budget; effective monotonic deadline is request start plus min(4s, remaining authorization budget); discard late response. No extension of existing deadlines.
5. One quantity-grid increment strict modeled full-fill EXIT margin above Q_hi, not an actual EXIT floor.
6. Inventory-reducing EXIT excursion exception ON: sole manually approved EXIT may proceed outside entry envelope only with fresh valid positive m, actual settled available q>=m, exact instrument/eligibility/increments/account binding, notional floor and all existing safeguards. Record excursion; no automatic resize, re-entry, second EXIT or recovery.
7. Exact reconciled zero inventory with no unresolved state required before new BUY.

Preserve existing 20bp headroom, 1% modeled stress, fee buffer, floors, caps, authorization and freshness gates. Adopted for engineering specification only. No runtime policy adoption or implementation authorization; FD-102B remains separate. P2 remains HOLD; P3 offline. GPT independent latest P3 and standalone verifier execution remain open. No broker connectivity, orders, automatic execution, recovery, or live capital. Activation NONE.
