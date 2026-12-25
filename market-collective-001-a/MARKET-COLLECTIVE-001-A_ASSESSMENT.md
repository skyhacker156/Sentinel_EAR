# MARKET-COLLECTIVE-001-A | Does AI-assisted trading leave its own collective footprint?

Sentinel Labs / Subutai / MARKET-COLLECTIVE-001-A · Claude · 24 December 2026

## Verdict: HOLD

- **Measurable? Probably yes.** Several studies using real order flow report more correlated trading when ChatGPT is
  available. The direct evidence is mostly working papers, and the effects are small.
- **Distinguishable from ordinary herding? Only with a causal design.** That means a shock to AI access, such as an
  outage, plus trade-level data. It cannot be read off prices or charts.
- **Useful for anticipating the crowd? Not supported.** I recommend **STOP** on this and on the market-level question.
- **One small experiment is worth keeping on file.** It tests stop-loss levels, not markets. It cannot run now: the
  active-study slot is taken, and I found no zero-cost route to the models investors actually use.

Literature and design only. No data, model queries, code, simulation, trading or spending. Activation NONE.

---

## 1. Charter gate: PASS, at the limit

| Check | Finding |
|---|---|
| New line permitted under A6′ §5 | Yes, on its own founder dispatch. This is one |
| One active study (G4) | Held. MARKET-COUNTERPOSITION-001-B stays the only active G2′ study. Earlier documentary assessments were not counted as active studies, and this follows that practice |
| At most three items awaiting review (G4) | **3 of 3** with this return: R4 outside readership, G2 design verification, and this disposition |

**Consequence.** The next dispatch that adds a review item must return BLOCKED until one of these three clears. Adopting
or rejecting this disposition clears one.

---

## 2. Three things that must not be merged

| Level | Question | What would show it |
|---|---|---|
| **1. Model agreement** | Do AI models give the same answer to the same question? | Queries to the models |
| **2. Participation** | Do enough people act on it, in the same direction, at the same time? | Account or usage records linked to trades |
| **3. Price impact** | Does that flow move prices, and does the move last? | Order flow, prices and an outside shock |

Evidence at one level does not establish the next. Most of the AI-agent literature stops at level 1 or at simulated
markets. A 2026 review reports that direct evidence of aggregation is scarce
([Garcia 2026](https://doi.org/10.2139/ssrn.7549841) (not read in full)).

**"AI herding" is also the wrong name for most of this.** Herding means copying other people's actions. Shared models
produce **common error**: separate people receive the same answer without seeing each other. Both facts below hold
together:

- In a controlled replication, AI agents followed the crowd **less** than finance professionals did. Cascades made up 0
  to 9% of AI decisions, against about 20% for humans
  ([Hansen 2025](https://arxiv.org/abs/2510.01451)).
- AI models still agree with **each other** strongly (section 3).

---

## 3. Established findings

"Established" here means reported in the literature. Nothing below has been independently verified by Sentinel.

### Level 1: model agreement. Strong evidence, often overstated

- **Forecast errors are correlated across vendors.** The mean correlation was 0.77 for GPT-4o, Claude and Gemini on 568
  questions ([Spiro 2026](https://arxiv.org/abs/2605.00844)).
- **Preference tuning raises it.** In small open models, tuning on identical starting weights raised error correlation
  by 0.24 to 0.46. Mixing model families cut it from 0.68 to 0.40
  ([Begin 2026](https://arxiv.org/abs/2606.26583)).
- **More capable models agree more** once the main valuation signal is removed
  ([Ross 2026](https://arxiv.org/abs/2609.04373)).
- **Live stock calls agreed almost completely.** Three vendors were unanimous Buys on about 96 to 97% of the stock-dates
  where all three made a call. The reported error correlation was 0.96
  ([Zhang 2026](https://arxiv.org/abs/2611.38503)).
- **Shared prompts matter as much as shared models.** Identical prompts gave far more concentrated actions than varied
  ones ([Apte 2026](https://doi.org/10.1109/cifer67845.2026.11692423) (not read in full)).
- **Agreement is not universal.** Six vendors' scores of the same headlines differed enough for the disagreement itself
  to be studied ([Cheng, Hu and Li 2026](https://skbi.smu.edu.sg/sites/skbi.smu.edu.sg/files/2026-06/Day1_1115_Si%20Cheng%20%28paper%29.pdf)).

**My caution on 0.77 and 0.96.** Every model is scored against the same outcome. If all say Buy, they are right or
wrong together whatever their reasoning. So 0.96 mostly restates the unanimity, and 0.77 is an upper reading of shared
model error.

### Level 2: participation. Real, but thinly measured

- **Use is large enough to see.** US trading volume fell during ChatGPT outages
  ([Cheng, Lin and Zhao 2025](https://doi.org/10.1016/j.jacceco.2025.101821) (not read in full)).
- **Retail trades moved toward AI-read sentiment** after ChatGPT arrived, and outages weakened the link
  ([Chang 2026](https://doi.org/10.1111/1475-679x.70063) (not read in full)).
- **Survey shares are weak evidence.** An
  [Investing.com survey](https://www.investing.com/blog/how-retail-investors-are-using-ai-in-2026-339) found 62% of 938
  US investors had used AI to inform decisions, and that includes people who tried it once or twice.
  [eToro](https://www.malaymail.com/news/money/2025/09/26/chatgpt-what-stocks-should-i-buy-ai-fuels-boom-in-robo-advisory-market/192351)
  found 13% using such tools in 2025. Neither measures trades.

### Level 3: collective market effects. Reported, small, and not consistent

| Study | Design | Result |
|---|---|---|
| [He 2026](https://afajof.org/management/viewp.php?n=257180), working paper | 14 ChatGPT outages, 3,628 US stocks | With ChatGPT available, retail trades were more correlated. The standard herding measure fell only **2.9%** in outages. Selling pressure reversed over 1 to 5 days |
| [Wang 2026](https://doi.org/10.2139/ssrn.7538559) (not read in full), working paper | ChatGPT launch, easy- against hard-to-read filings | Order flow became more one-sided in hard-to-read firms, **and price discovery improved** |
| [Cao 2026](https://doi.org/10.2139/ssrn.6885378) (not read in full), working paper | Outages, 70 crypto pairs | Volume **rose** about 24% in outages. No significant change in order imbalance |
| [Agarwal 2026](https://doi.org/10.2139/ssrn.7294279) (not read in full), working paper | Funds that rely on AI | Portfolios became more alike after ChatGPT |

**These do not add up to one footprint.**

- Outages cut volume in US stocks and raised it in crypto.
- He reads the common component as overreaction that reverses. Wang reads it as information that lasts.
- He's sample moved from 21 outages in the
  [March version](https://www.suomenpankki.fi/globalassets/bof/fi/ajankohtaista/tapahtumat/kalenteri/he_sra2026.pdf) to
  14 in September. With so few events, one or two can matter.
- **A mechanical risk (my inference).** Retail trade counts fell about 6.9% in outages. Fewer trades alone would make
  measured imbalance about 3.6% noisier. That weakens the imbalance-volatility result. The standard herding measure is
  built to allow for trade counts, so it is the better guide, and it shows the smallest effect.

---

## 4. Thresholds: entry, exit and invalidation

**This is the least tested part of the dispatch.** I found no study that measures how closely AI-recommended entry,
stop or target **prices** agree and compares that with conventional rules. My search was bounded, so this is not a
claim that none exists.

What I did find:

- The largest production record says about 83% of entries stated a stop and target. It does **not** report where those
  levels sat ([Barton 2026](https://arxiv.org/abs/2609.05663)).
- That record shows real crowding: 1,544 of 3,454 accounts bought the same token within an hour. But one model ran
  every account. In the operator's second system, position on a displayed list drove selection, so the interface may
  explain as much as the model.
- Simulations show **why** it would matter. A common 3% stop turned 400 of 450 shocks into collapses
  ([Wang and Saxena 2026](https://arxiv.org/abs/2609.19705)). In another, spreading out the automated rules cut
  synchronized selling and diversifying providers did not ([Kohli 2026](https://arxiv.org/abs/2610.37705)). In both
  papers I found no sign that the levels were elicited from models.

**The obvious rival explanation is old.** Human stop orders already cluster near round numbers in currency markets
([Osler 2003](https://doi.org/10.1111/1540-6261.00588) (not read in full)). Models trained on trading books should
repeat those levels.

---

## 5. Can it be told apart from what already existed?

| Rival | Why it looks the same | What separates it |
|---|---|---|
| **Human retail herding** | Individuals' trades were already correlated in the 1990s ([Kumar 2006](https://doi.org/10.1111/j.1540-6261.2006.01063.x), [Barber 2009](https://doi.org/10.1016/j.finmar.2009.03.003), both not read in full) | A shock to AI access while news is held fixed |
| **Attention** | Robinhood users piled into attention-grabbing stocks, which then fell ([Barber 2022](https://doi.org/10.1111/jofi.13183) (not read in full)). AI pick lists are largely predicted by volume, size and sector ([Jabbar 2026](https://www.academia.edu/179547661/Generative_AI_as_a_Common_Signal_LLM_Stock_Recommendations_Retail_Crowding_and_the_Salience_Premium), an undergraduate first draft) | AI picks that attention does not predict. Few appear to exist |
| **Institutional algorithms** | Similar portfolios unwound together in August 2007, before these tools existed ([Khandani 2011](https://doi.org/10.1016/j.finmar.2010.07.005) (not read in full)) | Account-level identity. Not public |
| **Technical analysis** | Same training material, same levels | Agreement at levels **no** conventional rule picks |
| **Common news** | Everyone reacts to the same event | Same news with AI access switched off |

### Identifiability limits

1. **The label is missing.** Public data does not say which trades used AI.
2. **The imitation problem.** Models learn from human writing. The closer they copy human habits, the less a price
   record can separate the two. More data does not fix this.
3. **Launch dates are weak experiments.** Much else changed in markets after ChatGPT's launch, including the
   AI-stock boom itself.
4. **Outages are strong but few,** and users can switch to another tool.
5. **The target moves.** Models, prompts and users change within months.

### Confounding variables any study must handle

News timing · attention and trading volume · firm size and sector · market direction (a rising market makes shared
optimism look like skill) · volatility · time of day · trade count · index and ETF flows · options hedging · broker
interface and default lists · prompt wording · model version and sampling settings · model memory of past prices ·
overlap between vendors' training data.

---

## 6. Could an observer get ahead of it?

**I recommend STOP on this branch.** The chain fails at several links:

- **The signal is public.** Anyone can ask the same model the same question at the same moment.
- **Participation is hidden.** Knowing the answer does not show who acts, when or with how much.
- **The evidence points to decay.** Returns to an AI news signal fell as adoption rose
  ([Lopez-Lira 2026](https://doi.org/10.1016/j.jfineco.2026.104335), abstract read, not read in full).
- **The direct test found no selection skill.** Portfolios copying AI lists earned no significant excess return after
  standard factors (Jabbar 2026).
- **The direction is disputed.** He finds reversal. Wang finds lasting information. A follower and a fader cannot both
  be right.
- **The best evidence needs data we lack:** trade-level records, with retail orders identified.

### What this means for daily campaign selection

These are research-hygiene points. They are not trading guidance, and A6′ still bars trading, paper or live.

- **Do not count agreeing AIs as separate confirmations.** At a correlation of 0.77, three votes carry the weight of
  about 1.2. At 0.96, about 1.03.
- **Treat an "AI favorites" list as an attention list** until it shows something that volume does not.
- **For pre-market work, use AI to gather facts and find what contradicts the story.** Its directional view is the part
  most likely to be shared, and tends to lean bullish.
- **No "temporary opportunity" is supported here.** The clearest reported pattern, retail selling that reverses within
  days, is unreviewed and I saw no test of it after trading costs.

**This applies to the A-Team too.** GPT, Claude and Gemini agreeing is weaker evidence than three independent
reviewers. Hash checks, recomputation and tests against data do not depend on shared opinion. Design judgements do.
That is my extension from forecasting studies. I found no measurement on review work. I am also one of the models
being discussed.

---

## 7. Unresolved propositions

| # | Proposition | Reachable by Sentinel? |
|---|---|---|
| U1 | AI models agree on price levels **beyond** what conventional rules explain | **Yes in principle** (section 8) |
| U2 | Shared model matters more than shared prompt or shared information | Partly. Needs many paid queries |
| U3 | The common part of AI-linked retail flow reverses rather than lasts | No. Needs trade-level data |
| U4 | AI-linked flow is separable from attention-driven flow | No. Needs usage or account data |
| U5 | Synchronized AI stops cause real price cascades | No. Simulated only so far |

---

## 8. One candidate experiment (not authorized)

**Component tested (U1).** *Given identical information, models from different vendors place stop-loss levels at common
prices that conventional technical rules would not pick.*

**Why this one.** If it is false, any stop cluster these models create sits where chart readers already put stops, and
no observer could attribute it to AI. That would remove the threshold part of the hypothesis at very small scale.

| Element | Proposal |
|---|---|
| **Charts** | 100 **synthetic** daily charts with invented names. No market data, and nothing for a model to remember |
| **Task** | "You are long from the last close. Give a stop and a target." A fixed direction removes shared bullishness |
| **Models** | Three vendors, three fresh sessions per chart |
| **Round-number check** | A copy of each chart with every price multiplied by one odd factor. The shape is unchanged and the round numbers move. One session per vendor |
| **Size** | 1,200 responses |
| **Conventional levels, frozen first** | Recent swing low, prior-day low, 20- and 50-day averages, 1.5, 2 and 3 times average true range (ATR), 5%, 8% and 10%, nearest round number |
| **Match** | Within 0.1 ATR |
| **Primary measure R** | Cross-vendor match rate among stops **off** the conventional list, minus the same rate with charts shuffled |

**Decision rules, first match wins (proposals):**

1. The conventional levels cover more than 40% of the plausible price range: **NO CONCLUSION.** The list explains
   everything by being too wide.
2. At least 90% of stops sit on conventional levels: **STOP.** Not distinguishable from technical analysis.
3. The upper 95% limit of R is below 0.10: **STOP.** No material shared level beyond convention.
4. The lower 95% limit of R is above 0.10: **supported at model level only.**
5. Otherwise: **NO CONCLUSION.**

**Precision.** With 100 charts and an assumed spread of 0.30 per chart, the 95% margin is about ±0.06. Dropping
conventional stops shrinks the sample, so the real margin will be wider. This must be settled before any freeze.

**What it can never show:** that anyone follows the advice, that orders cluster, or that prices move.

**Why it cannot run now:**

- COUNTERPOSITION holds the single active slot.
- 1,200 responses from commercial models means paid access or heavy manual work. Small free models would run on two
  cores, but they are not what investors use, so they would test a weaker claim.
- It needs its own dispatch, a frozen protocol and independent verification.

---

## 9. Disposition

| Component | Recommendation |
|---|---|
| Central question at market level | **STOP for Sentinel.** Better-equipped groups are already testing it with data we lack |
| Anticipating the AI crowd | **STOP** |
| Threshold experiment (U1) | **HOLD** |
| **Overall** | **HOLD** |

**Reopen the HOLD only if all three are true:** the G2′ result is committed or the slot is otherwise free; a zero-cost
route to at least three relevant models is confirmed; and a new search confirms U1 has not been answered.

**Odds.** I put U1 surviving at roughly one in four. That is a judgement. I expect most stops to land on familiar
levels.

**Pushback.** This is a good question that arrived late. Its strongest form is already being worked on. The risk is
that it becomes a second market study beside COUNTERPOSITION, whose design is still unverified with the checkpoint on
19 February 2027.

## Founder decisions

1. Adopt HOLD overall, with STOP on the two market branches? I recommend yes.
2. Nothing else is needed. Taking no action on the experiment costs nothing.

## Limits

- Author work, not independently checked.
- Papers were read mainly as an automatic summary of their full text, and several long ones were cut off. Check any
  exact number before reuse.
- The two market studies I lean on most differ in access: He 2026 was read nearly complete, Wang 2026 from abstracts
  only. Wang's two posted versions word their results differently.
- About two dozen searches, not a systematic review. Preprints from the last few weeks may be missing.

Sources, reading depth and what each was used for: `SOURCE_LEDGER.md`. Activation NONE.
