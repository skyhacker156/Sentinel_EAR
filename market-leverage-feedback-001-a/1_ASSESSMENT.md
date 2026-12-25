# MARKET-LEVERAGE-FEEDBACK-001-A | Can US single-stock leveraged ETFs destabilize their stocks?

Structural feasibility assessment, 25 December 2026. Public fund assets, share volume and papers only. No return analysis, backtest, broker
API, pilot return or sealed data. Version D untouched. **Activation NONE.**

## Return: STOP

- **Material pressure: yes, in theory, for one or two stocks.** For Strategy (MSTR), a 5% day implies about $65m of mandated exposure
  change, roughly 25–42% of an assumed normal closing auction.
- **Korean-style instability: no support in the US.** MSTR, the most exposed of eight stocks checked, has about a quarter of SK Hynix's
  pressure relative to volume. The rest are at 3–15%.
- **The US evidence already points to a null.** The Korean paper's own US comparison finds no next-day reversal. A second paper finds none
  around MSTR in 2023–2024, when its pressure peaked at about twice today's.
- **No threshold can be identified.** The same Korean data give SK Hynix a loop gain anywhere from 0.10 to 1.03, depending on the estimator.

This closes the pick I ranked first earlier today. I had not then seen the paper's US test.

## 1. The Korean study

[Zhao 2026](https://arxiv.org/pdf/2608.03703v3), an unrefereed preprint, marked preliminary by its author.

- **Finding.** After single-stock leveraged ETFs launched in Korea on 27 May 2026, Samsung and SK Hynix reversed the next day after overnight
  US shocks (treated coefficients −0.83, −1.76, −3.92 on SMH, QQQ, SPY).
- **Proposed mechanism.** Not the mandated trade alone: speculators trade ahead of it, overshoot the close, then sell into it.
- **Size.** Mandated trades averaged 22.4% of SK Hynix's daily value, peaking at 50.4%.
- **Weak points.** Two treated stocks, one launch date, 46 SK Hynix sessions, one volatile period.
- **Internal tension.** The text says SK Hynix crossed an oscillation threshold. The pooled threshold is 0.63, but a footnote puts SK Hynix's
  own at 0.94, against a calibrated peak of 0.79.

## 2. The identity

A fund with assets A, daily multiple L and underlying return r ends the day with assets A(1 + Lr) + F, where F is net creations. It holds
exposure LA(1 + r) and needs L times its new assets, so:

> **Exposure change = A(L² − L)r + LF**

- L² − L is 2 for +2x and for −1x, and **6 for −2x**. Long and inverse funds trade the *same* way, so they add rather than cancel.
- **Creations can cancel it.** For a 2x fund, outflows of half its gain (or inflows of half its loss) reduce the trade to zero. Most
  pressure estimates, including the table below, set F = 0.
- **Assumptions:** exact daily reset at the official close; exposure struck at that price; no fees, tracking band or early hedge; F known.
- **Simple feedback:** if the trade moves the close linearly, r = r₀ / (1 − ℓ), with ℓ = price impact × Σ A(L² − L). This amplifies moves. It
  does not by itself produce next-day reversal, which needs temporary impact or speculators.
- **Broad funds are different.** A sector fund's trade in a stock follows the *index* return. SOXL and SOXS carry about $8.5bn of
  rebalancing capital in Micron, against $3.0bn from Micron's own funds, but only about $0.7bn responds to Micron's own move. A
  single-stock study would omit most of this common flow.

## 3. US sizes, December 2026

K is the sum of A(L² − L) over long and inverse funds.

| Stock | K, $m | Daily value, $bn | K ÷ daily value | Trade on a 5% day, % of daily value | Same, % of close | % of SK Hynix |
|---|---|---|---|---|---|---|
| **MSTR** | 1,309 | 1.55 | **0.84** | 4.2 | 25–42 | 23 |
| TSLA | 7,968 | 14.40 | 0.55 | 2.8 | 16–28 | 15 |
| OKLO | 60 | 0.22 | 0.27 | 1.4 | 8–14 | 7 |
| NVDA | 5,521 | 23.58 | 0.23 | 1.2 | 7–12 | 6 |
| IONQ | 235 | 1.09 | 0.22 | 1.1 | 6–11 | 6 |
| SMCI | 216 | 1.05 | 0.21 | 1.0 | 6–10 | 6 |
| SNDK | 1,820 | 10.08 | 0.18 | 0.9 | 5–9 | 5 |
| MU | 2,950 | 30.81 | 0.10 | 0.5 | 3–5 | 3 |

- **SK Hynix reference: 3.64**, from the paper's 5 June example: a 9.9% fall, a KRW 4.3tn sale, about 36% of daily volume.
- **Close** is assumed at 10–17% of daily volume: about [10% is commonly reported](https://jfqa.org/wp-content/uploads/2026/01/25551_Price_Impact.pdf),
  and [17% for Nasdaq in 2025](https://raviv2107.substack.com/p/closing-auctions-derivatives-and). Neither is stock-specific.
- **MSTR ranks first because of its inverse funds:** they are a quarter of its fund assets and 52% of its K.
- **The largest funds are not the largest pressures.** Micron's funds are big, but Micron trades about $31bn a day.
- **Direction of travel is down.** One [August report](https://www.macrostream.ai/articles/6a78f9c3fc155e5c9a960229) put Micron's leveraged
  funds at $4.4bn; these lists show about $1.5bn. One MSTR fund fell from
  [$547m in August](https://www.sec.gov/Archives/edgar/data/0001771146/000199937126024793/rex-ncsr_083126.htm) to about $204m.
- **Leverage is capped.** An SEC official said in November that 3x single-stock funds
  [will not be approved](https://cryptobriefing.com/sec-caps-leveraged-etfs-2x-limit/) (press report).

Fund assets: Snowball Analytics lists for [MSTR](https://snowball-analytics.com/tools/single-stock-etfs/mstr) and the other seven stocks.
They differ from other lists by up to about 50% (Micron's largest fund: $1.22bn there,
[$1.8bn on issuer data](https://etfiq.com/rankings/leverage-single-stock-biggest)). Even a 50% error leaves MSTR near a third of SK Hynix.
Volumes are average shares × a recent price, from public quote pages; averages cover 30 days to three months. **Coverage: 8 of about 44 US
stocks with such funds, chosen for size or thin trading.** A small, thinly traded stock could have been missed.

## 4. Exposure change is not a stock order

| Step | What happens | Observable? |
|---|---|---|
| Fund | Resets its swap notional, usually without buying stock | Swap lines in daily holdings; not the trade |
| Counterparty bank | Hedges the *net* of this swap, other clients and options | **No** |
| Market | Some hedging is early, crossed, or done in options | **No** |
| Close | The residual reaches the auction | Total imbalance only, not its source |

The paper assumes one-for-one pass-through: a competitive bank that stays hedged and trades at the reference price. That is a modeling
assumption, not a measurement. The pass-through share is unknown, so every figure in section 3 is **indicative of the mandated change, not of
stock orders**. Client flow in the same direction could also add to it.

## 5. What can be known before the close

| Input | Before the close? |
|---|---|
| Prior-day fund assets | Yes, from issuers, free |
| The stock's return so far | Yes, but the final minutes change it |
| Normal volume | Yes, free |
| Same-day creations and redemptions | **No**, published later; can cancel the trade |
| Bank hedging, or trades already made ahead | **No** |

The mandated amount can be estimated by hand each afternoon. The part that matters, the unabsorbed remainder, cannot.

## 6. Is a threshold identifiable? No.

1. **The scale is not fixed.** Table A14 gives SK Hynix a loop gain of 0.10 (daily Amihud), 0.40 (the author's choice), 0.76 (square-root
   law) or 0.99–1.03 (mid-session tape). The headline 0.61 is flow-weighted.
2. **The threshold is not observed.** It comes from the model with estimated inputs. A
   [companion paper](https://arxiv.org/pdf/2608.22768) uses a similar formula and gets 0.56.
3. **There is one episode.** Two stocks at 0.24 and 0.61, launched on one day, cannot separate a threshold from a smooth effect, or from that
   period's volatility.
4. **It may not travel.** Applying the four Korean impact estimates to MSTR gives 0.05 to 0.51, with 0.08 on the author's choice. The paper's
   own US calibration gives MSTR 0.22 and other US stocks 0.03–0.10. This is a crude linear transfer.

## 7. Strongest proposition and stopping condition

> **Among US stocks, next-day reversal of the closing move increases with prior-day K ÷ daily value, and is absent for stocks with similar
> volatility and no such funds.**

- **Falsified if** the slope is not negative after volatility matching. A flat slope would also reject the mechanism.
- **Existing evidence is against it.** In the paper's US sample (5,168 observations), next-day coefficients are 0.02, −0.05 and −0.07, all
  with |t| under 0.4. The companion paper finds no reversal in any of six directions around MSTR, Bitcoin and Coinbase, when MSTR averaged
  0.77 and peaked at 1.72.
- **Limit of that evidence.** Neither is a direct test of the US closing overshoot, and I did not see the US sample's tickers or dates. This
  is a strong reason not to spend effort, not proof of absence.

**Cheap stop, applied today:** stop unless some US stock reaches **half of SK Hynix's level, K ÷ daily value of 1.8**. MSTR's 0.84 fails. This is
a screening line, not an instability threshold. MSTR peaked at 1.72 in 2023–2024, just below it, without a detected reversal.

**Reopen only if** a US stock holds above 1.8 for a month on issuer data, or a refereed study finds US reversal. No monitoring is authorized
or proposed.

## 8. Limits

The papers were read as an automatic summary of their text, in sections; check exact figures in the originals before reuse. The paper's
appendix on US calibration was not in what I could read. The 5 June reference is one day, and its 36% may use that day's volume.

**STOP.**
