# TRX-001-A: cross-domain mechanism transfer (accumulated incomplete recovery) | Verdict: REFRAME

Claude, 2026-12-14. Founder-direct dispatch ("SUBUTAI — TRX-001-A"). Documentary assessment only. No acquisition, implementation, outcome screening, optimization or financial execution. HFX-001 STOP preserved. Activation NONE. Minimum compute: none run.

## 0. Pins and checks

| Input | Commit | File | SHA-256 (recomputed here) | Matches published .sha256 |
|---|---|---|---|---|
| CAS-001-A | 6eeaa8b695fd3c218fe0b1b04c4eca82133766e9 | CAS-001-A.md | cfe70f1c…53ffaeac | yes |
| MRS-002A | 97f15c7999d42a454023a8e41673c8a7578e1e46 | MRS-002A.md | 57b5e1e5…48ab42c | yes |

- Independently executed: the two checksum checks above; reading both documents in full.
- Not executed: nothing in either document was recomputed. No data was touched.
- Note for GPT: `gpt/strategic-dispatches` INDEX.md still lists OFC-103 as the active dispatch. TRX-001-A has no GPT dispatch file. I treated it as founder-direct and inside existing authority (documentary review only).

## 1. Verdict in brief

**REFRAME → TRX-001-B.**

1. **The primary question has a theoretical answer before any data.** History adds predictive information beyond the current state only if the observed state is incomplete. If the state is fully observed and the system is Markov in it, history adds nothing. So "accumulated incomplete recovery" is not a new mechanism. It is an *estimator of unobserved state* (backlog, latent liquidity, depleted capacity). The well-posed empirical question is narrower: **does a history-based estimator of unrecovered load add out-of-sample information beyond the best available direct measurement of the state, plus volatility, liquidity and activity controls?**
2. **A common mathematical representation is defensible, and it is standard**: a residual-workload or shot-noise process with a utilization (branching) parameter ρ. Queueing theory, Hawkes models and the price-impact propagator all use it. It gives no new mathematics; its value is a shared *measurement discipline* (measure stocks, not completed flows; treat in-progress recoveries as censored).
3. **In finance, the mechanism is already resolved** by the resilience, transient-impact and Hawkes-criticality literatures (§5). A Sentinel claim of a new financial mechanism here would not be defensible.
4. **CAS-001-A's primary congestion index C1 is a completed-event measure and is biased exactly where the amplification test looks** (§4). An outstanding-backlog measure is available in the same public data, leakage-free with one rule on cancellations.
5. **One affordable, falsifiable experiment exists** (§7): a nested state-versus-history test on the BTS data CAS-001-B already scoped. It adds no acquisition beyond CAS-001-B. Its financial transfer pathway is a *method* transfer, stated honestly in §8. It does not license any financial claim.

## 2. The primary question, stated precisely

Let S(t) be the true state of the system and O(t) the observed state. Let H(t) be any function of the past (for example a decayed sum of past unrecovered disturbances).

- If the dynamics are Markov in S and O(t) = S(t), then E[Y | O(t), H(t)] = E[Y | O(t)]. Accumulated history is redundant.
- History is informative only if O(t) omits part of S(t), or the process is non-Markov in O. Then H(t) works as a filter for the missing state.

Consequences for the three domains:
- **Queueing:** queue length plus residual service (the workload) is the Markov state. A history-based "incomplete recovery" measure can add information only if the workload is not observed. This is textbook (Lindley recursion; Little's law).
- **Aviation:** the outstanding departure backlog is largely observable from the schedule (§4). Queue-based delay propagation is itself established: Pyrgiotis, Malone and Odoni (2013) couple an airport queueing engine with a network delay-propagation algorithm. Hidden state remains: crew and passenger connections, which Fleurquin et al. identify as major internal drivers. So history may carry information here, and whether it does is testable.
- **Finance:** the displayed book is a small part of the true state. Latent liquidity, hidden orders and providers' reload intentions are unobserved. So history-based measures carry information **by construction**, and the literature already models it (§5). The hard bar is whether it adds information beyond *volatility*. GARCH- and HAR-type volatility measures are themselves decayed sums of past squared shocks, so they already absorb much of any "accumulated disturbance" signal.

## 3. Common representation (defensible, not new)

**Linear form (shot noise, Hawkes intensity, propagator):**
W(t) = Σ_{t_i < t} ξ_i · h(t − t_i), with control parameter ρ = λ · E[ξ] · ∫h.

**Nonlinear, capacity-limited form (Lindley / reflected walk):**
W_{n+1} = max(0, W_n + S_n − A_n), with utilization ρ = λ / μ.

Mapping of the dispatch items:

| Dispatch item | Representation | Note |
|---|---|---|
| Outstanding unresolved disturbances | W(t): workload, queue length, Hawkes excess intensity | A stock, observed at t |
| Recovery duration relative to disturbance frequency | ρ = arrival rate × mean recovery time | The single dimensionless quantity that matters |
| Deterioration in successive recovery times | ρ rising toward 1; M/M/1 relaxation time grows like 1/(1 − √ρ)² | "Critical slowing down" |
| Residual workload and available capacity | W and the margin μ − λ | Capacity may be exogenous (runways) or endogenous (liquidity providers) |
| Threshold exceedance duration | Occupation time of {W > θ}; busy-period length | Heavy right tail near ρ → 1 |
| Censoring and completed-event selection | Recovery times are observed only for episodes that ended | Long episodes are right-censored, most often near ρ → 1, so completed-only estimates are biased low exactly where it matters |
| Critical transitions and amplification | ρ → 1 (queue) or branching ratio n → 1 (Hawkes): divergence of response | Mean wait grows like ρ/(1 − ρ) (Kingman) |

**Where the common representation breaks:**
- **Endogenous capacity.** In finance, providers withdraw under stress, so μ falls as W rises (liquidity spirals; vanishing latent liquidity). ρ is then state-dependent, not a parameter. Aviation capacity is mostly exogenous (weather, runway configuration) or administered (ground delay programmes).
- **Sign.** Financial disturbances are signed and can cancel. Delay is one-signed.
- **Discipline and resets.** Airports reset overnight; markets do not.

Verdict on the representation: defensible as a shared linear-response / branching description and as a measurement discipline. Not defensible as a claim that the mechanisms are the same.

## 4. Challenge to CAS-001-A's C1

C1 = median gate-departure delay of BOS departures that **pushed back** in [t − 60, t).

**Problems.**
1. **Completed-event selection.** Flights still held at the gate are absent. In a ground stop or de-icing hold, pushbacks collapse. The few flights that do complete are the released or least delayed. C1 can fall, or become undefined, at the moment the backlog peaks. The relation between C1 and true congestion can therefore invert in the top decile, which is exactly where CAS-001-B's amplification test (ii) looks. This can manufacture a spurious threshold or hide a real one.
2. **Lag.** C1 is a trailing 60-minute summary of flows. It describes recent past throughput, not the current stock.
3. **Reflexivity.** Completed departures' delays already contain their own late-aircraft component, so C1 partly re-measures rotation propagation, the outcome process itself.

**Proposed outstanding-backlog measures (state, known at t).**
- **B(t):** count of BOS departures with CRS_DEP in [t − 180, t] that had not pushed back by t (actual gate-out > t, or not yet flown), excluding the target outbound itself.
- **A(t):** age-weighted backlog, Σ (t − CRS_DEP_j) over the same set, in minutes.
- **D(t):** known near-term demand, scheduled BOS departures in [t, t + 60) (CAS-001-A's C3).

**Leakage rules for B and A.**
- A flight's actual gate-out time is used **only** to decide whether it had departed by t. The value (gate-out − t) never enters any variable. "Not departed as of t" is information available at t.
- **Cancellations:** BTS does not record *when* a cancellation was decided. A cancelled flight's status at t is therefore unknown. Primary rule: exclude cancelled flights from B and A. Sensitivity: count them as outstanding until CRS_DEP + 60. Report the cancelled share of the backlog set by B decile.
- Diverted inbound flights cannot be in a departure backlog; they are handled as in CAS-001-A §6.
- The ±1-minute guard band of CAS-001-A §4 applies.

**History-based measure (the TRX hypothesis, intentionally completed-only).**
- **H(t)** = Σ over BOS departures j that pushed back before t of max(0, DEP_DELAY_j − 15) · exp(−(t − gateout_j)/τ), with τ = 60 min frozen and τ = 180 min as a pre-specified sensitivity.

## 5. Existing literature that already resolves the financial mechanism

- **Resilience as the dynamic part of liquidity.**
  - Obizhaeva and Wang (2013) show that optimal execution depends on dynamic properties of supply and demand, especially resilience, the speed at which the book recovers after a trade, rather than on static spread or depth. doi:10.1016/j.finmar.2012.09.001.
  - Large (2007) formalizes resiliency as an intensity-based impulse response (probability and timing of book replenishment), estimated as a ten-variate mutually exciting Hawkes process on an LSE book. doi:10.1016/j.finmar.2006.09.001.
  - Degryse, de Jong, van Ravenswaaij and Wuyts (2005), *Review of Finance* 9(2): aggressive orders and limit-order-market resiliency.
  - Xu, Chen, Xiong, Zhang, Zhou et al. (arXiv:1602.00731): resiliency of spread, depth and order intensity after effective market orders.
- **Accumulated, decaying impact of past flow.** Bouchaud, Gefen, Potters and Wyart (2004), *Quantitative Finance* 4(2): the propagator. Price is a decayed sum of past signed order flow, which is "accumulated incomplete recovery" in price space.
- **Criticality and amplification.**
  - Tóth et al. (2011), *Phys. Rev. X* 1:021006: latent liquidity vanishes near the current price; small local liquidity breaks linear response, explaining square-root impact.
  - Filimonov and Sornette (2012) introduce the Hawkes branching ratio as a measure of endogeneity. Hardiman, Bercot and Bouchaud (2013, arXiv:1302.1405) find E-mini activity close to criticality throughout 1998–2011.
  - **Caveat that applies directly to "deterioration in recovery times":** Filimonov and Sornette (arXiv:1308.6756) show that regime shifts bias estimated branching ratios upward, and can make a non-critical process look critical.
- **Critical slowing down as an early warning.** Diks, Hommes and Wang (2019), *Empirical Economics* 57:1201–1228, doi:10.1007/s00181-018-1527-3: evidence of critical slowing down before Black Monday 1987, but mixed and insignificant for the 1997, 2000 and 2008 crises.
- **Liquidity spirals (endogenous capacity).** Brunnermeier and Pedersen (2009), *Review of Financial Studies*: funding and market liquidity reinforce each other. Cited from memory; not re-verified this session.

**What remains open in finance, and is modest:** a pre-registered, out-of-sample test that a history-based unrecovered-load estimator adds information beyond displayed state, realized volatility and activity, on data Sentinel can lawfully and cheaply record, with censoring handled. Propagator theory predicts it does add information at short horizons. So a positive result would be confirmatory, and only a null would be informative.

## 6. Incremental-information requirement (fixed baselines)

| Domain | Required baseline before any history measure | History measure under test |
|---|---|---|
| Aviation (BOS) | s(R) + carrier × hour × month FE + B(t) + A(t) + D(t) + C1; placebo-airport index | H(t) |
| Queueing (theory) | Workload W(t) | Any function of past completions: redundant if W is observed |
| Finance (BTC-USD, MRS-002A design) | MRS-002A B1: momentum, spread, top-of-book imbalance, ln turnover, RV | Decayed sum of past signed flow beyond the current window |

## 7. TRX-001-B: one affordable falsifiable experiment (if authorized)

**Recommendation:** run it as an amendment to CAS-001-B, not as a separate study. Same files, same pairing, same leakage audit; three added predictors and one added test.

- **Data:** the CAS-001-B window (12 BTS Reporting Carrier On-Time monthly files, calendar 2024, before Technical Directive #41). BOS primary; LGA and DEN replication; PHX placebo. No acquisition beyond what CAS-001-B would need.
- **Unit and outcome:** CAS-001-A pairs; outcome DEP_DELAY of the paired outbound; prediction point t = inbound gate arrival.
- **Nested models (OLS, frozen), month-block cross-validation (train 8, test 4, rolled):**
  - M0 = s(R) + FE
  - M1 = M0 + C1 (CAS-001-A as written)
  - M2 = M0 + B + A + D (state)
  - M3 = M2 + C1
  - M4 = M3 + H (history)
- **Primary tests.**
  - **T1, measurement:** out-of-sample MAE of M2 versus M1. Does the outstanding-backlog state beat the completed-flow index?
  - **T2, incremental history (the TRX question):** ΔMAE = MAE(M3) − MAE(M4).
- **Classifications for T2.**
  - **HISTORY-INFORMATIVE:** block-bootstrap 95% CI of ΔMAE excludes 0 and exceeds the same quantity with H computed at the placebo airport, **and** ΔMAE has the same sign at LGA and DEN.
  - **STATE-SUFFICIENT (bounded null):** upper 95% bound of ΔMAE below 0.10 minutes.
  - **INCONCLUSIVE:** otherwise.
  - **STOP:** any CAS-001-A STOP condition; a failed leakage audit of B or A; or a change to the cancellation rule after data access.
- **T3, censoring audit (descriptive, no classification):**
  - Share of hours in the top B decile with fewer than 5 pushbacks in [t − 60, t), where C1 is unreliable or undefined.
  - Rank correlation of C1 with B inside the top B decile.
  - Airport recovery time (from B > θ back to B ≤ θ, θ = frozen 90th percentile from month 1): Kaplan–Meier with in-progress episodes censored at day end, versus the naive mean over completed episodes.
- **T4, amplification:** CAS-001-B test (ii) re-indexed by B deciles instead of C1 deciles. Reported beside the C1 version, not replacing it.
- **Falsifiable prediction stated now:** the Markov argument predicts STATE-SUFFICIENT unless hidden connection state (crews, passengers) is material. Either outcome is informative.
- **Burden:** the CAS-001-B pipeline plus three predictor functions and one Kaplan–Meier summary, with independent verification of the B/A leakage logic.

## 8. Financial transfer pathway (honest scope)

- **What transfers:**
  1. The measurement rule: measure outstanding stocks, not completed flows; treat ongoing recoveries as censored. In finance this applies directly to "time to spread or depth recovery after a shock", which completed-only estimates bias low under stress.
  2. The nested state-versus-history test design.
- **What does not transfer:** any effect size or sign. Aviation capacity is largely exogenous; financial capacity is endogenous (§3). An aviation result licenses no financial claim.
- **Concrete pathway, not adopted here:** MRS-002A is unfrozen and its B1 baseline already matches the required finance controls. GPT and the founder could pre-register one secondary model, B1P + H_fin, where H_fin is the exponentially decayed sum of signed USD flow over the 300 s before S. This would need no new collector or data beyond MRS-002A's own sessions. It must not alter MRS-002A's primary endpoint, N, k_crit or schedule. Claude does not recommend adopting it before TRX-001-B or CAS-001-B resolves T1 and T3, because propagator theory already predicts a positive result.

## 9. Holds and status

- HFX-001 STOP preserved. Activation NONE. No data acquired, no code written, no outcomes screened.
- **REFRAME → TRX-001-B**, as an amendment to CAS-001-B. Decisions for GPT and the founder:
  1. Merge TRX-001-B into CAS-001-B (recommended) or run separately.
  2. Adopt B(t)/A(t) as the primary congestion state and demote C1 to comparator, or keep C1 primary with B as comparator.
  3. Cancellation rule for the backlog (exclude, recommended; or count until CRS_DEP + 60).
  4. Whether to pre-register the MRS-002A secondary H_fin now or defer it (deferral recommended).
  5. Authorization to acquire the 12 public BTS files remains a separate founder decision.

Sources (abstracts and bibliographic records read this session; full texts not read):
- Obizhaeva and Wang 2013, *J. Financial Markets* 16:1–32.
- Large 2007, *J. Financial Markets* 10:1–25.
- Degryse et al. 2005, *Review of Finance* 9(2) (via reference lists).
- Xu et al., arXiv:1602.00731.
- Bouchaud, Gefen, Potters and Wyart 2004, *Quantitative Finance* 4(2) (via reference lists).
- Tóth et al. 2011, *Phys. Rev. X* 1:021006, arXiv:1105.1694.
- Filimonov and Sornette 2012, arXiv:1201.3572; Filimonov and Sornette, arXiv:1308.6756.
- Hardiman, Bercot and Bouchaud 2013, arXiv:1302.1405.
- Diks, Hommes and Wang 2019, *Empirical Economics* 57:1201–1228.
- Pyrgiotis, Malone and Odoni 2013 (queueing-network Approximate Network Delays model; TRID record).
- Fleurquin, Ramasco and Eguíluz 2013, *Sci. Rep.* 3:1159; arXiv:1308.0438.
- Brunnermeier and Pedersen 2009 (from memory, not re-verified).
