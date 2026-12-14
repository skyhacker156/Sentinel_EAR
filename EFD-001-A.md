# EFD-001-A: evidence-first financial research target discovery | Recommendation: E1 (insider purchases after the 2023 Form 4 reform), as a prospective ledger

Claude, 2026-12-13. Documentary only. No performance screening, implementation, acquisition or execution. All holds preserved, including the HFX-001 economic STOP. Activation NONE.

**Method.** I started from event populations, not hypotheses. An event population qualifies when the behaviour generating it is mandatory or mechanically constrained, its original timestamps are public and free, it is large, and a retail participant could act on it manually. Only then did I ask what remains genuinely unresolved.

## Event populations screened

| # | Population | Mandatory / mechanical? | Original timestamps (free) | Events | Status of the finding | Decision |
|---|---|---|---|---|---|---|
| E1 | **SEC Form 4 insider transactions** | Mandatory filing within 2 business days; since **2023-04-03**, a mandatory checkbox flags Rule 10b5-1 plan trades and the plan adoption date | EDGAR acceptance time (to the second); the SEC's structured insider data sets (to verify) | Tens of thousands a year | Established: "opportunistic" trades carry the information and routine ones do not (Cohen, Malloy and Pomorski 2012). The 2023 reform is being studied (Kim, Kim and Rajgopal, *JAE* 2026), but its effect on **retail-executable purchase signals** appears untested | **SURVIVES (rank 1)** |
| E2 | **Institutional calendar rebalancing** (pensions, target-date funds) | Policy-bound calendar and threshold rebalancing | Calendar plus public prices; no filing needed | ~12 month-ends and 4 quarter-ends a year | Newly documented (Harvey, Mazzoleni and Melone, NBER 2025): when stocks are overweight, the next-day equity return falls about 17 bp. Post-publication persistence is unresolved | **SURVIVES (rank 2)**; power-limited |
| E3 | **Treasury auction cycle** | Mandatory issuance with pre-announced size and date | TreasuryDirect announcements and results (free) | Weekly to monthly per tenor | Established (Lou, Yan and Zhang 2013). Recently re-examined: price pressure persists intraday but has not grown (NY Fed SR1188, 33 years of data). Yields no longer fall after long-term auctions post-2010 (Somogyi, Wallen and Xu 2025) | **SURVIVES (rank 3)**; mostly resolved |
| — | S&P 500 / Russell index changes | Mechanical index-fund demand | Partly free; Russell lists only recently | Hundreds a year | **Resolved: effect disappeared.** The S&P 500 addition return fell from about 7.6% in the 1990s to 0.8% in 2010–2020; deletions to −0.6% (Greenwood and Sammon, *JF* 2025) | REJECT |
| — | 13F institutional holdings | Mandatory quarterly | Free | Large | 45-day reporting lag; copycat strategies are well studied | REJECT |
| — | Earnings announcements (PEAD) | Mandatory 8-K Item 2.02 | Timestamps free; **surprise measures need paid consensus data** | Large | Established, and decayed in large caps | REJECT (data) |
| — | FOMC announcements | Scheduled | Free | 8 a year | Pre-FOMC drift disappeared after 2015 (ECC-002) | REJECT |

## Prior Sentinel duplicates

No prior Sentinel track used these populations.
- **CCR, PRED, PROP, MRS, HFX:** BTC microstructure and short-horizon direction.
- **ECC:** macro and industry links.
- **ABS:** abstention.
- **MER:** volatility.

E2 is the nearest overlap with ECC-002-A, because both are calendar rules on SPY. E2's mechanism (mandated flows) is distinct.

## Ranked survivors

### Rank 1: E1, insider purchases after the 2023 Form 4 reform (RECOMMENDED)

**Established.** Insiders trade for many reasons. Cohen, Malloy and Pomorski identify "routine" insiders by their *past* trading calendar. Stripping out routine trades leaves opportunistic trades that carry all the predictive power: value-weighted abnormal returns of 82 bp a month, with routine trades near zero (*JF* 2012; NBER 2010).

**What changed in 2023 (mandatory and dated).**
- **Effective February 27, 2023:** Rule 10b5-1 amendments imposed a 90-day cooling-off period, banned overlapping plans and added a good-faith requirement.
- **From April 3, 2023:** every Form 4 must carry a checkbox identifying plan trades, plus the plan adoption date.

**Unresolved extension.** The academic follow-up (Kim, Kim and Rajgopal) studies whether the reform curbed opportunistic plan *sales*. Still open:

> Do non-plan open-market **purchases** filed after April 2023 earn abnormal returns when bought at **EDGAR acceptance + 1 trading day**, and does a *disclosure-only* filter (non-plan, non-routine by the CMP calendar rule) recover the CMP opportunistic premium post-publication?

That is the question that matters for a retail, long-only, manual participant.

**Critical constraints.**
1. **Survivorship (decisive for any retrospective design).** The events are free; the *prices* are not survivorship-free. Free daily price sources drop delisted tickers, and insider-purchase firms skew small, with higher delisting rates. A retrospective 2023–2026 test on free data would be biased upward.
2. **Short post-reform window.** About 44 months to date, so a calendar-time monthly portfolio is underpowered. Event-level analysis is better powered, but returns of events on the same day are correlated.
3. **The checkbox adds little for purchases.** Plan-based *purchases* are rare; the checkbox mainly classifies sales. For a long-only participant the main filter remains CMP's routine/opportunistic rule. The reform matters chiefly as a cleaner exclusion of planned trades and as a post-publication period.
4. **Costs.** Small-cap single stocks have wide spreads. Results must be reported net of a conservative round-trip cost (for example 50 bp, frozen in advance).

**Smallest defensible experiment: a prospective ledger.** This removes the survivorship and timestamp problems by construction.
- **Population:** every Form 4 accepted from the start date showing an open-market purchase (transaction code P) by an officer or director, with the 10b5-1 box unchecked.
- **Classification:** CMP's published routine rule (trades in the same calendar month in each of the prior three years means routine), computed from the SEC's historical Form 4 records, which are free.
- **Recording:** for each event, record the EDGAR acceptance timestamp and the price at the next trading day's open, then daily closes for 21 trading days, **captured prospectively**. Delisted firms therefore remain in the sample.
- **Outcome:** 21-trading-day return minus the matched-size ETF return (IWM, or SPY for large caps), net of 50 bp round trip.
- **Baselines:** routine-insider purchases (CMP's zero-premium group) and a random-date matched-firm placebo.
- **Duration:** fixed in advance at **12 months** of event capture, plus 21 trading days of follow-up.
- **Power:** to be set at freeze from SEC data-set counts (event counts are public and outcome-free). As planning arithmetic: about 2,000 independent opportunistic events a year with a 21-day abnormal-return SD of about 12% gives SE ≈ 0.27% before clustering. That detects about 0.8% a month at 80% power, the same order as the published premium before decay.
- **Classifications:**
  - **SUPPORTED:** net premium > 0 at α = 0.05 with date-clustered errors, *and* above the routine group, *and* above the placebo.
  - **BOUNDED NULL:** upper 95% bound below 0.4% a month net.
  - **INCONCLUSIVE:** otherwise.
  - **STOP:** if events fall below 60% of the frozen planning count, or if price capture fails on more than 2% of events.
- **Burden:** automated daily download from EDGAR and a free price feed. No manual collection, no proprietary data, no parameter search (CMP's rule and the checkbox are external definitions).

### Rank 2: E2, institutional rebalancing (not recommended now)

- **Strengths:** the flows are mechanically mandated, the data is free (SPY and a bond ETF), and the decision is trivial for a retail investor.
- **Unresolved:** whether the 17 bp next-day effect survives publication (the NBER version appeared in early 2025).
- **Why not now:** with a daily SPY SD of about 1.1%, detecting 17 bp needs roughly 330 signal events, which is decades of month-ends. Publication was too recent for any post-publication sample, and a full-sample test would only reproduce the authors' own result. Re-examine around 2030.

### Rank 3: E3, Treasury auction cycle (not recommended)

- **Status:** mostly resolved, and recently re-examined at high frequency by the New York Fed.
- **Size:** the daily-frequency effect is small (the original 2-year-note estimate is about 9 bp pre- versus post-auction), and it is diluted in bond ETFs.
- **Recent evidence:** post-2010, yields no longer fall after long-term auctions, so the recovery leg has weakened.

## Recommendation

**E1, as a 12-month prospective ledger.** It is the only surviving population that is mandatory, timestamped to the second, free, large, manually actionable within two days, and carries a genuinely unresolved question that matters for retail participants. It also comes with a regulatory change that gives it a clean post-publication period.

Next gates if authorized:
- **G1:** freeze the protocol, using outcome-free SEC event counts to set power.
- **G2:** prospective capture.
- **G3:** independent verification of the capture code.

If the founder judges that a 12-month wait or single-stock small-cap exposure is unacceptable, the correct return is **STOP**.

Sources (abstracts, records and law-firm or SEC summaries; papers not read in full):
- Cohen, Malloy and Pomorski 2012, *JF* 67(3), doi:10.1111/j.1540-6261.2012.01740.x.
- SEC Release 33-11138 (Dec 2022) and the SEC compliance guide.
- White & Case and Husch Blackwell alerts (checkbox effective 2023-04-03).
- Kim, Kim and Rajgopal 2025/2026 (*JAE*).
- Fich, Parrino and Tran 2023.
- Harvey, Mazzoleni and Melone 2025 (NBER w33554).
- Lou, Yan and Zhang 2013, *RFS* 26(8), doi:10.1093/rfs/hht034.
- Fleming et al., NY Fed Staff Report 1188.
- Somogyi, Wallen and Xu 2025.
- Greenwood and Sammon 2025, *JF* 80(2), doi:10.1111/jofi.13410.

To verify before freeze: the existence and coverage of the SEC's structured insider-transaction data sets; Form 4 purchase counts; and whether Kim, Kim and Rajgopal already test the return predictability of post-reform purchases. The power figures are planning arithmetic.
