# MARKET-EDGE-001 — Reconnaissance for an exploitable market advantage (Claude)

Founder dispatch SUBUTAI — MARKET-EDGE-001, 2026-12-20. **Documentary only:** literature, public
documentation and existing Sentinel findings. No data acquisition, backtest, paper or live orders. HFX-001
STOP and all holds preserved. Activation NONE.

**Governance note.** The charter lists "no new research lines". This reconnaissance is documentary, but
any test it recommends **exceeds current authority**. A narrow amendment, **A6**, is drafted in §6 for
founder adoption and has **not** been adopted.

## Bottom line
- **No candidate is established as an exploitable advantage.**
- One mechanism survives as **worth a single cheap falsification test**: market intraday momentum in
  SPY/QQQ, driven by end-of-day hedging flows. Two others survive only conditionally.
- Everything high-frequency or latency-driven is rejected for a $3,000 laptop participant.
- The **most informative negative finding** (§4): this participant's only structural advantages are
  - (a) zero equity commissions plus the June 2026 end of the pattern-day-trader regime, and
  - (b) patience.
  Any mechanism that needs speed, size, or derivatives access is unavailable. Most documented calendar
  and overnight "edges" have decayed or do not survive costs.

## 1. What changed for a small participant (constraints that matter)
| Constraint | Status | Source |
|---|---|---|
| Pattern-day-trader rule | Eliminated. FINRA replaced the PDT regime and its $25,000 minimum with intraday margin standards, **effective June 4, 2026** (phase-in to Oct 20, 2027) | FINRA Regulatory Notice 26-10; SEC approval April 2026 |
| Equity commissions (Alpaca) | $0; SPY spread typically ≈1 bp | Alpaca docs; market convention |
| Crypto fees (Alpaca, tier 1) | 0.15% maker / 0.25% taker | Alpaca crypto fee schedule |
| Crypto shorting | Not available (spot long only) | Observed in PAPER-TRADER-001 |
| Data | Free Alpaca historical bars; TradingView Basic (no export) | Prior MARKET-014-A probe; TV-001 |

Implication: a round trip in SPY costs about 2–3 bp all-in. A taker round trip in crypto costs ≥50 bp
plus spread. **Any intraday crypto edge must exceed ~0.6% per trade**, which repeats HFX-001's binding
finding. Equity ETFs are the only venue where intraday edges of a few bp are even arguable.

## 2. Candidates (5 serious), ranked

### ① SURVIVES (test once): Market intraday momentum — SPY/QQQ last 30 minutes
- **Mechanism:**
  - The return from the previous close through the first half hour predicts the last half-hour return
    (Gao, Han, Li & Zhou, *JFE* 2018, SPY 1993–2013, predictive R² ≈ 1.6%).
  - Baltussen, Da, Lammers & Martens (*JFE* 2021) find the effect across 60+ futures from 1974 to 2020.
    They link it to **gamma hedging by options market makers and leveraged-ETF rebalancing**, which must
    trade in the direction of the day's move near the close.
- **Other side:** forced hedgers and rebalancers. They trade for risk control, not price, so they are
  price-insensitive.
- **Why it might persist:** the flow is structural. Option and leveraged-ETF hedging is mandated by
  exposure, and short-dated options volume has grown since 2021 (that last point is my inference, not
  verified here).
- **Why big players haven't erased it:** the edge per trade is small, the capacity is uncertain, and the
  return comes with market risk on the days it fails.
- **Evidence against (substantive):**
  - Later work reports **declining predictability after 2013**, attributed to market adaptation (Rosa,
    cited in Zarattini et al.).
  - The SPY strategy's gross return was modest: about 6.7%/yr in the original 1993–2013 sample, with
    most days flat or in cash. Per-trade edge is therefore a few bp, close to the 2–3 bp cost.
  - Single-stock end-of-day behaviour is **reversal**, not momentum (Baltussen, Da et al., end-of-day
    reversal paper), so the effect is index-level only.
- **Small-participant feasibility:** good. One ETF round trip per signal day, commission-free, no PDT
  constraint since June 2026, and no latency race (entry ~15:30, exit at the close).
- **Cheapest falsification:**
  - Free Alpaca historical 30-minute or 1-minute bars, SPY and QQQ, **2014-01-01 to 2026-11-30**
    (post-publication only).
  - Rule as published: sign of (previous close → 10:00) return; enter at 15:30, exit at the close.
  - Cost: 1 bp half-spread each side + 1 bp slippage.
  - **Reject** if the post-2014 mean net return per traded day is ≤ 0, or its Newey–West t < 2. Do **not**
    tune entry time, thresholds or instruments.
  - Effort: about one session of laptop compute.

### ② CONDITIONAL: Weekly time-series momentum in large-cap crypto (patience, not speed)
- **Mechanism:**
  - Liu & Tsyvinski (*RFS* 2021) report a **strong time-series momentum effect** in cryptocurrency
    returns.
  - Han, Kang & Ryu, testing under realistic assumptions (costs, intraperiod liquidation), find
    time-series momentum evidence strong but cross-sectional weak.
- **Other side:** slow-to-update or attention-driven holders. The return also carries crash risk:
  cryptocurrency momentum is subject to severe crashes (Springer, 2025).
- **Why it might persist:** limits to arbitrage, crash risk and retail attention cycles.
- **Evidence against:** no consensus on crypto momentum profits across studies and periods, and severe
  momentum crashes.
- **Feasibility:** weekly rebalancing makes the 0.25% fee tolerable. Long or flat only.
- **Blocker:**
  - HFX-001 STOP covers BTC selectors at 1–24 h, and its archive is exposure-restricted.
  - A weekly multi-asset trend rule on public data is a different horizon and mechanism. It is still
    adjacent, so **only the founder can rule it in scope.**
- **Cheapest falsification:**
  - Public daily closes for BTC, ETH, SOL (Alpaca free crypto bars), 2020–2026.
  - Rule: long if the 4-week return > 0, else cash, rebalanced weekly; 0.25% per side.
  - **Reject** if the Sharpe ratio net of costs is not above buy-and-hold BTC with a 90% bootstrap
    interval excluding zero difference.
  - Expect low power: six years of weekly data is thin.

### ③ CONDITIONAL / LOW PRIOR: Turn-of-the-month liquidity flows
- **Mechanism:** a month-end institutional "dash for cash" creates systematic patterns (Etula et al.,
  *RFS* 2020). Historically **all** of the excess equity return accrued in the four-day turn-of-month
  window (McConnell & Xu, 1926–2005).
- **Evidence against (strong):**
  - A 2006–2023 study reports that the end-of-month effect **has vanished**.
  - Another finds the timing has **shifted earlier** (2001–2011).
  - Broad tests find no consistent calendar effects across decades and indices.
- **Feasibility:** excellent, at two trades a month and negligible cost.
- **Why it ranks third:** the test costs almost nothing, but the prior is weak. Run it only bundled with
  ①, on the same data pull. **Reject** if the post-2006 turn-of-month mean excess return is not > 0 at
  t ≥ 2.

### ④ REJECTED: Overnight drift / close-to-open
- The New York Fed (2026) reports the futures overnight drift **has faded**: the 2–3 a.m. window that
  earned ~3.7%/yr has averaged **close to zero since 2021**.
- For SPY close-to-open, transaction costs **wipe out** the strategy, and its relative performance has
  waned.
- Retail also cannot trade the futures window cheaply.

### ⑤ REJECTED: Index reconstitution and inclusion flows
- Annual and quarterly events give a tiny sample.
- The trade is crowded by dedicated event-driven funds, and the effect is widely reported to have shrunk.
- Not verified in this pass (no primary source checked). Rejected on feasibility and sample size alone.

## 3. Mechanisms rejected without full candidacy
| Mechanism | Reason |
|---|---|
| Cross-asset lead–lag (BTC→alts, futures→ETF) | A latency race lost to co-located firms; PROP-001 and PRED lines already STOP or offline |
| Liquidity provision and market making | No queue priority or rebates; retail orders are internalised |
| Crypto funding and basis carry | No perpetuals or futures access on Alpaca for US retail; CME contracts are oversized |
| Intraday crypto scalping | Costs ≥0.6% round trip (HFX-001; PAPER-TRADER-001 abstention) |
| "AI or algorithmic participation" as an edge | No identifiable flow or counterparty; not testable as stated |
| Single-stock end-of-day momentum | Literature finds **reversal**, not momentum, for individual stocks |

## 4. Most informative negative finding
For this participant, **speed, size and derivatives are unavailable**, and the overnight and calendar
patterns have largely decayed (④, ③). What remains is:
- **forced, price-insensitive flows** observable at the index level (①), traded cheaply now that the PDT
  regime is gone; and
- **slow, high-variance risk premia** (②) that require months to years to evaluate.

Neither is an established edge. ① is the only one that can be **cheaply and decisively rejected**.

## 5. Recommended next action
**Run one pre-registered falsification of ① (with ③ bundled on the same data), and nothing else.**
- If ① fails its rule, **STOP market-edge work for the charter window.**
- If it passes, proceed only to a paper-forward test with a frozen rule. That needs separate
  authorization.

## 6. Draft charter amendment A6 (for founder adoption; NOT adopted)
> A6 — MARKET-EDGE-001-T. One pre-registered historical falsification test of SPY/QQQ market intraday
> momentum (and bundled turn-of-month), 2014-01-01 to 2026-11-30, free Alpaca historical bars, rules and
> rejection thresholds frozen in Git before data is pulled. No tuning, no paper or live orders, no
> persistent collection. HFX-001 STOP unchanged. Crypto TSMOM (②) not included.

## 7. Minimal Codex verification
1. Do the cited claims match their sources (FINRA RN 26-10; Gao et al. 2018; Baltussen et al. 2021;
   NY Fed 2026; Etula et al. 2020; Liu & Tsyvinski 2021)?
2. Are the rejection rules in ①–③ stated **before** any data, unambiguous and untuned?
3. Is ② correctly flagged as adjacent to HFX-001 and excluded from A6?
4. Does the document make no profitability claim?

## Sources
- FINRA Regulatory Notice 26-10 — https://www.finra.org/rules-guidance/notices/26-10
- Gao, Han, Li, Zhou (2018), *JFE* 129(2) — https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414
- Baltussen, Da, Lammers, Martens (2021), *JFE* 142 — https://www3.nd.edu/~zda/intramom.pdf
- Zarattini et al., "Beat the Market" (post-2013 decline, citing Rosa) — https://alexandria.unisg.ch/server/api/core/bitstreams/a99aba00-f967-49b3-aceb-f544dc386e0b/content
- Baltussen, Da et al., end-of-day reversal — https://www3.nd.edu/~zda/EOD.pdf
- Lou, Polk, Skouras (2019), *JFE* 134 — https://researchonline.lse.ac.uk/id/eprint/87481
- NY Fed Liberty Street, "The Disappearing Overnight Drift" (2026) — https://libertystreeteconomics.newyorkfed.org/tag/overnight-drift
- Alpha Architect, "Trading costs wipe out the overnight return anomaly" — https://alphaarchitect.com/2020/06/16/trading-costs-wipe-out-the-overnight-return-anomaly/
- Etula et al. (2020), *RFS* 33(1) — https://doi.org/10.1093/rfs/hhz054
- McConnell & Xu (2008), *FAJ* — https://ideas.repec.org/a/taf/ufajxx/v64y2008i2p49-64.html
- End-of-month effect 2006–2023 (thesis) — https://repositorio.ucp.pt/bitstreams/8a4ad0ac-a69c-42d2-8611-9a7149577751/download
- Liu (2001–2011 TOM shift) — https://core.ac.uk/download/268112617.pdf
- Liu & Tsyvinski (2021), *RFS* 34(6) — https://nber.org/papers/w24877
- Han, Kang, Ryu, crypto momentum under realistic assumptions — https://acfr.aut.ac.nz/__data/assets/pdf_file/0009/918729/Time_Series_and_Cross_Sectional_Momentum_in_the_Cryptocurrency_Market_with_IA.pdf
- Crypto momentum crashes (2025) — https://link.springer.com/article/10.1007/s11408-025-00474-9
- Alpaca crypto fees — https://docs.alpaca.markets/us/v1.1/docs/crypto-fees
