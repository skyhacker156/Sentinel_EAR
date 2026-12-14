# ABS-001-A: asymmetric opportunity rejection (selective abstention) | Verdict: STOP

Claude, 2026-12-13. Documentary and mathematical only. No implementation, performance screening, acquisition, optimization or execution. All holds preserved, including the HFX-001 economic STOP. Activation NONE.

## Bottom line

Asymmetric rejection is real in one documented place: **momentum crashes are partly forecastable**, while momentum gains are not comparably so. But the post-publication sample contains almost no rejection events, so it cannot be tested affordably and falsifiably. Everywhere else, "abstaining from unfavourable opportunities" on a long-only stream is **market timing**. Market timing either fails out of sample, or survives only through volatility and trend rules that Sentinel already has (MER-001, parked) or has already designed (ECC-002-A, which *is* a selective-abstention rule with an exposure-matched control). No experiment meets all the stated constraints without duplicating ECC-002-A.

## 1. Literature

- **Selective prediction / reject option.** The reject-option literature began with Chow (1957, 1970), whose Bayesian solutions assume the underlying distributions are fully known. Modern work studies the risk–coverage trade-off (El-Yaniv and Wiener 2010, *JMLR*; Geifman and El-Yaniv 2017, 2019). Its guarantees need the selected subset's error rate to be estimable from i.i.d. data. Financial outcomes are non-stationary, serially dependent and low signal-to-noise, so coverage guarantees from that literature do not transfer.
- **Meta-labeling.** A secondary model filters a primary strategy's false positives (López de Prado 2018; Joubert 2022 and Meyer, Barziy and Joubert 2023, *Journal of Financial Data Science*). Its published empirical support is weak: the supporting studies use synthetic data and simulated trading environments. No independent, pre-registered out-of-sample evaluation on real markets was found.
- **Asymmetric rejection in finance, the documented case.** Momentum strategies suffer infrequent, persistent losing streaks, and these crashes are partly forecastable. They occur in "panic" states, after market declines and when market volatility is high (Daniel and Moskowitz 2016, *JFE*, sample 1927–2013).
  - Relatedly, momentum risk is predictable from its own realized variance (Barroso and Santa-Clara 2015).
  - *This is exactly the asymmetry the dispatch asks about:* bad outcomes are partly identifiable, good ones are not.
- **Long-only abstention as timing.** For a single asset, abstaining from unfavourable months is equivalent to timing that asset. The canonical result is that most equity-premium predictors fail out of sample against the historical mean (Welch and Goyal 2008). The survivors are volatility- and trend-based rules.

## 2. Reproducible, independently defined opportunity streams

The stream must be defined by others, frozen, and free. Selecting it after seeing outcomes is the retrospective selection the dispatch forbids.

| Stream | Free and reproducible | Independent | Retail long-only | Verdict |
|---|---|---|---|---|
| French UMD momentum factor (monthly, 1927–) | Yes | Yes | No (long-short) | Best scientific stream; see §5 |
| French international momentum (1990–) | Yes | Yes | No | Same issues, shorter |
| Chen–Zimmermann open-source predictor portfolios (~200, monthly) | Yes | Yes | No | Factor timing; strongly cross-correlated; retail-irrelevant |
| ECC-002-A trend-timing signals (5 ETFs) | Yes | Yes (Faber's rule) | Yes | Already an abstention rule (cash when below trend) |
| SPY monthly exposure | Yes | Yes | Yes | Rejection = market timing (Welch–Goyal) |
| A discretionary or social-media signal stream | No | No | — | Rejected (REV-001: unverifiable, selected) |

## 3. Does rejection add anything beyond volatility, exposure reduction and risk controls?

For a long-only stream, a rejection rule's effect decomposes into three parts:
1. **Lower average exposure**, which any constant de-leveraging also achieves.
2. **Volatility timing**: the rejected months are the high-volatility months.
3. **True conditional-mean information**: the rejected months have lower *expected* return per unit of risk.

Only part 3 is asymmetric-rejection skill.
- In the momentum case, the panic state is *defined* by high volatility after a decline. Separating part 3 from part 2 requires the volatility-scaled comparator (Barroso–Santa-Clara).
- Daniel–Moskowitz report that a variance-hedged momentum strategy is still unprofitable in bear markets. That suggests part 3 exists in-sample, but this is their in-sample result.
- Prior Sentinel evidence points the other way for a filter built in-house. Track B's conditional-actionability test (trade only when |composite| exceeded its trailing 80th percentile) was underpowered, and its eligible subset was *more* negative and noisier, which does not support a "selective edge".

## 4. Baselines

Both are well defined and cheap:
- **Matched random abstention:** reject the same fraction q of periods at random. Use 10,000 draws for the null distribution; with a block-random variant, the clustering of rejections is preserved.
- **Equal exposure:** hold (1 − q) of the stream constantly.

These were already part of CSL-001's design (arm D, matched random filter) and ECC-002-A's (the 70/30 exposure-matched mix).

## 5. Power, costs and latency

**Power formula.** Let the stream return be *r* (mean μ, SD σ), the rejection rate *q*, and the mean return in rejected periods *m_r*. The filtered stream minus the equal-exposure stream is d_t = (q − R_t)·r_t, where R_t marks a rejection. Then E[d] = q(μ − m_r) and Var(d) ≈ q(1 − q)σ² (under independence; this understates the variance when rejections fall in high-volatility periods). For 80% power at two-sided 5%:

  n ≈ 7.84 · (1 − q) · σ² / [ q · (μ − m_r)² ]

**Momentum crash case** (planning values, *not computed from data*): σ ≈ 4.7%/month, q ≈ 0.10 (bear-state frequency), μ − m_r ≈ 2.6%/month (in-sample magnitude):
- in-sample magnitude: n ≈ 7.84 × 0.9 × 22.1 / (0.1 × 6.76) ≈ **230 months**;
- after an average post-publication decay of about 58% (μ − m_r ≈ 1.1%): n ≈ **1,290 months**.

**Post-publication sample** (2014-01 to 2026-11): **155 months**.
- The decisive problem is that the Daniel–Moskowitz bear-state indicator (trailing 24-month market return negative) has been active in **only a handful of months** since 2014, around early 2020, if at all. With q ≈ 0.01–0.03 instead of 0.10, the required *n* rises roughly 4–10-fold.
- So the post-publication period cannot falsify the claim. A full-sample test (1927–2026) is merely DM's own in-sample result plus 13 years. It is not an independent test.
- **A prospective design** would wait for bear-market states, typically once a decade, so it is not finite on any useful horizon.

**Costs and latency.**
- Monthly UMD abstention means switching a long-short factor on and off. For a retail participant this has no direct instrument. The MTUM ETF (2013–) is long-only, rebalanced semi-annually, and its crash exposure is muted by construction, so it is a different object.
- Monthly manual latency is not binding. Costs are not the constraint; power and practicality are.

## 6. Overlap with prior Sentinel work

| Prior track | Overlap |
|---|---|
| **CSL-001** (closed in its tested scope) | It was a selective-abstention experiment: a Sentinel filter on SMA 20/50 BTC, with a matched random-filter arm. ABS-001 generalizes the same question; the closure stands. |
| **HFX-001** (economic STOP) | At short horizons, costs bind; abstention cannot rescue an unprofitable base stream. Preserved. |
| **MER-001** (BTC volatility ledger, parked) | Volatility forecasting is the component that ABS must beat (§3). Parked by founder; not reopened. |
| **ECC-002-A** (trend timing, operational candidate) | It *is* long-only selective abstention (hold cash when below trend), already designed with the exposure-matched baseline. A retail ABS experiment would duplicate it. |
| **Track B** (four-factor panel, Sept 2026) | The conditional "selective edge" secondary test pointed away from selective-edge hypotheses (§3). |
| **AUG-001** | **Not found** on any Sentinel_EAR branch (searched all remote branches). Overlap cannot be assessed; it may live in another repository (for example Agora-CSL). Founder pointer needed. |

## 7. Candidate considered and rejected

**ABS-001-B (not proposed): post-publication momentum-crash abstention on French UMD.**
- Stream: French UMD.
- Rule: the published Daniel–Moskowitz bear indicator, frozen with no parameter search.
- Baselines: random abstention, equal exposure, volatility-scaled UMD.
- Sample: 2014–2026.
- Rejected because the post-publication sample has too few rejection events to falsify the claim, the full sample is not independent, and the stream is not retail-investable.
- It is the cleanest **scientific reserve** if the founder ever wants an asymmetric-rejection test without a practical claim. It would become testable only after a future bear-market state.

## Verdict: STOP

- **Generic asymmetric rejection, as a selective-abstention capability:** for retail long-only streams it reduces to timing. The valid forms (volatility and trend) are already covered by MER-001 (parked) and ECC-002-A (operational). The invalid forms (generic predictors, in-house filters) have negative or failed evidence (Welch–Goyal; Track B; CSL-001/HFX-001).
- **The one documented asymmetry (momentum crashes):** real, but it cannot be tested falsifiably on independent data within an affordable, finite design, and it is not retail-investable.

No substitute experiment is proposed.

Sources (abstracts and records; none read in full):
- Chow 1970.
- El-Yaniv and Wiener 2010, *JMLR* 11.
- Geifman and El-Yaniv 2017 (arXiv:1705.08500).
- Hendrickx et al., *ML with a Reject Option: a survey* (arXiv:2107.11277).
- López de Prado 2018, *Advances in Financial ML*.
- Joubert 2022, *JFDS* 4(3).
- Meyer, Barziy and Joubert 2023, *JFDS* 5(2).
- Daniel and Moskowitz 2016, *JFE* 122(2), doi:10.1016/j.jfineco.2015.12.002.
- Barroso and Santa-Clara 2015, *JFE*.
- Welch and Goyal 2008, *RFS*.
- McLean and Pontiff 2016, *JF*.

The bear-state frequency after 2014 is from general knowledge of market history, to be confirmed against French market data if this reserve is ever reopened. The power figures are planning arithmetic.
