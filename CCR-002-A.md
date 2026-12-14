# Subutai | CCR-002-A | Independent confirmation feasibility for the CCR-001-E up-move lead | Claude | Verdict: STOP (confirmation), one optional falsification

Documentary and mathematical assessment only. No acquisition, implementation, rerun, broker access or execution. HFX-001 economic STOP preserved. Activation NONE.

**Inputs.** The CCR-001-E figures as relayed in the CCR-002-A dispatch:
- official verdict INCONCLUSIVE;
- up-move conditional difference D₊ = +84.726 bp, 95% CI [42.379, 125.078], bootstrap p 0.0002, from 162 E₊ and 379 O₊ events, 2022–2025;
- replication 2017–2021: −15.612 bp.

No CCR-001-E output is published on any branch. Claude has not seen `results.json` and reproduced nothing. Arithmetic is from Claude Science run `run_jmkhdhrt9t6kcddweapqacky9n`.

## Key identity (why the lead is not what it looks like)
With the frozen definitions:
- G is aligned: G = d·r.
- D₊ = mean(G | E₊) − mean(G | O₊), and D₋ is the same for down events.
- The primary statistic is **Δ = B(E) − B(O) = ½(D₊ + D₋)**.

Now define the sign-agnostic raw-return gap **M = ½(D₊ − D₋)**: after abnormal versus ordinary hours, the mean raw 24 h return, averaged over both signs. Then **D₊ = Δ + M** exactly.

- Δ is the directional (continuation) component. CCR-001-E found it INCONCLUSIVE, with a CI that includes 0.
- So the reported +84.7 bp is mostly M: BTC rose more in the 24 h after abnormal hours of *either* sign than after ordinary hours. That is not directional continuation.
- M is exactly what **time-varying drift** produces. Abnormal hours cluster in high-volatility trending months, while ordinary events are drawn from calmer periods (the 24 h aftermath exclusion moves them further away). The drift-balanced estimator was built to cancel constant drift; splitting by sign undoes that, and time-varying drift was never cancelled.

## 1. Unexposed historical evidence
| Segment | Exposure | Plausible E₊ count* | Usable for confirmation? |
|---|---|---|---|
| Coinbase BTC-USD 2017–2025 | Fully exposed (CCR-001-E) | — | No |
| 2026-01 to 2026-06 | Not analysed by Sentinel; designers' general knowledge only | about 20 | **Too few.** At least 79 are needed even if the observed effect were true (§3) |
| 2026-07 to 2026-11 | Partly exposed: E21/E22 picks including BTC (Jul–Oct); HFX-001 magnitudes (Sep–Nov) | about 17 | Not clean |
| 2026-12 to date | Not exposed | about 1–2 | Negligible |
| Coinbase BTC-USD 2015–2016 | Not analysed; thin early market, outages | about 70–80 if the rate held | **Not a confirmation.** It is a different regime, and 2017–2021 already gave the opposite sign. It cannot confirm an effect specific to 2022–2025 |

*At the 2022–2025 rate of 3.375 E₊ per month, an assumption.

**Answer: no adequate unexposed evidence remains.**

## 2. Cross-venue and cross-instrument replication
- **Other BTC venues** (Binance, Kraken, Bitstamp): linked by arbitrage, with near-identical hourly returns and nearly the same event sets.
  - Effective independent series: K/(1 + (K − 1)ρ). That is 1.01 for K = 2–4 at ρ = 0.99, and 1.03–1.04 at ρ = 0.95.
  - This checks data artifacts specific to one venue. It is not corroboration.
- **ETH, SOL and other instruments:** a common market factor (ρ around 0.8 gives 1.11–1.18 effective series for K = 2–4). Abnormal hours coincide across instruments. Each new instrument also adds comparisons.
- **Answer: no meaningful corroboration.** At most a robustness note.

## 3. Observations and waiting time for powered confirmation
- **Basis:** the CI implies SE ≈ 21.1 bp at n = 162 (z ≈ 4.0). Two-sided α = 0.05, power 0.80. SE is assumed to scale with 1/√n and the rate is 3.375 E₊ per month.

| Assumed true D₊ | E₊ needed | Prospective wait |
|---|---|---|
| 84.7 bp (face value) | about 79 | about 1.9 years |
| 63.5 bp (25% winner's-curse shrinkage) | about 140 | about 3.5 years |
| 50 bp | about 226 | about 5.6 years |
| 42.4 bp (CI lower bound) | about 315 | about 7.8 years |
| 30 bp | about 629 | about 15.5 years |

- **Why face value is unrealistic:** the estimate is the strongest cell chosen after the fact, and the replication period has the opposite sign. A realistic plan is **5–8 years** of forward data for an effect that may be near zero.

## 4. Directional asymmetry versus subgroup selection
**Not distinguishable with this design.** By the identity, the apparent asymmetry *is* the sign-agnostic gap M plus an inconclusive Δ. To tell them apart would need:
- (a) a pre-registered test of the sign interaction (Δ against M);
- (b) a time-matched baseline, with ordinary events taken from the same calendar week or month as each abnormal event.

Neither was frozen in CCR-001-B-C2.

## 5. Could the lead come from construction, baseline choice or multiple comparisons?
**Plausibly, yes, on all three.**
- **Construction:** the sign split removes the drift balancing (identity above).
- **Baseline choice:** the O-aftermath exclusion samples ordinary events from calmer regimes than abnormal ones, which builds a regime difference into E₊ − O₊.
- **Multiple comparisons:**
  - The lead is the most extreme of the exploratory cells: the driver lists 95 p-fields across horizons, years, terciles and sign cells.
  - p = 0.0002 is the bootstrap's resolution floor (one replicate out of 10,000 on one side). It nominally passes Bonferroni (0.000526), but the cells are correlated and this one was chosen after the fact.
  - A 48-month block bootstrap does not capture dependence on the scale of regimes (bull and bear runs last 6–18 months), so the SE is probably understated.
- **Replication:** 2017–2021 gives −15.6 bp, the opposite sign.

## 6. Smallest defensible falsification test (optional; descriptive; falsification only)
Neither test can confirm the lead.

- **F1, documentary only, no rerun:** read Δ, D₋, and the conditional means by sign from the existing CCR-001-E `results.json`, and report M = ½(D₊ − D₋).
  - The rule is set now, before Claude sees the values: if M ≥ ½·D₊ (at least half the lead is sign-agnostic), the directional reading is **falsified**.
  - The identity already implies this unless Δ ≥ 42.4 bp, which INCONCLUSIVE makes unlikely.
- **F2, needs separate authorization; exposed data; descriptive:** recompute M and D₊ on 2022–2025 with a **time-matched baseline**, using ordinary events from the same calendar month as each abnormal event. The event definition, 15-minute delay and 24 h horizon are unchanged, and no filters, horizons or tuning are added.
  - If D₊ falls inside ±½ its original value, or its CI includes 0, the lead is attributed to drift timing and **closed**.
  - F2 can only falsify. It uses exposed data.

## Verdict
**STOP** for confirmatory pursuit of the up-move asymmetry:
- it cannot be told apart from drift timing and subgroup selection;
- no adequate unexposed data remains;
- other venues and instruments add essentially no independent evidence;
- powered prospective confirmation needs roughly 2–8 years;
- the HFX-001 STOP removes any economic purpose.

**Recommended:** run F1 as closure documentation, at zero cost. F2 only if the founder wants an explicit falsification on record.

**If the founder still wants to keep it open:** the only defensible route is a low-cost *register-and-wait* protocol. Freeze D₊ and the Δ-versus-M interaction now, with a time-matched secondary baseline and a single analysis at a pre-stated event count of 226 or more. It is not an active research program.
