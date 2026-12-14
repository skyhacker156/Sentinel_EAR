# CAS-001-A: aviation delay propagation at BOS, feasibility | Verdict: REFRAME

Claude, 2026-12-13. Documentary assessment only. No acquisition, implementation or execution. All financial holds preserved (this track has no financial component). Activation NONE.

## Verdict in brief

**The data is excellent:** free, flight-level, with tail numbers, from mandatory reporting. **The primary question as posed is already established.** Buffer size *and* airport congestion are both known determinants of how delay propagates through an aircraft rotation:
- Kafle and Zou (2016) model buffer size, congestion and airport characteristics jointly.
- Brueckner, Czerny and Gaggero study ground and flight buffers.
- A December 2025 preprint combines an "absorption" score with congestion features for prediction.

What remains is narrow but testable cleanly and cheaply:

> **REFRAME (CAS-001-B):** using only information available strictly before the inbound aircraft reaches the gate, does local airport congestion change the **slope** of delay transmission? That is: (i) does it add out-of-sample predictive information about the outbound departure delay beyond the remaining turnaround time, and (ii) is there a congestion level above which turnaround slack stops absorbing delay and the delay amplifies (transmission slope ≥ 1)? Confounding by ATC programmes and weather is handled by a placebo airport and by a pre-specified decomposition.

Part (ii), a regime-shift or threshold test with leakage-proof timing, is the plausibly original element. It is modest, not landmark. It is a good, finite complex-adaptive-systems exercise on real data.

## 1. Data availability

**Source.** BTS *Reporting Carrier On-Time Performance* (1987–present), free bulk monthly download from TranStats. It contains scheduled and actual departure and arrival times, cancelled and diverted flights, taxi-out and taxi-in times, causes of delay and cancellation, air time, and distance.

**The reporting is mandatory.** 14 CFR 234.4 requires, for each flight:
- the **aircraft tail number**;
- CRS scheduled departure and arrival times;
- actual wheels-off and wheels-on times;
- delay minutes attributed to a previous late-arriving aircraft.

**Coverage caveats.**
- Only reporting carriers are included. The reporting threshold was lowered from January 2018, adding regional operators.
- Pre-2018 BOS coverage is therefore incomplete for regional flying, so a post-2018 window is preferred.
- Small commuter operators at BOS are not reported.

**Causal-code change.** Technical Directive #41 (December 2026) adds new causal codes (cancellation E, delay K) under the FAA Reauthorization Act of 2024. Any window crossing that change must not use cause fields as variables. **Choose a window entirely before it.**

## 2. Consecutive aircraft identification

- **Method:** sort each tail number's flights by actual (or, for cancelled flights, scheduled) times. A pair is (inbound to BOS, next outbound from BOS by the same tail).
- **Hazards:**
  - **Aircraft swaps.** The data records the tail that actually flew, so "next flight by this tail" is defined *after the fact*. Swaps are themselves a response to delay, which creates selection. A pair is valid only if the outbound's **scheduled** departure is the tail's next scheduled BOS departure after the inbound's scheduled arrival, and that flight was actually flown by the same tail. Report the swap rate.
  - **Tail data quality:** missing tails, placeholder values (for example blank or "N/A"), and reused registrations. Exclude rather than impute.
  - **Overnight transitions:** exclude pairs whose scheduled ground time crosses an overnight maintenance period (ground time > 4 h is a frozen rule), and handle times after midnight (BTS reports local hhmm with a scheduled-date basis).

## 3. Turnaround mechanics

**Definitions.**
- Scheduled ground time G_s = CRS_DEP(out) − CRS_ARR(in).
- **Remaining turnaround at the prediction point:** R = CRS_DEP(out) − actual gate arrival (in).
- Ground buffer = G_s − minimum turn time. **Minimum turn time is not in BTS.** It depends on aircraft type (joinable from the FAA registry by tail, using a current snapshot) and carrier procedures.

**Pre-registered approach.** Do not estimate a "minimum turn". Condition on R directly, flexibly (splines or 5-minute bins), within carrier. The question is then whether congestion adds information *at equal R*, which is exactly the dispatch's framing.

**Outcome.** Outbound **gate departure delay** (DEP_DELAY). It is *not* wheels-off delay, because taxi-out is mechanically congestion and would make the test circular.

## 4. Congestion measured strictly before the prediction point

**Prediction point t** = actual gate arrival of the inbound flight (minute resolution). The congestion index uses only flights whose relevant event time is ≤ t − 1 minute.

| Index | Definition | Leakage risk |
|---|---|---|
| C1 | Median gate-departure delay of BOS departures that pushed back in [t − 60, t) | Low |
| C2 | Median taxi-out of departures whose wheels-off occurred in [t − 60, t) | Low (completed flights only) |
| C3 | Count of BOS scheduled departures in [t, t + 60) (the schedule is known in advance) | None |
| C4 | Median arrival delay of BOS arrivals gated in [t − 60, t) | Low |

- **Primary index: C1** (one index, frozen). C2–C4 are secondary.
- **Timestamp caveat:** BTS times are recorded and reported by carriers, not independently timestamped. Minute rounding means a ±1-minute guard band, and pre-registration requires the strict inequality.

## 5. Mechanical dependencies and confounding

- **Weather and ATC traffic-management programmes** (ground stops, ground delay programmes, de-icing in Boston winters) raise congestion *and* hold outbound aircraft at the gate directly. Much of any congestion → delay association is this **established operational mechanism**, not adaptive amplification.
  - Mitigation 1: a **placebo congestion index** computed identically at a distant, weather-unrelated airport (pre-specified; for example SAN or PHX) controls for national network state.
  - Mitigation 2: a **pre-specified decomposition** of the outbound delay by BTS cause (carrier, weather, NAS, late-aircraft). The causes are recorded after the fact, so they are used only to interpret results, **never as predictors**.
- **Other confounders:** crew and passenger connections (not in the data; Fleurquin et al. identify these as the main internal driver of spreading), hour and season, carrier operations, and aircraft type.
- **Controls:** carrier × hour-of-day × month fixed effects.

**Causality.** This design yields **predictive association conditional on R**. Causal claims would need exogenous variation in congestion (for example runway-configuration changes or construction closures). They are out of scope and explicitly disclaimed.

## 6. Cancellations, diversions, substitutions and missing data

- **Outbound cancelled:** outcome censored. Report its rate by congestion decile. Primary analysis on flown pairs, with a sensitivity analysis treating cancellation as the worst outcome rank (an ordinal-outcome check).
- **Inbound diverted:** the pair is not formed (the aircraft never reached BOS on time); report counts.
- **Swaps:** handled by the scheduled-sequence rule (§2); report the swap rate by congestion decile, since swaps may rise with congestion and select benign pairs.
- **Missing values in required fields:** exclude, report, and STOP if more than 2% of candidate pairs.

## 7. Literature: established versus open

**Established.**
- Delay propagates through rotations and is absorbed by schedule buffers (AhmadBeygi et al. 2008; Kafle and Zou 2016, doi:10.1016/j.trb.2016.08.012; Brueckner, Czerny and Gaggero 2019/2022, doi:10.2139/ssrn.3468010).
- Kafle and Zou's econometric model includes buffer size, **congestion level** and airport characteristics.
- System-level studies on BTS data model rotation, connectivity and congestion, and find a non-negligible risk of systemic instability under normal operations (Fleurquin, Ramasco and Eguíluz 2013, *Sci. Rep.* 3:1159, doi:10.1038/srep01159).
- Recent prediction work integrates absorption capability with congestion features (arXiv:2512.08197, December 2025).

**Open (the reframed target).**
- **Leakage-proof, strictly real-time** incremental information, rather than in-sample econometric decomposition.
- An explicit **amplification threshold**: whether the transmission slope crosses 1 above a pre-specified congestion level.
- A **placebo-airport control** for network-wide state.
- None of these was found combined in the abstracts reviewed. The full texts were not read, so prior coverage of the threshold question is not excluded.

## 8. Event counts and power (planning only; verify from outcome-free BTS counts)

- **Counts:** BOS handles on the order of 10⁵ reporting-carrier departures a year. Valid same-day turnaround pairs are perhaps 60–70% of those, so about 60,000–90,000 pairs a year.
- **Effective independence:** clustered by day and by weather regime. The effective sample for the congestion effect is closer to the number of days (~365 a year) and hours within days.
- **Inference:** standard errors two-way clustered by date and tail. Out-of-sample evaluation by month blocks.
- **One year is sufficient for main effects.** The threshold test needs enough high-congestion days. Boston's winter storms and summer convective season give tens of such days a year. Use **two consecutive years (24 months)** if the frozen top-decile congestion contains fewer than 30 distinct days in year 1.

## 9. Cross-airport replication

The same file covers all reportable airports, so replication costs nothing extra. **Pre-specify two replication airports** with different congestion structure (for example LGA, slot-constrained, and DEN, large and weather-exposed). Same code, no re-tuning. Replication is part of the classification, not a rescue.

## 10. Minimum affordable experiment (CAS-001-B, if authorized)

- **Data:** BTS Reporting Carrier On-Time monthly files for a fixed 12-month window entirely after January 2018 and before the Technical Directive #41 change (for example calendar 2024), filtered to pairs touching BOS. About 12 public zip files; founder-local or here, if TranStats is reachable.
- **Model (frozen):**
  - DEP_DELAY ~ s(R) + β·C1 + γ·[(ArrDelay − slack)⁺ × C1-decile] + carrier × hour × month fixed effects;
  - plus the placebo index C1_placebo.
- **Primary tests:**
  - **(i) Incremental information:** out-of-sample reduction in mean absolute error from adding C1 to s(R) + fixed effects, with month-block cross-validation (train 8 months, test 4, rolled). The placebo index must *not* deliver a comparable reduction.
  - **(ii) Amplification:** the transmission slope of excess inbound delay in the top C1 decile, against 1. "Excess inbound delay" means the delay remaining after slack, i.e. max(0, −R + minimum turn) proxied by max(0, −R).
- **Classifications:**
  - **SUPPORTED:** (i) out-of-sample MAE reduction > 0 with a block-bootstrap 95% CI excluding 0 and exceeding the placebo, **and** the effect replicates in sign at both replication airports.
  - **BOUNDED NULL:** upper 95% bound on the MAE reduction below 0.25 minutes.
  - **INCONCLUSIVE:** otherwise.
  - **STOP:** swap or missing rates above 2%; a timestamp-leakage audit fails; or any protocol change after data access.
  - **The amplification result (ii) is reported separately:** slope > 1 with CI, or not.
- **Burden:** about 12 public files and one deterministic pipeline (pairing, leakage-proof indices, fixed-effects regression), plus independent verification of the pairing and leakage logic (the CCR pattern).

## Status

**REFRAME → CAS-001-B.** The founder decides whether to freeze it, which data window to use, and whether to authorize acquisition of the public BTS files.

Sources (abstracts, regulations and directives; papers not read in full):
- BTS TranStats database profile.
- 14 CFR 234.4.
- BTS Technical Directives #17, #27 and #41.
- Kafle and Zou 2016, *Transportation Research Part B*.
- Brueckner, Czerny and Gaggero 2019/2022.
- Fleurquin, Ramasco and Eguíluz 2013, *Scientific Reports*.
- Fleurquin et al. 2013 (arXiv:1308.0438).
- AhmadBeygi et al. 2008.
- arXiv:2512.08197 (2025).

To verify before freeze: BOS pair counts and swap rate from outcome-free summaries; TranStats reachability; and whether Kafle–Zou or later work already tests a congestion-dependent threshold.
