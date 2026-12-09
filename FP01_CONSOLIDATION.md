# FP-01 consolidation: what RT04's round trip cost

Claude, 2026-12-08 (ET). Hub `e918539dce153ac016081d4666b13447b359b690`. Screenshots and existing records only. Activation NONE, Track A HOLD.

## Conclusion

**The paper account charges fees, and both match the listed 25 bp taker rate at the precision shown.** The $0.03 cash discrepancy is most likely double counting: the dashboard's SELL amount appears to have the fee already taken out, and the later fee row records it again.

**But the pre-set CONFIRMED test is not met.** Taken literally, the result is the catch-all, **CONFLICT: founder decides**. The cause is the dashboard's rounding, not contrary evidence (section 4).

RT04 stays certified=no. HFX-001 STOP is unchanged. No change to Bedrock or MVA is needed for fees.

## 1. Evidence

Package SHA-256 `b1edb52156b29bd9bb88739be8fba06a2f0d1ec737a5b341ada607371ff980f2`: **matches**. All four screenshots match the included manifest. The package stays private.

| File | SHA-256 |
|---|---|
| `01_portfolio.webp` | `0b569187d1503de86570772effe06f71469f7858a27ef96a06aa8a9360c2a8a2` |
| `02_balances.webp` | `1a4953d323d2dc1ef3dc51f2cf022d49f62745173a847f381156183c189dceaf` |
| `03_activities.webp` | `6779844a781923aae5e5910ce4dd3ea006bc0a6b93a4be1ef90f468cbaf6dc3e` |
| `04_fee_schedule.webp` | `5d20cf9bc61b4b54e9bd4508d217f234488693ef8f96d8f685a8207518370058` |
| `EVIDENCE_NOTES.txt`, not in the manifest | `005e5c3e120e66c10b276f50bd858beff13c0057511423345ba6567defd5d949` |

Hashes prove that the files are unchanged since packaging, not that the venue produced them. One clock is visible: Dec 8, 8:18 PM EST, inside the window.

## 2. Findings by strength

### Observed on the dashboard

| Item | Shown |
|---|---|
| Cash and equity, Dec 7 close and now | $3,000.04 both times |
| Position market value; accrued fees | $0.00; $0.00 |
| BUY, Dec 6 | 0.000220568 BTC, −$10.18 |
| SELL, Dec 6 | 0.000220016 BTC, +$10.22 |
| Crypto fee (CFEE), Dec 7 | −0.00000055, no cash amount |
| Crypto fee (CFEE), Dec 7, **a separate row** | −$0.03, no quantity |
| Starting transfer, Nov 30 | +$3,000.00 |

The package notes can be read as one fee row; the screenshot shows two. No other activity is listed.

### Documented by the venue

Tier 1, under $100,000 of 30-day volume: 0.15% maker, 0.25% taker. The fee is taken from what you receive: BTC on a BUY, dollars on a SELL. Fees are calculated and posted at end of day. The page shown does not say whether paper accounts are covered.

### Inferred

| Question | Finding | Confidence |
|---|---|---|
| **BUY deduction** | The missing 0.000000552 BTC was the fee. It is 25.03 bp of the BTC bought, and the fee row fits 24.71–25.16 bp | High |
| **SELL fee** | About $0.0256, or 25 bp. Assuming nearest-cent display, the fee row, SELL amount and final cash together fit 24.39–29.42 bp. The 15 bp maker rate does not fit | Good |
| **Late posting** | **The CFEE rows record fees already taken; they are not a second charge.** The BTC was already short on Dec 6, before the fee rows' date. Cash was $3,000.04 before and after | High for BTC; good for cash |
| **Rounding** | The quantity column rounds to the nearest 8 decimals. Cash appears to round to the nearest cent | High; good |

### Unresolved

- **Exact fees:** the screenshots cannot show them.
- **Which fill each fee row belongs to:** no link is shown. With one BUY and one SELL the match is natural, but not proven.
- **Maker or taker:** inferred from the rate, not displayed.
- **How the dashboard computes "Amount":** inferred from one SELL.
- **An unseen offsetting credit:** unlikely, not excluded.
- **Other sizes, assets or live trading:** one $10 paper round trip says little.

## 3. The cash discrepancy

| Method | Result |
|---|---|
| Add up every dashboard row: 3,000.00 − 10.18 + 10.22 − 0.03 | **$3,000.01**, three cents short |
| Use recorded fills and charge the SELL 25 bp once: 3,000 − 10.18357 + 10.24872 − 0.02562 | **$3,000.0395, shown as $3,000.04** ✓ |
| Same, but charge it twice | $3,000.0139, shown as $3,000.01 ✗ |

The recorded SELL proceeds of $10.24872 would display as $10.25. The dashboard shows $10.22, which is that amount *after* a 25 bp fee. **So adding the fee row subtracts it twice.**

**Status: explained, not proven.** The fill prices come from RT04's own records, not this package.

**Rule for anyone reading this dashboard:** use the cash balance. Do not add CFEE cash rows to SELL amounts.

## 4. PR-7 result under the pre-set rules

| Result | Met? |
|---|---|
| CONFIRMED | **No.** It needed the BTC fee within 0.000000001. The displayed 0.00000055 is 0.000000002 away, because the dashboard shows only eight decimals. The other numerical tests are met at displayed precision |
| ADDED COST | No. Cash did not fall |
| DOCUMENTED ONLY | No. Fee rows exist |
| CONFLICT: anything else | **Yes, as the catch-all** |

I set a tolerance finer than the dashboard displays. That was my design error, and I am not relaxing it after seeing the result.

PR-7's page requirement also needs a ruling. The evidence is a screenshot without a visible web address, where the procedure calls for a saved page.

## 5. Implications

| Area | Implication | Change |
|---|---|---|
| **RT04** | Net stays **+$0.04** at account level. No late cost has appeared. Exact per-fill fees are still missing | None: certified=no; original closure UNRESOLVED |
| **HFX-001** | It assumed 50 bp, and would have read NARROW at 49.48 or less. Two 25 bp fees cost 49.94 bp. **At the listed rate it is still STOP.** The measurements alone nearly, but not fully, exclude 49.48 | None: STOP, no rerun |
| **Bedrock** | Its 25 bp allowance fits both legs. No trading calculation reads CFEE rows, so it cannot double count them. **The BTC margin was thin:** 0.0000000004 BTC inside the bound, which relies on the one-unit rounding allowance | None. A rate slightly above 25 bp would stop the trip safely |
| **MVA** | Late fee rows did not move cash by a cent, so they should not by themselves block the next start. Its 25 bp assumption now has support | None to the candidate. Fees are no longer an engineering blocker, in my view |

**Certification may stay out of reach.** Bedrock requires each fee to be linked to its fill, and neither the dashboard nor the documented example shows such a link.

## 6. Founder decision

**Proposed disposition:**

> FP-01 complete. The 25 bp taker rate is SUPPORTED for this paper account from one round trip at dashboard precision, not CONFIRMED. No material fee conflict blocks WP-05. Any future cost model uses it prospectively only.

I recommend adopting it. A second capture would show the same rounded figures, so it would not help.

Then the next gate is WP-05, starting with the $2,700 floor. Nothing here authorizes it.
