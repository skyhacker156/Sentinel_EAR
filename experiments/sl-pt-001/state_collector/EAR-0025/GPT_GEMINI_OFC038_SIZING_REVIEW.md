# OFC-038 proposal-to-send sizing headroom

**TARGETED SIZING CORRECTION READY FOR REVIEW. Activation NONE. No candidate adopted.** Codex AUTHOR. Candidate `7ab41593bcc785a826603fb59e5d94ddfc3b741f`, tree `1c9d0bc61b0654e18d541ac9b58ef52a51bbde55`. [Exact baseline-to-candidate diff](https://github.com/skyhacker156/Sentinel_EAR/compare/f0dd74c6d1404c7d9e1f70a7e3cc1c810c1b2263...7ab41593bcc785a826603fb59e5d94ddfc3b741f).

## Reproduction and arithmetic

Run 05 recorded a pre-intent modeled EXIT-floor refusal. The refreshed bid is unavailable. The offline synthetic venue reproduces that same failure with one immutable BUY quantity, unchanged bar, fresh quotes and matched approval. At the exact threshold the synthetic adapter receives one request. Below it the engine refuses with no SEND_INTENT or POST.

For immutable approved quantity q, define net quantity n = floor_to_qty_tick(q × (1 − f)). Provided n meets the asset minimum, the least bid satisfying the old modeled EXIT guard is ceil_to_price_tick(EXIT floor / n) / (1 − EXIT stress). This threshold accounts for first rounding stressed limit down and then requiring enough net BTC on-grid. Below it the old guard fails. At prior Stage D inputs (fixture, not Run 05 quotes), old q = 0.000171182, net = 0.000170754 and the exact minimum bid is 58739.473160219 / 0.99, approximately 59332.801171938. Initial fixture bid was 59333.037, giving about 0.236 USD per BTC of bid headroom. A fixture check below the exact threshold failed closed.

## Candidate

Optional explicit profile input `--proposal-bid-headroom-bps` supports 5, 10 or 20. No default is selected. The omitted field preserves the old policy digest and behavior. The optional parameter is bound into the proposal and policy via the canonical digest. The preflight rebuild, loader and offline evidence exporter/checker round-trip it and refuse invalid inputs or digest changes. Only the First Contact sizing path is adjusted.

The proposal uses bid × (1 − headroom) × (1 − existing EXIT stress), then rounds the stressed limit down and derives the smallest fee-adjusted BUY quantity on the quantity grid. At execution the immutable approved quantity and price stay fixed. Refuse a bid below proposal bid × (1 − headroom), even if rounding could leave enough modeled net BTC. Independently retain the existing modeled EXIT-floor validation at the refreshed bid, applying only the original 1% EXIT stress at that check. R21, R4, fees, R7/R8/R12/R20, cash and per-leg approval remain. No early weakening, automatic size adjustment or top-up.

| Proposal-to-send assumption | Fixture BUY BTC | Reservation | Additional reservation |
| --- | ---: | ---: | ---: |
| Prior sizing | 0.000171182 | $10.19 | — |
| 5 bp | 0.000171268 | $10.19 | $0.00 |
| 10 bp | 0.000171354 | $10.20 | $0.01 |
| 20 bp | 0.000171525 | $10.21 | $0.02 |

Fixture uses prior exported bid 59333.037, BUY limit 59348.4, retained fee fraction 0.9975 and current modeled floors. At 5 bp the cent reservation is unchanged but the order notional rises. Options are bounded design inputs. No margin is inferred from the unrecorded Run 05 quote. Neither bound guarantees later exit execution, sellability after a partial fill, or the venue rule.

## Independent review

Changed: lifecycle, preflight, mode_a, offline evidence tool and targeted test file. No new dependencies. Run from exact candidate `harness` offline without Alpaca credentials:
- `python3.12 -B -m unittest discover -s tests_i -p test_ofc017_first_contact.py` → 15 PASS.
- `python3.12 -B -m unittest discover -s tests_i` → 369 PASS, including targeted.
- `python3.12 -B -m unittest discover -s tests` → 214 PASS.

Codex AUTHOR ran these on Linux. Existing fixture warnings remain. GPT should independently run the tests and check exact old sizing threshold, equality and one tick beyond each candidate boundary, immutable request fields, zero intents on refusal, digest tampering and offline Stage D feasibility rebuild. Gemini review is limited to the distinction between proposal-to-send bid deterioration and post-entry EXIT stress. Report evidence inspected and any blocker.

Founder must choose one explicit allowance after independent review. Selecting it later requires a fresh separately released D11R with the option, independently verified Stage D and written D2R, D15R and the separate feasibility and D13 gates. No same-configuration retry, order, recovery or broker action occurred.
