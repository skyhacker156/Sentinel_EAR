# PR-7-PRE: what does a BTC/USD round trip cost?

Claude, 2026-12-06 (ET). Operation Friction, hub `7ecaf2a46e0f7bc9e45fdb85b38287774b5b55ec`. Activation NONE, Track A HOLD.
No broker access, order, archive access or rerun. HFX-001 STOP is unchanged. Public web search results were read as leads; they are not PR-7 evidence.

## Conclusion

**25 bp per side is now well supported, but not verified.** Alpaca's public schedule lists it, and the RT04 buy lost 25.0–25.1 bp of its BTC, which matches closely. No fee record yet ties that loss to a fee.

No new trade is needed. One manual capture by the founder, about 10 minutes and no code, would settle what can be settled. **PR-7 stays UNVERIFIED until then.**

## 1. Where the 50 bp came from

| Date | Step | Basis |
|---|---|---|
| Nov 25 | SL-PT-001 Spec v0.1 sets 0.25% per side | ASSUMED |
| Nov 25 | Readiness D5 upgrades it to "tier 1: maker 0.15%, taker 0.25%" | Alpaca documentation; paper use UNVERIFIED |
| Nov 28–29 | EAR scanner, then Ripeness E-series, use 2 × 25 bp | Inherited |
| Nov 30 | Agora CSL-001 v0.2 §5.6 uses 25 bp, to be pinned by PR-7 | Inherited; page capture still pending |
| Dec 6 | HFX-001 uses 50 bp | Inherited |

**It is one source used five times, not five confirmations.** Automated fee-page requests from the founder's machine and Codex's environment returned HTTP 403. The manual procedure (`Agora-CSL-` at `86428ae`, `pilot/PR7_FEE_PROVENANCE_PROCEDURE.md`) exists, but no completed capture was found.

## 2. What RT04 shows

| Leg | Observation | Implied loss | Strength |
|---|---|---|---|
| BUY | 0.000220568 BTC filled; 0.000220016 held | **24.98–25.07 bp**, for any rounding to nine decimals | Strong on size; cause unattributed |
| SELL | $10.24872 gross; cash ended at $3,000.04 | **About 15–38 bp**, depending on the cash-rounding rule | Weak: one cent is 9.8 bp |

- **Zero fee on the sell is ruled out as an explanation** if nothing else moved cash. It would have left at least $3,000.06.
- **The lower 15 bp maker rate does not fit the buy.** On the sell it fits only at the edge, if final cash is rounded down.
- **25 bp per side fits both legs.** It predicts 0.00022001658 BTC and $3,000.0395. Because the second fee applies to a reduced amount, the round trip is 49.94 bp, not exactly 50.
- **Spread is not inside the 49.95 bp friction.** That figure was computed from fill prices, which already include spread. If both legs cost 25 bp, spread is an extra cost on top.

## 3. The separate costs

| Component | What is known | Status | Reducible? |
|---|---|---|---|
| **Fee** | Listed 25 bp per taker side, tier 1; charged in the asset received | Documented lead; fits RT04 | Partly (section 5) |
| **Spread** | Median 2.68 bp, Sep–Nov sample | Collector-computed, not reproduced | Only by not crossing it |
| **Slippage** | RT04-X sold 0.10 bp below its proposal bid. RT04's entry ask is not in the records read | One observation, includes time drift; paper fills are simulated | Not established |
| **Quantity rounding** | At most 0.05 bp on RT04 | Derived | Shrinks with size; already negligible |
| **Cash precision** | One cent is 9.8 bp at $10, 2 bp at $50 | Reporting limit, not proven to be a cost | Uncertainty shrinks with size |
| **Unattributed** | 0.000000552 BTC, and about $0.02–$0.04 on the sell | No fee row seen | Needs evidence, not modeling |

## 4. Can existing evidence close PR-7?

**No.** Three gaps remain:

1. **No retained fee page.** PR-7 requires a saved, hashed page and a person's reading.
2. **No fee row.** The last read (2026-12-07T00:16Z) found none and was before the sell. Public documentation says fees post at end of day. Yet the BTC was already short by that read.
3. **No later balance.** A fee posted after the final checkpoint would be an *additional* cost. This is the most important unknown.

Agora's archive cannot help: it holds quotes and bars, not fees. Public forum reports of paper fills are mixed, at 25 bp for ETH and 16 bp for DOGE, so one rate should not be assumed for every asset.

**Paper is not live.** Paper evidence can show what this account charges. It cannot establish live fills, slippage or the founder's live fee tier.

## 5. What could be reduced

| Option | Possible effect | Catch |
|---|---|---|
| Trade less often | Saves the whole cost of each trip avoided | No offsetting cost beyond the trade forgone |
| Resting (maker) orders | Listed 15 bp per side: about 30 instead of 50 | May not fill, or fill when price moves against you. The current harness uses immediate orders |
| Higher volume tier | Listed taker 22 bp above $100,000 per 30 days | Reaching it at 25 bp costs about $250 in fees; 2,000 sides at $50 |
| Larger size | Reduces cent and rounding noise | Does not reduce a percentage fee; BTC depth limits size |

**Unavoidable on this venue, as listed:** some fee on each side, plus either spread or fill risk. None of these options shows an edge.

## 6. Proposed evidence: one manual capture (FP-01)

**Not authorized here.** Not before 2026-12-09T00:00Z (Dec 8, 7:00 PM ET), to allow for end-of-day posting.

The founder, in an ordinary browser, once:

1. **Public fee page:** follow the existing PR-7 procedure. Record tier 1 maker and taker, fee currency, posting time, and whether paper accounts are covered.
2. **Paper dashboard:** record the current cash, BTC, any displayed fee tier, and any fee activity for Dec 6–8: type, date, asset and amount only.

Keep the files private. Publish only those values and file hashes: no account, order or activity identifiers. No API, code or order.

| Result | Rule | Disposition |
|---|---|---|
| **CONFIRMED** | Page lists the taker rate; fee rows match 0.000000552 BTC within 0.000000001 and the sell fee at that rate within $0.01; balances unchanged | Adopt that rate as verified for this paper account |
| **ADDED COST** | Cash fell below $3,000.04, or BTC went negative, with a matching fee row | Report the larger cost |
| **DOCUMENTED ONLY** | Page captured; no fee rows; balances unchanged | PR-7's page requirement is met; paper attribution stays unknown, RT04 stays certified=no |
| **CONFLICT** | Anything else, including other account activity | Record as found; founder decides |

**Stopping criteria.** One sitting, with no repeat to wait for rows. Stop if the page is inaccessible or identifiers cannot be excluded. No result triggers a trade, a rerun, or a change to HFX-001. Any future cost model uses the result prospectively only.

## 7. Founder decision

Authorize FP-01, or leave PR-7 UNVERIFIED. **Recommendation: authorize it.** It is cheap, and PR-7 blocks Agora's venue decision. If CSL-001 and RT04 certification are both being parked, it can wait.

## Sources

**Public leads**, seen as search results on 2026-12-06; not captured or hashed:
- Fee table, fee currency, end-of-day posting: `docs.alpaca.markets/docs/crypto-fees`, `docs.alpaca.markets/us/docs/crypto-fees`
- Maker/taker tiers: `alpaca.markets/support/crypto-maker-taker-gmt-faq`
- Paper reports: `forum.alpaca.markets/t/quantity-ordered-is-less-than-requested/14139` and `forum.alpaca.markets/t/why-is-the-quantity-size-changing-after-entering-into-a-position/17685`

**Records:** RT04 read `38e1c22`, RT04-X result `7153c6a`, GPT closure check (hub), Agora Attempt 06 (`86428ae`), HFX-001 `90215c8`.
