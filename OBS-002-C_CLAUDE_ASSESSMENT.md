# OBS-002-C — Identifiability of the observer correction in the MINI generator

Reviewer: Claude · 16 December 2026 · Documentary and mathematical analysis only.
No implementation, simulation, new seeds, optimisation or execution. HFX-001 STOP preserved. Activation NONE.

**Sources read (read-only):**
- generator `trx001_mini008/mini008.py`; MINI-010 `PLAN.md`; MINI-011 `PLAN.md`
- `trx001_mini011_r/NOTE_REVIEW_MINI-008-011.md`
- recorded idealised benchmark in `trx001_mini008/run/aggregate.json`

All are at `claude/trx-001-mini-011-r` @ `cc2ceeb3dbd8e5145161b75a7fdafcb8e2e6213b`. Every number below is copied from those files. None was recomputed.

## Verdict: PARTIALLY IDENTIFIABLE

| Information regime at decision time t | Classification |
|---|---|
| Before the first target outcome is released (all target trips pending) | **UNIDENTIFIABLE** |
| After releases, with only deployable information (frozen model, inputs, released outcomes, pending status) | **IDENTIFIABLE in the limit**, under stationarity within the target world; finite-sample requirement not established |
| From persistence alone (even the true mean duration P) | **UNIDENTIFIABLE**: the direction also depends on the dwell-time shape and the effective feedback lag |
| From the full generator law (dwell family, lag, impairment form) | **IDENTIFIABLE**, but only with privileged information |

## Decision-time information versus privileged information

| Available at t | Privileged or retrospective |
|---|---|
| Turn schedule (prediction time, r, carrier, hour) | Hidden state u(t) and its change times (`u_arr`, `since`, `seg0`, `nxt` are flagged as diagnostics in the code) |
| Background event starts and completions | True P and the gamma(4) dwell law |
| Completed trips (start s, completion g < t), which are released outcomes | s\*, Q, the MAE(s) ladder (they use test labels or the test marginal) |
| Pending trips and their ages (feature A) | ρ(RH, u), which is used by the source-confirmation gate C4 |
| The frozen model, its stage-1 residuals on released trips, and RH | Destination training rows used by arm D (see finding F3) |

## 1. Hidden-state duration and observable inputs

The outcome is y = baseline(b, r, noise) + imp, with imp = min(20, ⌊u(t)·kk/100⌋).

- kk is an exponentially weighted sum of the excess durations of events completed in [t−360, t−61]. It is built only from released events.
- u ∈ {0.5, 1.5} alternates with gamma(4) dwell times of mean P (coefficient of variation 0.5). It is drawn from its own random stream (`impair`).

The schedule, background and noise streams are separate and are shared across P by common random numbers. So **u enters the observable record only through the durations y of turns, which become visible when they complete.** Before the first turn completes, every observable is a function of streams that do not depend on u or P.

## 2. Release timing and pending status

A trip predicted at time t_j is released at g_j = t_j + r_j + y_j, with r_j ∈ [2, 45] and y_j ≤ 120. Release delay is therefore **the outcome itself plus a known offset**. It depends on u and on the residual: impaired trips are released later.

Unlike the outcome-dependent delay in my OBS-001 counterexample, this selection rule is **known and bounded**:
- A pending trip at time t gives the exact right-censoring fact y_j ≥ t − t_j − r_j.
- Every trip older than 165 minutes is fully observed.

The released set older than 165 minutes is therefore an unselected sample. The censoring bias is confined to the 165-minute frontier, and it can be handled by censored regression because the censoring point is known. Pending status carries information only once some trip has completed in one possible world and not in another. Before the first release, "everything pending" is the same in all worlds.

## 3. Dependence between delay, state and residuals

Delay, state and residual are tied together deterministically: higher u gives higher imp, hence a larger residual and a later release. Two consequences follow.

- **(a)** The effective lag between the state that produced a residual and the state at t is itself state-dependent. The repository's "nat ~ 90 min" figure is a nominal value inherited from MINI-006.
- **(b)** RH weights residuals by release time with τ = 15. It therefore over-represents short (unimpaired) trips near the frontier. This bias is inside the documented RH construction and does not invalidate it.

## 4. Can observable history distinguish environments that need opposing corrections?

**Counterexample CE1 (inside the actual generator).** Take seed k and the worlds P120 and P480 under common random numbers. Schedule, background and noise are pathwise identical; only the u path differs. Until the first target turn completes, the two worlds produce byte-identical observables. Any rule therefore picks the same m in both. The documented best fixed actions differ:
- At P120, retaining beats removal. The source benefit is positive, with MINI-011 lower bounds of +0.024, +0.010 and +0.007 min (thin).
- At P480, reversal beats removal by 11.1–12.1 s, and s\* ≈ −2.4 to −2.9.

No pre-release rule is optimal in both worlds. **Pre-release: UNIDENTIFIABLE.**

After releases, the observer sees pairs (RH_j, residual_j) for completed target trips. The sign of the realised response can be estimated prequentially on trips older than 165 minutes. The documented P480 effect (s\* ≈ −2.4 to −2.9 in units of the learned response) sits far from the ±½ decision thresholds of OBS-001-C. That suggests modest data would separate the worlds, but I have not established how much.

## 5. Is there an analytical link between persistence and correction direction?

**Mechanism.** The learned response tracks the sign of corr(RH, u). RH is a memory-filtered, delayed copy of past u. Its correlation with current u therefore follows the autocorrelation of the alternating renewal process at the effective lag L. For exponential dwells, the repository's closed form is e^{−2L/P}/(1 + 2τ/P), which is always positive. Gamma(4) dwells are more regular, so the autocorrelation oscillates and turns negative at lags comparable to P.

**Recorded evidence** (idealised benchmark, RH15, nat ~ 90):

| P | 30 | 60 | 120 | 240 | 480 |
|---|---|---|---|---|---|
| corr, gamma(4) dwells | −0.021 | −0.003 | **−0.255** | +0.193 | **+0.585** |
| exponential closed form | +0.001 | +0.033 | +0.179 | +0.420 | +0.647 |

These match the observed ρ(RH, u) in sign and ordering: −0.17 at P120 and +0.38 at P480 (MINI-009, as cited in the MINI-010 plan). The observed values are smaller in magnitude, as noise attenuation would produce. The ratio of the idealised correlations (≈ −2.3) is close in size to s\* (−2.4 to −2.9). That is a heuristic consistency check, not a derivation.

**Counterexample CE2 (lag).** At fixed P120, lag alone flips the sign: corr is +0.878 at d00 and −0.255 at nat.

**Counterexample CE3 (dwell shape).** At fixed P120 and the same lag, the dwell law alone flips the sign: −0.255 for gamma(4) against +0.179 for exponential.

**Non-monotone.** The sign is not monotone in P: near 0 at P30 and P60, negative at P120, positive from P240.

So an analytical link exists, but it runs through (dwell law, P, L, τ), not through persistence alone. Even the excluded true duration parameter would not identify the direction. This answers the open question in OBS-001-C: **β is not monotone in P.**

## Explicit assumptions

1. The generator is as coded at the cited commit; frozen model, τ = 15, natural availability.
2. The target world is stationary (P constant). Days restart u with a random phase.
3. Decisions use only the deployable column of the information table.
4. "Best action" means the best fixed m per world, as documented. The per-t conditional optimum is not documented.
5. The idealised benchmark is a perfect-signal reference with a nominal lag; I did not recompute it.

## Documentary findings

- **F1.** The MINI-008 closed form is labelled "exponential dwell" but sits beside gamma(4) generator data. It predicts positive correlation everywhere and misses the sign change that drives MINI-009 to MINI-011. The label is accurate, but using it as a reference understates the mechanism.
- **F2.** Source-confirmation gate C4 requires the sign of ρ(RH, u). That is hidden-state information, unavailable to a deployed observer. This is fine as an experimental control, but it is not deployable evidence.
- **F3.** Arm D, labelled DEPLOYABLE, uses destination training rows. The folds inherited from MINI-008 are ISO week mod 4, so training rows include weeks that come after some test weeks. D is batch-deployable, not causal at t.
- **F4.** Arm C (s = −1) was fixed a priori in MINI-010, but it was chosen after MINI-009 revealed the flip. It is not evidence that a pre-release observer could pick reversal.

## Unresolved question

How many fully resolved target trips (older than 165 minutes) are needed before a prequential, censoring-aware estimate of the response sign separates s\* < −½ from s\* > ½ with stated error probability? This needs either an analytical variance bound from the generator or an authorised experiment. Neither is attempted here.
