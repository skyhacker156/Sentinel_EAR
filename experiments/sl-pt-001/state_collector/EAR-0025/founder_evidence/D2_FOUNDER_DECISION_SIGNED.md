# SL-PT-001 FOUNDER DECISION D2 - POLICY ADOPTION (SIGNED)

**Status: SIGNED by the Founder (see Signature). Adopts the digest below for the first governed paper round trip only.** Activation: NONE.
**D2 grants no execution authority. D15 and D13 each require their own separate written authorization.**

## Adopted object (on signature)

| | |
|---|---|
| Policy digest | `e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b` |
| Implementation | `1f157ece60dc231979ee00f596b97c7dc17f2cc7` (tree `283626bfb2f04bbd3648a37afb39dcaf36adf388`) |
| Source | accepted D11 report: `PREFLIGHT_PASS`, `LIVE_READ_ONLY_PAPER`, observed 2026-12-02T04:01:31Z; 14/14 PASS; private receipt RECORDED (Founder-reported) |
| R20 rule | Option B (FD-1): min($15, 3% of verified equity) = **$15** |
| Mode A size | 0.000016803 BTC; reservation at the D11 ask $1.01 (R7 $150, R8 $300) |

## Policy fields (the digest input, verbatim)

| Field | Value |
|---|---|
| `approval_window_s` | `90` |
| `band` | `0.01` |
| `daily_loss_stop` | `15` |
| `delta_send_s` | `10` |
| `entry_cutoff_s` | `1800` |
| `equity_buy_gate` | `2700` |
| `f_res` | `0.0025` |
| `fill_verify_attempts` | `6` |
| `freshness_s` | `15` |
| `frozen_from` | `verified account equity 3000 and asset metadata` |
| `max_btc_notional` | `300` |
| `max_buy_reservation` | `150` |
| `max_entries_per_day` | `6` |
| `max_entries_per_session` | `3` |
| `min_order_size` | `0.00001676` |
| `not_found_queries` | `3` |
| `not_found_span_s` | `60` |
| `price_increment` | `0.000000001` |
| `qty_increment` | `0.000000001` |
| `reference_capital` | `3000` |
| `symbol` | `BTC/USD` |

## Verification required before signature

- [x] Founder-side digest recompute (this export): **True**
- [x] Codex independent reconstruction from `D11_TIER2_EXPORT.json`: digest `e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b`, commit `e08c188479726b836f5a8e491cfa1ae5080fc45b`, disposition **READY FOR FOUNDER D2 ADOPTION**
- [x] The two digests above are identical to the adopted digest

## Also adopted with this record

- D16 marketable limits (BUY ceil(ask), EXIT floor(bid)); D18 rules (no release without a positive venue report; one
  account-bound journal; entry only from exact flat; D8 = strict flat).
- Standing: F03 Mode A operational test (SIGNAL: NONE - OPERATIONAL TEST); FD-1; FD-2.

## Disclosed limits (acknowledged on signature)

1. **No financial claim.** The first round trip is an operational governance test. It makes no claim of edge,
   profitability or execution quality.
2. **Dynamic venue minimum (P1 risk, UNVERIFIED live).** Alpaca derives the BTC/USD minimum order size from a notional
   minimum and the last close price, and enforces a minimum notional on entries. Mode A buys the frozen minimum plus
   only the 0.25% fee buffer. If the venue minimum rises (price falls) between D11 and D13, the entry may be refused, or
   the post-fee holding may become unsellable. Bound: run D11, D15 and D13 consecutively in one UTC day; if the window
   is broken, repeat D11 - a changed minimum yields a new digest and requires a new D2.
3. **Fees and accounting.** Paper fee posting is unverified; accounting finality stays open. The realised-loss basis
   for any subsequent entry is P1 and outside first-round authority; no subsequent entry is authorized.
4. **Report window.** `mode_a` refuses this report 24 h after 2026-12-02T04:01:31Z.

## Signature

Founder: Patrick Sullivan   Date/time (UTC): 2026-12-02T04:23:53Z

Statement: "I adopt policy digest e4f5a774b47e8de1444f208f8f3daddcf01094a283c8505097f86946cc1b602b for the first governed paper round trip only. This adopts no D15 or
D13 authority."
