# MARKET-ASYMMETRY-001-A | Compelled transactions, predictable obligations, constrained participants

Desk assessment, 26 December 2026, on the founder's chat instruction (no dispatch ID was given; this one is mine). Repository records,
public web sources and planning arithmetic only. No price series acquired, no simulation, no holdout exposure, no parked study reopened.
Author's assessment, not independently reviewed. **Activation NONE.**

## Return: NONE advances

Two new candidates were assessed. One (Treasury month-end) passes all three founder tests but cannot be confirmed in a useful time.
The other (term funds) has a real obligation but no compelled payer, and most of the gap is already explained by fees.
Separately, the muni closed-end fund candidate from MARKET-RECONNAISSANCE-001-A now meets the stop rule written there.

| | Who pays | Why they cannot stop | Visible before the price moves | Blocking failure |
|---|---|---|---|---|
| 1. Treasury month-end index buying | Pass | Pass | Pass (date fully; size in part) | About 6.5 to 10 years to confirm |
| 2. Term closed-end fund liquidation | Weak | **Fail** | Pass | Payer is voluntary; gap mostly fees and risk |

## 1. Treasury month-end index buying

- **Mechanism.** Bond indices reset on the last business day. Old bonds drop out and new longer ones enter, so index duration rises by about
  0.08 years a month. Trackers must buy duration near the index pricing time.
- **Who pays.** Holders of index-tracking bond funds, and insurers and pensions run against the index. They buy at a temporarily high price.
- **Why they cannot stop.** Trading at another time creates tracking error, which is what they are judged on. No single fund can move the date.
- **Visible in advance.** The date is known years ahead. Bloomberg publishes extension forecasts before month-end, but on its Terminal; a free
  source was not found.
- **Evidence.**
  - Soebhag, Verwijmeren and Martinetti (SSRN, October 2026; abstract only): duration-scaled futures earn 1.19 bp on the last day against 0.07 bp
    on other days. The effect is stronger with larger extensions, partly reverses, and moved when Bloomberg changed its pricing time.
    That last fact is why this is a mechanism and not a calendar pattern. A secondary summary gives US and German futures, 2003-2024.
  - Hartley and Schwarz (1990-2018; page summary): 10-year notes earned 25 bp over the last three days, Sharpe ratio 0.88 (0.88 to 1.10 across maturities).
- **Strongest argument against.** It is published twice and widely promoted. In 2015-2018 the 10-year two-day effect was 8 bp and not significant.
  Two of the three 2026 authors work at an asset manager.
- **Why it stops.**
  - *Time.* At a true Sharpe ratio of 0.88 to 1.10, 80% power needs about 10.1 to 6.5 years of new months.
  - *Exposure.* Published work already covers 1990-2024. TLT for 2025 to November 2026 is inside the ENG-001-A seal.
  - *Size.* Reading "duration-scaled" as return per year of duration, a 10-year future (about 6 years) earns about 7 bp a month, or 0.86% a year
    before costs. On $3,000 unlevered that is about $26 a year.
- **What would change this.** The effect peaks at the pricing time, so a short window around it may be much cleaner than a full day.
  Reconsider only if the full paper shows a pre-pricing window with an annual Sharpe ratio of at least 2.0 **after costs**. That would cut
  confirmation to about 2 years. This threshold is set before reading the paper.
- **Cheapest falsification.** Read the 60-page paper. No data needed.

## 2. Term closed-end fund liquidation

- **Mechanism.** Some funds must liquidate, or offer to buy shares, at asset value by a fixed date. A discount today should close by then.
- **Who pays.** Holders who sell at a discount before the date.
- **Why they cannot stop: they can.** Waiting removes the loss. They are impatient or need cash. The obligation binds the fund, not the payer.
  This fails the founder's second test.
- **Visible in advance.** Yes. Date, price and asset value are public daily.
- **The obligation is softer than it looks.** Boards can often extend by 6 to 18 months, or convert after a full tender at asset value.
- **Worked example (illustration, not a suggestion).** First Trust High Yield Opportunities 2027: discount 3.10% on 23 December 2026, termination
  about 1 August 2027. Non-interest expenses of 1.91% a year cost about 1.16% by then. That leaves about 1.9% before trading costs, in exchange
  for seven months of leveraged junk-bond risk. Its asset-value return over the last 12 months was -0.93%. The fund has filed a draft plan to
  convert to an ETF at asset value, which needs a shareholder vote; the board can extend the term by up to six months.
- **The market already prices the date.** Four other 2027-2028 term funds found in passing trade at discounts of 2.9% to 4.5%, against a median
  of about 11% for all closed-end funds. These are different days and sources, and not a complete list.
- **Would justify more.** A blind count showing at least 30 terminations since 2015 with a discount above remaining fees plus 1% one year out.
  Not recommended: failing the second test puts it outside this mandate.

## 3. Muni closed-end funds: the earlier candidate now meets its own stop rule

MARKET-RECONNAISSANCE-001-A said: stop for good if the post-2000 January effect, net of the bond index and about 0.5% cost, is below about 1.8%.
The paper (Carrion and Zhang, 2021 working-paper version, read through page summaries) gives index-controlled January effects of 2.04%
(2001-2019) and 2.12% (2007-2019). Net of 0.5%: **1.54% and 1.62%. Both are below 1.8%.**

- The mechanism is well supported. ETFs, which can be arbitraged, show 0.10% (not significant). Funds with worse returns to September gain more in January.
- The rule was about whether one January a year can prove it, not whether it exists. That has not changed.
- The loss-fund subset may show a larger effect. Switching to it now would be a rescue after seeing the result, so I am not proposing it.
- **Recommended: record it as STOP on its own rule.** Founder's decision.

## 4. Rejected

| Candidate | Reason |
|---|---|
| Pension stock/bond rebalancing | Strong payer and constraint, but parked as MARKET-CAMPAIGN P3 (about 9.5 years to confirm). Not reopened |
| Leveraged-ETF closing flows | Parked with STOP as MARKET-LEVERAGE-FEEDBACK. Not reopened |
| Treasury auctions | Average pressure fell to 0.56 bp of yield in 2015-2024, from 1.32 bp in 2007-2014 |
| Index additions and deletions | Effect largely gone since 2010 |
| Bonds downgraded to junk | Real forced sellers, but bond-level prices are not freely usable here, and a fund wrapper is mostly credit risk |
| Closed-end fund rights offerings | Holders do pay: premiums turn into discounts. Capturing it needs shorting; otherwise it is only a reason to avoid |

## 5. What the pattern says

The constraint that makes a flow predictable also puts it on a public calendar. That makes it rare (monthly or yearly), visible to better-equipped
traders, or both. The three founder tests find real mechanisms. They do not find ones that can be confirmed or captured at this scale.
Two additions are proposed for any future screen: **(4) why better-funded traders have not already taken it, and (5) how many independent events arrive each year.**

## 6. Limits

- Bounded search. NONE here does not mean no such advantage exists.
- Most papers were read as abstracts or page summaries, not in full.
- Power figures assume independent months and a constant effect. Costs were not measured.
- A December 2026 article on current month-end profits was found and **not opened**, because it may report sealed TLT outcomes.

## Sources

- Soebhag, Verwijmeren and Martinetti: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7601879 ; sample period from https://www.quantseeker.com/p/weekly-research-recap-02f
- Hartley and Schwarz: https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2019/12/17-19.Schwarz.pdf ; futures duration https://www.kristaschwarz.com/EOM.pdf
- Bloomberg index methodology: https://assets.bbhub.io/professional/sites/10/Bloomberg-Index-Publications-Fixed-Income-Index-Methodology.pdf
- Duration extension of 0.08 years: https://www.alphainacademia.com/p/recent-academic-research-de8
- Carrion and Zhang: https://bondcasebriefs.com/wp-content/uploads/2021/08/SSRN-id3907044.pdf
- Term fund example: https://www.cefconnect.com/fund/FTHY ; https://www.sec.gov/Archives/edgar/data/1517936/000144554626009738/fthy_n14.htm
- Other discounts: https://cefexplorer.com/cefs ; https://www.virtus.com/our-products/individual-investors/closed-end-funds ; https://smarterdividends.com/closed-end-funds
- Term extensions: https://www.rivernorth.com/cefs/
- Auctions: https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr1188.pdf
- Index effect: https://www.nber.org/system/files/working_papers/w30748/w30748.pdf
- Rights offerings: https://econpapers.repec.org/RePEc:cup:jfinqa:v:37:y:2002:i:02:p:177-200_00
- Prior packets: MARKET-RECONNAISSANCE-001-A 4ec56b7; MARKET-CAMPAIGN-001-A 33372fa; MARKET-LEVERAGE-FEEDBACK-001-A e6a66e6; EFD-001-A a3213cb

All existing STOPs, HOLDs, parked items and the ENG-001-A seal are preserved. **Activation NONE. STOP.**
