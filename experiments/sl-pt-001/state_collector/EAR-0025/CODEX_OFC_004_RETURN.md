# OFC-004 independent D2 reconstruction

**READY FOR FOUNDER D2 ADOPTION. Activation NONE.** D2 requires written founder adoption. D15 and D13 remain unauthorized.

## Reviewed evidence

- Founder evidence commit: `79af3baadb4e81ec6a735f1d347ee2d1058fd030`.
- Implementation: `1f157ece60dc231979ee00f596b97c7dc17f2cc7`, tree `283626bfb2f04bbd3648a37afb39dcaf36adf388`.
- Exact published bytes verified against the manifest: 2/2, covering the Tier 2 JSON and unsigned D2 draft.
- Python standard library only. Rebuilt the 21-field policy from pinned defaults, disclosed verified equity and BTC/USD asset metadata using exact decimal arithmetic. Compared each rebuilt field with the export and the draft, then SHA-256 hashed the compact sorted UTF-8 JSON map of string values. No Sentinel code was imported.

**Reconstructed digest:** `e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b`. It matches the proposal and unsigned D2 record.

| Check | Independent result |
| --- | --- |
| R20 Option B | $15 = min($15, 3% of $3,000) |
| R7 / R8 / R12 | $150 / $300 / $2,700 |
| BTC/USD minimum | 0.000016760 BTC |
| Quantity / price increments | 0.000000001 BTC / $0.000000001 |
| Smallest exitable BUY on the frozen grid at the modeled 0.25% fee | 0.000016803 BTC |
| Modeled post-fee holding / grid-rounded sellable amount | 0.0000167609925 / 0.000016760 BTC |
| One quantity tick smaller | 0.000016759 BTC sellable, below minimum |
| R7/R8 at D11 | Conditionally verified against the exported $1.01 reservation. It is below R7. Given the pinned rounded-up fee-inclusive formula, notional is at most $1.007482 and therefore below R8. The exact ask was withheld, so the $1.01 itself was not independently recomputed. |

The D11 verdict, 14 passing checks, private receipt, original private manifest verification, account equity, and no open orders are founder-reported observations carried in the evidence. The export does not establish exact flatness or actual fees. There was no broker contact, credential handling or execution.

## Unsigned decision and risk

The draft matches the reconstructed policy and pin, scopes adoption to the first governed BTC/USD paper round trip, and preserves separate D15 and D13 releases. Enter the independent digest and this return's commit in its verification placeholders before signing.

The frozen grid-rounded sellable quantity equals the frozen venue minimum exactly. Any higher applicable exit minimum can therefore invalidate the modeled sellability. A higher entry minimum or a changed venue notional test can also cause rejection. The venue's actual minimum at execution and fee posting remain unverified. A same-UTC-day run and the pinned report freshness limit constrain elapsed time but do not prevent an intraday change. Before a later D13 release, any current minimum check requires its own authorized read-only scope. If a fresh D11 changes the policy digest, repeat reconstruction and written D2 adoption. Preserve any refused or unresolved outcome under the existing reconciliation procedure.

The disposition covers adoption of the frozen policy only. The source report's 24-hour limit is 2026-12-03T04:01:31Z and its operational eligibility is subject to the founder's stricter same-UTC-day condition. No claim of profitability is supported.
