# TRX-001-MINI-010-R — Research assessment of the completed execution

Reviewed: `codex/trx-001-mini-010-e` @ `70cf092eab2b3c3cd060c6f0b9862d10c4fb006f`.
Author: Claude (research assessment). Documentary analysis only. No rerun, no new execution, no acquisition, no MINI-011 design.
Holds: HFX-001 STOP preserved. Activation NONE.

## 0. Bottom line

**The formal classification is SOURCE-WEAK, and it stands unchanged.** In seed 1 the forward source benefit (F120 on P120) has a lower bound of −0.024 min (point +0.006). Control C4 therefore fails, §7.2 step 3 applies, and the protocol allows no mechanism class of any kind. I do not relabel it, pool seeds around it, or substitute the strongly confirmed reverse leg for it.

All nine controls other than C4's forward leg passed. The run was clean: pinned CPython 3.12.16, 352.7 s of the 1,200 s budget, six worlds, no guard events.

The descriptive picture is stark and very consistent across the three seeds. The transfer harm replicates (0.19 to 0.24 min), and the realised RH relationship at P480 is not merely reversed but about 2.3 to 2.9 times the frozen response in the opposite direction. Refitting only the four RH columns on destination training rows recovers about 89% to 94% of the whole-pipeline transfer cost. Matching the RH marginal does almost nothing. These are descriptive results. Under the protocol they are not a mechanism conclusion, and the sections below keep the two apart.

On continuation: the line has delivered more as a methods exercise than as a finding, and I would continue only in a narrow, pre-bounded form (§11).

## 1. What I checked

Independently re-derived from the published `aggregate.json` (no rerun):
- Every forward contrast (Harm, Gain_B/C/D/Q/Z, Total, Rem, baseline_shift) equals the difference of the recorded MAEs, exactly, in all three seeds.
- The §7.0 rule applied to the recorded intervals reproduces all twelve recorded prediction outcomes.
- The §2.2 rule reproduces the source verdicts: forward WEAK (seed 1), reverse CONFIRMED.
- All 58 files in `SHA256SUMS` verify. The gate recorded driver `6a6db0b1…` and report `a6cbbe9c…`, the authorized pair. `environment.txt` records 3.12.16 with the pinned packages. The gate field `python_matches_pin: false` refers to the host that built the report (3.12.3, previously disclosed), not to this run.

Not checked: the driver code itself on the run host, the raw world and fit arrays, and anything the runner did outside the committed record. The findings below are only as good as the published aggregate.

## 2. Preregistered predictions (item 1)

Outcomes follow §7.0 (SUPPORTED: all three seed lower bounds > 0; NOT SUPPORTED: any upper bound < 0). Per the protocol they are reported as **unclassified**.

| Prediction | Outcome | Evidence (3 seeds) |
|---|---|---|
| P0 harm replicates | SUPPORTED | 0.244, 0.205, 0.189 min; lower bounds 0.212, 0.180, 0.158 |
| PT total cost positive | SUPPORTED | 0.692, 0.687, 0.631 |
| P1 realised scale negative (−s*) | SUPPORTED | s* −2.30, −2.54, −2.89; every interval below −2.0 |
| P2 reversal helps | SUPPORTED | Gain_C 0.552, 0.466, 0.429 |
| P3 removal helps | SUPPORTED | Gain_B 0.335, 0.278, 0.249 |
| P4a share > 0.5 | SUPPORTED | linear-form lower bounds 0.50, 0.42, 0.40 |
| P4b share > 0.25 | SUPPORTED | |
| P4c share < 0.25 | NOT SUPPORTED | |
| P5 marginal matching does not remove harm | SUPPORTED | Gain_Q 0.028, 0.018, 0.026 |
| P5′ marginal matching removes ≥ half | NOT SUPPORTED | |
| PS scale strictly in (0,1) | NOT SUPPORTED | s* is negative, so the first part fails |
| PM removal beats reversal | NOT SUPPORTED | reversal beat removal by 0.22, 0.19, 0.18; every upper bound < 0 |

Practical labels at the primary margin δ = 0.5 min are almost all PRACTICAL EQUIVALENCE, as the design predicted. The exception is Gain_D, which is PRACTICAL BENEFIT in seeds 1 and 2 and INCONCLUSIVE in seed 3. Gain_C is INCONCLUSIVE in seeds 1 and 2. This says nothing about practical importance either way (§3 of the design).

## 3. Reversal versus removal (item 2)

Reversal (arm C, s = −1) beats removal (arm B, s = 0) in every seed by 0.18 to 0.22 min. Mean gains over A: removal 0.29, reversal 0.48, LAD recalibration 0.61 min.

The realised scale s* is far below −1, so the preregistered ladder (s from −2 to +2) never brackets the optimum. MAE falls monotonically down to the grid edge at s = −2 in all seeds. The reading is that the P480 relationship is **opposite in sign and larger in amplitude** than the learned response. Reversal at fixed magnitude captures only part of it. This is an observation about the stored predictions, and it is retrospective (layer R, s* uses destination test labels).

The magnitude alternative (PS, shrinkage) is rejected on this evidence. Removal has the sign right but is much worse than reversal, which is the opposite of what shrinkage predicts. That rejection is descriptive, because the run is SOURCE-WEAK.

## 4. Localized recalibration (item 3)

Arm D refits only the four centred RH columns by LAD on destination **training** rows, with everything else frozen. It is a deployable arm and carries no test information (leakage challenges C6 passed).

- Gain_D 0.649, 0.609, 0.580 min (11% of A's MAE on average).
- Share of Total recovered, from the recorded MAEs (my arithmetic, not a protocol output): 0.94, 0.89, 0.92.
- The remainder against the fully matched pipeline is 0.04 to 0.08 min.
- D ends **below the matched observer-free baseline** H_M by 0.09 to 0.15 min.

Two cautions. First, this is above the non-binding expectations in §7.4 (Gain_D 0.35 to 0.55, share 0.55 to 0.75), which flags it for scrutiny. The recalibration is an exact-form refit of a block that the generator really does drive, so recovery should be high, but I have not audited D's code. Second, **recovery is not attribution.** The preregistered consistency check P8 (Remainder ≈ baseline drift) fails in all three seeds: Rem is 0.04 to 0.08 while baseline_shift is 0.25 to 0.32. So four RH coefficients refitted at the destination absorb most of the non-RH drift too, because RH correlates with the baseline residual (ρ ≈ 0.33). The two ways of splitting the cost (arithmetic and arm-based) disagree. The "sign-mismatch versus other-pipeline" split is therefore not cleanly separable in this design, and H1 and H2 are entangled through the joint fit (recorded coupling −0.06 to −0.09 min).

## 5. Reverse transfer (item 4)

Scoring F480 on P120 (arm set E) also harms: Harm 0.252, 0.293, 0.277 min, lower bounds 0.20, 0.25, 0.24. The harm does not reverse direction. It is numerically larger than the forward harm in each seed, but no interval for the difference was preregistered, so I draw no inference from that.

The reverse s* is −0.19, −0.57, −0.51, all intervals below 0. Forward s* is about −2.6 (mean) and reverse about −0.4. That is the pattern expected if one RH relationship simply changes amplitude and sign between the two worlds: the realised response ratio in one direction is roughly the reciprocal of the other (−2.58 × −0.42 ≈ 1.1; seed 1 is a poorer fit, 0.44). The response shapes differ between F120 and F480, so this is a consistency observation, not a test.

Reverse information is essentially unchanged (SD ratio 0.99 to 1.01, W1/SD 0.025 to 0.030) and the harm is still large. The reverse direction is therefore the cleaner evidence that harm does not need a marginal shift. Only Harm, Gain_C and s* were recorded for the reverse direction in the aggregate, so no D or Q comparison exists for it. P9 was preregistered as expected-MIXED/UNRESOLVED; the intervals here would be clear, but P9 never entered a verdict and I report it descriptively only.

## 6. Information-distribution diagnostics (item 5)

- All three forward seeds and all three reverse seeds are INFORMATION-UNCHANGED by the P7 gate. Forward SD ratio is 1.076 to 1.084, mean shift 0.07, 0.03 and −0.005 SD, W1/SD 0.085 to 0.091. These sit close to their limits (1.10 and 0.10). The gate was set with MINI-009 values in view, so "unchanged" here means "within a threshold built around the previous result", not a strong null on shift.
- Marginal matching (Q, retrospective) improves MAE by only 0.018 to 0.028 min, 9% to 14% of the harm.
- Relationship change versus marginal change (P6, exploratory, layer N): Δ(A − Z) is 0.27 to 0.32 with intervals above 0 in every seed, while Δ(Z − B) is 0.008 to 0.019 and its seed-3 interval includes 0. The relationship term is roughly 15 to 40 times the marginal term.
- Small unexplained asymmetry: forward SD ratio is about 1.08, reverse about 1.00, where a simple reciprocal would give 0.93. I did not investigate it.

Reading: the diagnostics point away from a covariate-shift account and toward a change in the RH–residual relationship. That is the interpretation the protocol tests, and it is not licensed as a conclusion here (§8).

## 7. Consequences of the failed source confirmation (item 6)

The forward source benefit was +0.006 [−0.024, 0.031], +0.051 [0.035, 0.067] and +0.021 [0.005, 0.037] min, with ρ(RH, u) of −0.13, −0.16 and −0.16. The reverse source benefit is +0.195, +0.167, +0.177 (all lower bounds above 0.12) with ρ +0.39, +0.38, +0.39.

1. **By rule, nothing positive is issued.** The design disclosed this risk in advance (about one chance in three that some seed returns WEAK). The strict rule did its job, and it should not be bent now.
2. **The seed-1 failure is not evidence that the pattern is absent.** The point estimate and ρ have the right sign in all seeds. The mean forward benefit is +0.026 min, in line with MINI-009 (+0.035), and across the two studies five of six forward seeds cleared the bound.
3. **It does expose a structural weakness.** The P120 observer benefit is about 0.5% of MAE, so the forward C4 test is nearly a coin flip per seed for a reason unrelated to the P480 mechanism question. The reverse leg shows the observer clearly works when matched at P480. The mechanism verdict is gated on the weaker of the two.
4. A strict rerun on new seeds would cost minutes of compute and could clear C4, but it would need new authorization and must not be framed as repairing this run. Whether forward source confirmation should remain a necessary condition is a founder decision for any future design. I am not designing it here.

## 8. Descriptive evidence versus admissible mechanism conclusions

| Statement | Status |
|---|---|
| Run integrity, C1–C3 and C5–C9 pass; classification SOURCE-WEAK | **Admissible** |
| Prediction outcomes in §2, as unclassified descriptive results | **Admissible as description** |
| Harm at P480 replicates (0.19 to 0.24 min); reverse harm also present | Descriptive, solid in this world family |
| Reversal and recalibration reduce error; marginal matching barely does | Descriptive; D is deployable, Q and s* are retrospective |
| Realised scale about −2.3 to −2.9 at P480 | Descriptive and retrospective (uses test labels) |
| "Sign mismatch dominates the transfer harm" or any named class | **Not admissible.** No class is issued; I do not assert the counterfactual |
| "RH recalibration is the cause, other drift is minor" | **Not admissible.** P8 shows the split is entangled |
| Any remedy, deployment or real-data claim | **Not admissible** (§3.2 rule 4, §10 non-claims) |

The descriptive pattern is the direction H1 predicted. The protocol deliberately does not let that turn into a class when a control has failed, and I keep that line.

## 9. Scientific significance and novelty (item 7)

Significance is modest. The effects are small relative to the 0.5 min practical margin, come from one synthetic generator family, fold 0 only, and three paired seeds that share random numbers and so are replications of one world family, not independent samples. Intervals cover within-world sampling, not world-to-world variation. Persistence is confounded with switch rate, dwell regularity and feedback delay. Nothing here bears on real markets or on HFX-001 STOP.

On novelty: a learned compensation that flips sign under a shift in the input–target relationship, and that is largely repaired by refitting a small block on destination labels, is a standard picture in concept-drift and domain-adaptation work. I would not claim the phenomenon is new. I did not run a literature search for this assessment, so that judgement rests on background knowledge and is unverified. The part that looks distinctive is local to this program: a preregistered intervention design with source-confirmation and control gating, fixtures that tell mechanisms apart, a digest-bound report gate and a single-attempt validation ledger. Their value is in the quality of the decisions they support, not in the domain result.

## 10. Cumulative evidence, MINI-008 to MINI-010 (item 8)

| Study | What it established | Status |
|---|---|---|
| MINI-008 | Persistence moves the boundary where a delayed-feedback observer helps; with natural feedback the benefit collapses to near zero, with a small anti-phase benefit at P120 (+0.03 to +0.04) | Exploratory, not verification |
| MINI-009 | Frozen observer loses benefit away from P120 and is worse than the frozen baseline at P480 (B −0.18 to −0.23); ρ(RH, u) goes from −0.17 to +0.38; all four predictions supported 3/3 | Preregistered, complete |
| MINI-010 | Harm replicates on fresh seeds (mean 0.21 min, essentially identical to MINI-009's 0.211); relationship change dominates descriptively; recalibration recovers about 90%; formal mechanism class blocked by SOURCE-WEAK | Preregistered, complete, no class |

Across the three, the one durable result is that **a response learned at P120 does not transfer to P480, in both directions, with a cost near 0.2 min that has now replicated on six fresh seeds.** What remains open is the "why", and the evidence for it is consistent across two studies but has not been certified by a classification. The source benefit at P120 is tiny in both studies. Taken together the line has produced a robust phenomenon with a weakly identified mechanism and small practical size.

## 11. Founder-level assessment: does this deserve continuation?

**Short answer: not open-ended continuation. At most one narrow, bounded step, and only if the founder wants a formally certified verdict.**

For continuing:
- The phenomenon is reproducible and the instrument is now unusually well validated, so a further step is cheap in compute (about six minutes) and low-risk.
- The descriptive evidence already points one way, and a clean fresh-seed pass would convert it into an admissible class.

Against:
- A certified class would mostly certify what the descriptive pattern already shows. Its decision value is low, because the effects are small, synthetic and inside the practical margin, and nothing in HFX-001 STOP or Activation depends on it.
- The real cost is process, not compute: each step took design, implementation, two verification rounds, an execution and this review.
- The sharpest scientific questions this run raised (amplitude as well as sign, the entangled drift split, D beating the observer-free baseline) are different questions from the one MINI-010 asked.

My recommendation, for the founder to decide:
1. Close MINI-010 as SOURCE-WEAK with the descriptive results recorded as such.
2. Before authorizing anything further, state what decision this line is meant to inform. If there is none beyond methods development, stop here and treat the toolchain as the product.
3. If a further step is wanted, bound it in advance (one run, fresh seeds, a stated stopping rule) and decide up front whether forward source confirmation stays a hard gate.

## 12. Limits of this assessment

Documentary only. Numbers are from the published aggregate, with my own arithmetic marked as such. I did not audit the driver, the raw arrays or the D implementation. The novelty view is unsearched. No pooled interval across seeds was computed, since pooling would not be a protocol-sanctioned inference.
