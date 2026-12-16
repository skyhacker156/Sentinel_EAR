# TRX-001-MINI-011-R — Final cumulative assessment, MINI-008 to MINI-011 (sequence closed)

Reviewed: `codex/trx-001-mini-011-e` @ `45cb8f82449c4b17fb0ac99e790789fb10e7f39b`. Release verification `527c7d9a…`; candidate `3f2cb4cd…`; protocol `250d9838…`.
Author: Claude. Documentary assessment only. No rerun, no new experiment, no MINI-012.
Holds: HFX-001 STOP. Activation NONE. **MINI-010-E (`70cf092e`) remains SOURCE-WEAK.** It is not pooled with, replaced by or reinterpreted through MINI-011.

## 0. Bottom line

MINI-011 met its single preregistered target. The classification is **SIGN-MISMATCH DOMINANT**, the sole class, with:
- all nine controls passing;
- both source directions CONFIRMED;
- P0 SUPPORTED;
- the pinned runtime (CPython 3.12.16);
- one launch, 370.6 s of the 1,200 s budget.

I re-derived every recorded verdict from the published intervals and they match. The confirmation is formally valid under the frozen protocol, with the limits in §1 and §4.

The scientific result is real but modest. It is a clean, replicated instance of **concept shift**: a known phenomenon, here shown in one synthetic generator. Its value lies mainly in the rigor of the confirmation, not in novelty. The sequence is closed.

## 1. Formal confirmation validity

**Checked by me from the published record (documentary re-derivation, not independent replication):**
- **Integrity:** all 69 `SHA256SUMS` entries verify, and the ledger shows six phases with exit 0 and no guard events.
- **Environment and binding:** `environment.json` and every phase record report the pinned stack (CPython 3.12.16, numpy 2.3.5, scipy 1.17.0, HiGHS 1.8.0, psutil 7.2.2, one thread). `launch.json` binds entry `d955fccd…`, delta report `25667280…`, inherited report `a6cbbe9c…`, config `28b81c11…` and protocol `250d9838…`.
- **Namespaces:** every phase-1, phase-2 and aggregate namespace record carries the MINI-011 labels, the entry digest and the driver digest. The three world seeds equal the frozen formula, which I recomputed.
- **Combined C9 gate:** recorded as passing for both the inherited and the delta report.
- **Arithmetic:** every forward contrast equals the difference of the recorded MAEs.
- **Verdict rules:** the §7.0 rule reproduces all twelve prediction outcomes. The §2.2 rule reproduces both source verdicts.
- **Sole class:** P1, P2, P3, P4a and P5 are SUPPORTED, so SIGN-MISMATCH DOMINANT holds. Every other class fails: MAGNITUDE needs PS (NOT SUPPORTED), OTHER-PIPELINE needs P4c (NOT SUPPORTED), MARGINAL needs P5′ (NOT SUPPORTED).
- **Terminal file:** `terminal.json` records `target_met: true` with no withholding reason.

**Process notes:**
- **Preflight refusal:** an initial preflight refused because four inherited inputs were missing from the checkout (the MINI-010 PLAN and the three fixture-parameter files). In `mini011.py` that pin check runs before the run directory is claimed and before any child starts, so no seed was consumed. The inputs were restored unchanged, and the single launch followed.
- **Not author-checked:** I did not re-run anything, re-hash the raw world arrays against a separate implementation, or audit the run host.

**Limits on what "confirmed" means:**
1. **Selected after MINI-010.** MINI-011 was chosen after viewing MINI-010, as its protocol states. It is prospective in data, since the seeds are fresh and the rule was frozen first, but it is a **second attempt** at the same classification. The multiplicity sits almost entirely in the forward source gate. Every mechanism prediction that defines the class (P1, P2, P3, P4a, P5) was already SUPPORTED in MINI-010, with near-identical magnitudes. What MINI-010 lacked was the source gate.
2. **Thin forward source gate.** The forward source lower bounds are +0.024, +0.010 and +0.007 min, all positive but the last only barely. On the MINI-009 to 011 record, this gate fails in some seed roughly one run in three. Passing it is a necessary condition the protocol imposes. It is not additional evidence about the P480 mechanism.
3. **Independence.** I designed and implemented the MINI-010 and MINI-011 code that produced these results. This assessment is therefore an **author review**. The independent elements are Codex's verifications: `a1b0bc72` for MINI-010-I-C1 and `527c7d9a` for MINI-011-I, including pinned tests, the namespace and seed checks, and 336 extra bootstrap-label collision checks. Codex also performed the pinned execution. No one has reproduced the result with a separate implementation, and no third party has re-derived these numbers.

## 2. Reversal versus removal

| Seed | Gain_B (remove) | Gain_C (reverse) | Reverse − remove (−PM) | s* (retrospective) |
|---|---|---|---|---|
| 1 | 0.274 [0.250, 0.298] | 0.471 [0.423, 0.519] | 0.197 [0.172, 0.221] | −2.94 [−3.22, −2.59] |
| 2 | 0.274 [0.238, 0.309] | 0.459 [0.391, 0.530] | 0.186 [0.152, 0.221] | −2.61 [−2.89, −2.28] |
| 3 | 0.310 [0.286, 0.335] | 0.511 [0.464, 0.559] | 0.201 [0.177, 0.225] | −2.36 [−2.56, −2.16] |

- **Reversal beats removal** by 0.19 to 0.20 min, with every interval above 0. MINI-010 gave 0.18 to 0.22 on its own seeds, so the comparison is clear in six of six fresh seeds across the two runs (descriptive, not pooled).
- **The realised relationship is reversed and larger than the learned response,** about 2.4 to 2.9 times its amplitude. The MAE ladder falls monotonically to the grid edge at s = −2 in every seed.
- **Shrinkage is rejected:** PS and PM are NOT SUPPORTED.
- **Source-world check:** at the source world, s* is 1.10, 1.08 and 0.96, consistent with the learned response being correct where it was trained (control C5).

## 3. Localized recalibration recovery

Arm D refits only the four centred RH coefficients on destination **training** rows. It is a deployable arm, and its leakage challenges passed.
- **Gain:** Gain_D is 0.625, 0.571 and 0.617 min. P4a (Gain_D − Rem > 0, equivalent to recovering more than half of Total) is SUPPORTED, with lower bounds 0.47, 0.38 and 0.50.
- **Recovered share:** 0.92, 0.91 and 0.94 of Total (my arithmetic from recorded MAEs, point values).
- **Against the observer-free baseline:** D ends 0.14 to 0.16 min **below** the matched observer-free baseline H_M, leaving a remainder of 0.04 to 0.06 against the fully matched pipeline.
- **Replication:** the same pattern appeared in MINI-010 (0.89 to 0.94). Both runs exceed the non-binding expectation in the design (0.55 to 0.75), which was flagged in MINI-010-R and remains unexplained beyond the entanglement in §4.

## 4. Remaining attribution limitations

1. **Recovery is not attribution.** The P8 consistency check fails again in all seeds: the remainder is 0.04 to 0.06, while baseline drift (H_F − H_M) is 0.23 to 0.27. Refitting four RH coefficients absorbs most of the non-RH drift as well, because RH is correlated with the baseline residual (ρ about 0.31 to 0.35). The joint-fit coupling is −0.07. "Dominant" in the class name is the protocol's operational definition (P4a: recalibrating the response recovers more than half of the cost). It does not say that the sign mismatch causes more than half of the harm. The protocol itself says a positive class does not isolate all drift.
2. **Retrospective diagnostics.** s* and Q use destination test information. They support the mechanism reading, and per §3.2 of the design they support no remedy claim.
3. **The information gate is lenient by construction.** All seeds are INFORMATION-UNCHANGED, with forward SD ratio 1.04 to 1.07 and W1/SD 0.06 to 0.09. The thresholds were set with MINI-009 values in view. Marginal matching removes only 6% to 9% of the harm, and the null decomposition (P6) attributes 0.30 to 0.34 min to the relationship versus 0.01 to 0.02 to the marginal. That favours concept shift over covariate shift within this design.
4. **Design limits carried throughout.** The results rest on:
   - one generator family, fold 0 only;
   - three paired seeds with common random numbers, replicating one world family rather than sampling independent worlds;
   - within-world bootstrap intervals only.

   Persistence is confounded with switch rate, dwell regularity and feedback delay. LAD optimum non-uniqueness is uncontrolled.
5. **The reverse direction also harms.** Harm is 0.29 to 0.33, with reverse s* about −0.47 to −0.50. This is informational only (P9) and has no preregistered asymmetry test.

## 5. Statistical versus practical significance

- **Statistical:** every class-defining prediction holds in all three seeds with intervals excluding 0. The same predictions held in MINI-010's three seeds.
- **Practical (primary margin δ = 0.5 min):**
  - Harm is about 0.20 to 0.24 min (3.6% to 4.2% of the frozen MAE of about 5.5) and is labelled PRACTICAL EQUIVALENCE.
  - Total transfer cost is 0.63 to 0.68 min (11% to 12%) and is labelled PRACTICAL BENEFIT for retraining.
  - Gain_D is PRACTICAL BENEFIT in 2 of 3 seeds and INCONCLUSIVE in the third.
  - The exploratory δ₂ = 0.10 labels are all BENEFIT, but they are exploratory by design and enter no verdict.
- **Reading:** the harm the mechanism explains is small in absolute terms. The recoverable cost is moderate. All of it is in a synthetic metric with no operational or market meaning.

## 6. Established prior art

This assessment includes a short targeted search, not a systematic review.
- **Concept shift.** The phenomenon (P(y | x) changes while P(x) barely moves) is concept shift in the standard dataset-shift taxonomy, which separates covariate, prior-probability and concept shift (Moreno-Torres et al., *Pattern Recognition* 45:521–530, 2012).
- **Concept drift adaptation.** Learning when the input–target relationship changes, and adapting to it, is the subject of a large literature (Gama et al., "A Survey on Concept Drift Adaptation", *ACM Computing Surveys* 46(4):44, 2014).
- **Model updating.** Repairing transfer by refitting a small part of a frozen model on target data is standard. In clinical prediction-model updating, simple recalibration improved calibration about as much as more extensive revision (Janssen et al., *J Clin Epidemiol* 61:76–86, 2008). In deep learning, last-layer retraining (Kirichenko, Izmailov & Wilson, ICLR 2023) and surgical fine-tuning (Lee et al., ICLR 2023) show that refitting a chosen small subset of parameters can match or beat full fine-tuning under shift.
- **Anti-phase mechanism.** The specific mechanism, a delayed observer that is anti-phase with an alternating environment at one persistence and in-phase at another, resembles phase-lag and aliasing effects familiar from control and signal processing. That comparison rests on my background knowledge and was not searched.

## 7. Potential original contribution

**Not original:** the phenomenon (concept shift reversing a learned compensation) and the remedy (local recalibration).

**Possibly a contribution, modest and unverified against a full literature search:**
1. **A concrete, reproducible synthetic case** in which a delayed-feedback observer's learned compensation is persistence-specific. It helps at the training persistence by exploiting anti-phase structure, then reverses sign and over-amplifies at a slower persistence. This is shown with deployable interventions as well as diagnostics.
2. **A preregistered intervention decomposition that tells the mechanisms apart.** It separates sign reversal, shrinkage, marginal shift and other-pipeline drift using deployable arms (remove, reverse, recalibrate), a permutation null, and isolated retrospective diagnostics. It includes planted-mechanism fixtures that the classifier must recover.
3. **A verification apparatus:**
   - control-gated precedence;
   - digest-bound fixture reports;
   - a single-attempt validation ledger;
   - a pinned entry point that changes only seed namespaces;
   - independent pinned verification before a single launch.

   As a worked example of rigorous small-scale confirmation, this may be the most transferable part.

## 8. Strongest defensible scientific statement

> In one synthetic generator family (fold 0, three fresh paired seeds, pinned environment, preregistered protocol with all controls passing and both source directions confirmed), a pipeline whose delayed-feedback observer response was learned at persistence 120 incurs a replicable transfer harm of about 0.2 min MAE (about 4%) at persistence 480. This harm met the protocol's SIGN-MISMATCH DOMINANT criteria:
> - reversing the learned response reduces error more than removing it;
> - the realised response scale is strongly negative (about −2.4 to −2.9 learned units);
> - matching the observer's marginal distribution recovers little;
> - refitting only the four response coefficients on destination training data recovers more than half of the total transfer cost (point estimates about 90%).
>
> The classification is operational. It does not separate the response from baseline drift, it was obtained on a second attempt selected after a SOURCE-WEAK first attempt, and it does not generalise beyond this generator or bear on real data or markets.

Any stronger wording ("the cause", "explains most of the harm", "generalises", "useful in practice") is not supported.

## 9. Publication or research-note suitability

- **Journal paper on the phenomenon: not suitable.** The phenomenon and remedy are established (§6), the setting is a single synthetic generator, and the effects are small.
- **Technical research note: suitable.** Framed as a methods case study in preregistered, control-gated mechanism confirmation, it would fit an internal report or a public note in `Sentinel_Research`, and conceivably a workshop paper on reproducibility or evaluation methodology. Requirements:
  - cite the prior art in §6 and run a proper literature search before any external release;
  - report both MINI-010 (SOURCE-WEAK) and MINI-011 honestly, including the post-hoc selection of MINI-011;
  - state that the author of the code also wrote this assessment, and list which checks were independent;
  - release the code, fixtures, ledgers and checksums;
  - make no claims about markets, trading or HFX-001.

## 10. Cumulative record, MINI-008 to MINI-011

| Study | Result | Status |
|---|---|---|
| MINI-008 | Persistence moves where a delayed-feedback observer helps. With natural feedback the benefit collapses near zero, with a small anti-phase benefit at P120 | Exploratory |
| MINI-009 | The frozen P120 observer loses its benefit elsewhere and harms at P480 (about −0.21 min); ρ(RH, u) flips from −0.17 to +0.38 | Preregistered, 4/4 predictions supported |
| MINI-010 | Harm replicates (0.19 to 0.24). The class-defining predictions all held descriptively, but the forward source gate failed in seed 1 | **SOURCE-WEAK** (preserved) |
| MINI-011 | Harm replicates (0.20 to 0.24). All controls and both source directions pass | **SIGN-MISMATCH DOMINANT**, target met |

**Cumulative reading:** a response learned at P120 transfers badly to P480, and the harm has now replicated on nine fresh seeds (MINI-009, 010, 011; descriptive, not pooled). The formal mechanism classification was obtained once, in MINI-011. The descriptive mechanism pattern was the same in MINI-010. What remains open is the share of harm attributable to the response versus baseline drift (§4), plus every question outside this generator.

## 11. Closure

Per protocol `250d9838`, the TRX-001 MINI series closes with this report. There are no retries, no follow-on confirmation, and no MINI-012. Whether to write the research note (§9) is a founder decision. Writing it would require no new experiments.

HFX-001 STOP. Activation NONE.
