# MARKET-INTERPRETATION-001-A | Does a headline-to-full-text interpretation gap predict later adjustment?

Exploratory theory and literature assessment, 25 December 2026. No data acquired, model scoring, returns, trading or expenditure. Version D
untouched. **Activation NONE.**

## Disposition

| Item | Return |
|---|---|
| **General interpretation gap** (AI reads the headline, then the full text; use the difference) | **STOP** |
| **Omitted adverse fact** (the body contains a material negative that the headline leaves out) | **HOLD**, behind the insider-footnote count |

1. **The idea is reasonable but crowded.** Its core mechanism was tested in 2018, and a December 2026 paper scores full releases with
   features of this kind.
2. **The gap adds no new linear information.** It is the full-text score minus the headline score. Once both are in a model, their
   difference is redundant.
3. **It may be mostly noise.** From published correlations, I estimate that between about 30% and 68% of the gap's variation would be
   repeatable across AI models.
4. **It measures models, not the market.** What investors collectively understood first is not observed.

## 1. What is already known

**Limited attention and drift**
- Theory: investors with limited attention misprice information that is public but not salient
  ([Hirshleifer and Teoh 2003](https://doi.org/10.1016/j.jacceco.2003.10.002), not read in full).
- Reaction to Friday earnings news is slower ([DellaVigna and Pollet 2009](https://doi.org/10.1111/j.1540-6261.2009.01447.x), not read in full).
- Prices drift for up to 12 months after 10-K filings, more so for complex firms
  ([You and Zhang 2008](https://doi.org/10.1007/s11142-008-9083-2), not read in full).
- **Closest ancestor:** more numbers in an earnings headline go with a stronger first reaction and a later *reversal*, and managers choose
  headlines strategically ([Huang, Nekrasov and Teoh 2018](https://doi.org/10.2308/accr-52010), not read in full).

**AI reading of disclosures**

| Study | What it does | Consequence here |
|---|---|---|
| [Chen, Kelly and Xiu, Dec 2026](https://arxiv.org/pdf/2612.17923) | 420 AI-scored features of about 120,000 full earnings releases. Text predicts 60-day drift beyond earnings surprise and first reaction. The design prompt lists "headline-body inconsistency" and "buried adverse details" | Full text already works without a gap. I found no separate result for the inconsistency feature |
| [Bhagwat et al.](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5375473) (excerpts only) | AI investor personas read headlines. Checks headline against full text on *Wall Street Journal* articles: **correlation 0.53** | Headline-versus-full comparison has been done, as a robustness check |
| [Cheng, Lin and Hu 2026](https://skbi.smu.edu.sg/sites/skbi.smu.edu.sg/files/2026-06/Day1_1115_Si%20Cheng%20(paper).pdf) | Disagreement across time horizons in AI headline scores goes with more drift in small firms | Model disagreement is already a proposed predictor |
| [Press release versus conference call, 2026](https://arxiv.org/pdf/2610.04094) | Press-release tone tends to reverse; call content continues. Mainly microcaps | The nearest "early versus fuller" result; the aggregate effect is absent outside microcaps |
| [LLM trading agents, 2026](https://arxiv.org/pdf/2611.22177) (excerpts only) | Five models, 598 announcements: none beat simple rules; the gains came from memorized outcomes | Direct warning about apparent AI edges |

**Remaining gap in the literature:** I found no study whose main variable is the signed headline-to-full-text difference for the *same* corporate
release, tested against later adjustment. That is a narrow opening, not an untouched question. The search was bounded.

## 2. Can the variable be defined? Yes, but weakly.

H = score from the headline alone; F = score from the full release, same model, prompt and scale. **Gap = F − H.**

**It is not new information.** Any linear model with F and H already contains F − H. The testable content is a pattern of signs: with both
included, later adjustment should load **positively on F and negatively on H**. That is a restriction on two sentiment scores. A distinct
effect needs a *nonlinear* claim, for example that only sign flips matter.

**Its reliability is poor by construction.** Noise adds when two scores are subtracted, while what they share cancels. With equal variances:

> reliability of the gap = (score reliability − headline/full correlation) ÷ (1 − headline/full correlation)

| Agreement between models on one score | Repeatable share of the gap, at correlation 0.53 |
|---|---|
| 0.67 (two models on headlines, Bhagwat et al.) | **0.30** |
| 0.85 (sentiment on earnings calls, [Boustanifar and Mansouri 2026](https://arxiv.org/pdf/2609.31013)) | **0.68** |
| 0.86 | 0.70, the usual minimum |

These figures come from news articles, headlines and calls, not press releases, so this is a planning estimate. Averaging several models
raises reliability but also averages away differences that might matter.

## 3. Beyond sentiment, surprise and complexity?

**Not established, and unlikely in the simple form.** Four things can produce a gap without any misreading by investors:

- **Surprise:** a headline states a level ("record revenue"); the body shows it missed expectations. That is ordinary earnings surprise.
- **Complexity:** longer releases move further from any headline.
- **Headline style:** neutral headlines ("Company reports third-quarter results") make the gap equal to full-text sentiment.
- **Managerial choice:** firms that spin headlines differ in other ways.

A valid claim would need all four controlled, plus the first price reaction.

## 4. Is collective interpretation identifiable? No.

| Quantity | Observable? |
|---|---|
| Headline and full text | Yes |
| What one model says about each | Yes |
| How far models differ | Yes |
| What investors read, or understood | **No** |
| The first price move | Yes, but it mixes interpretation, risk, liquidity and trading by machines that read everything at once |

"Initial" is also doubtful as a time label. The headline and body are released together, so the headline is a *shorter* reading, not
necessarily an *earlier* one. Persona studies compare their output with surveys and trading, which supports a correlation, not
identification. **This dispatch can support statements about text and models only.** No MARKET-COLLECTIVE question is reopened.

## 5. Leakage and prospective requirements

- Models recall outcomes from before their training cutoff. Instructions to ignore them fail, and hiding names and dates often fails because
  models reconstruct them ([Lopez-Lira, Tang and Zhu 2025](https://arxiv.org/html/2504.14765v2), not read in full).
- Full text carries more identifying detail than a headline. **Leakage therefore contaminates F more than H, and enters the gap itself.**
- A credible test uses only releases dated after every model's cutoff; fixes model versions, prompts and scale in advance; and stores hashed,
  timestamped scores before later prices exist. Hosted models can change or be retired, so a fixed local model is safer.

## 6. Cheap falsification test, without returns

*Described only. It needs separate authorization: it would acquire public filings and run models.*

1. Take 200 earnings releases from SEC filings, all dated after the models' cutoffs, chosen by a fixed random rule.
2. Score headline alone and full text with three models and two equivalent prompts.
3. **Stop if any one holds:**
   - agreement between models on the gap is below **0.70**;
   - swapping the prompt changes the gap's sign in more than **20%** of non-neutral cases;
   - full-text score, headline neutrality, length and earnings surprise together explain more than **80%** of the gap.
4. Separately, two blinded readers check 50 releases for an adverse fact in the body that the headline omits. **Stop that branch** if they agree
   poorly (kappa below 0.70) or fewer than **5%** of releases qualify.

The cutoffs are judgment calls, fixed here before any data. Passing would show the variable is measurable, not that it predicts anything.

## 7. Strongest surviving proposition

> **When a release contains a material adverse fact that its headline omits, later adjustment is more negative than for releases with the same
> earnings surprise and full-text tone whose headline discloses such a fact.**

- **Better than the general gap:** it asks a factual question a person can check by pointing to the sentence. Examples: a guidance cut, going-concern
  doubt, a restatement, a covenant breach, new share issuance.
- **Falsified if** adjustment does not differ after those controls.
- **Practical use even without a price effect:** a flag that says "the headline left this out" helps anyone reading releases.
- **Weak points:** headline omission is close to known strategic-disclosure results; "material" needs strict rules; severe cases may be rare;
  negative follow-through is hard for a long-only trader to use.

## 8. Against the insider-purchase footnote proposal

| | Interpretation gap | Omitted adverse fact | Insider-purchase footnotes |
|---|---|---|---|
| What is measured | Difference of two opinions | A fact, with judgment on materiality | Mostly a fact: was the purchase a real choice? |
| Ground truth | None | Checkable sentence | Checkable sentence, plus codes and plan flags |
| Leakage risk | High | Moderate | Low for classification |
| Free structured data | Text must be gathered and parsed | Same | [SEC quarterly data sets](https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets) |
| Prior work | Crowded | Close neighbors | Done for *sales* ([Amel-Zadeh, Faasse and Lotz 2016](https://doi.org/10.2139/ssrn.2877123), not read in full); I found none for purchases |
| Fits a long-only solo trader | Partly | Poorly | Yes |
| First check | Models, 200 releases | Human reading | A count |
| Main threat | Noise | Rarity | Too few non-voluntary purchases; weak base signal |

**The footnote proposal is stronger.** Its label is closer to a fact, its first check is a count, and it can fail in one session. Its potential
is still modest: the pooled effect of insider purchases in large companies looks small.

## 9. Recommendation

1. **STOP** the general interpretation gap.
2. If one of these lines gets the next slot, choose the **insider-footnote count**.
3. Keep the omitted-adverse-fact flag on **HOLD** as a reading aid first and a market hypothesis second.
4. Version D goes first. Nothing here is activated.

## 10. Limits

Papers marked "not read in full" or "excerpts only" rest on abstracts or search excerpts. The rest were read as an automatic summary, some cut
short; check exact figures before reuse. For Chen, Kelly and Xiu I saw the design prompt but not the full question list, so a result on headline
inconsistency may exist that I did not see. An often-cited paper on AI summaries of disclosures ("Bloated Disclosures") is marked withdrawn on
arXiv and is not relied on. Most AI papers cited are unrefereed.

**STOP.**
