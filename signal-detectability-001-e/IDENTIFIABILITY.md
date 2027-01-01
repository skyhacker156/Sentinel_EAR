# 001-E Phase 2: identifiability

## Setup

- Environments e = 1..256. Noise law theta (availability, noise scale, thresholds).
- Unknown target s = s_e(t), non-negative, dependence on e unrestricted.
- Probes: any set of signals the experimenter injects (constant, decaying, participation-dependent, intermittent, none). Their data O have a law set by theta and the probe definitions.
- Selector: any rule, possibly randomized, from O to an environment.

## 1. Probe data carry no information about the target

The law of O does not contain s. So q_e = P(selector picks e) is the same for every possible target.
This holds for any number of probes and any budget.

## 2. Two targets, one dataset

If targets s1 and s2 have no near-optimal environment in common, then any selector fails on at least one of them with probability at least 1/2, because q(A1) + q(A2) <= 1.

Counterexample from the dispatch's own signals (rho = 0.1). Both give identical probe data.

| Choose | Constant target (best 41.00) | Collective target (best 29.87) |
|---|---|---|
| N = 5 | 41.00 | 10.63 |
| N = 256 | 5.71 | 29.87 |

## 3. With no restriction, the best rule ignores all data

Let g_e = 1 - (1 - P(K>0 at e))^8 - 0.05, the most detection any signal can add in e.
A target of very large strength confined to environment m gives regret (1 - q_m) g_m. The minimax rule equalizes this over its support and gives zero weight where g_e is below the value. Because every non-negative target keeps detection in each e between 0.05 and 0.05 + g_e, that rule also bounds all other targets.

Computed value: **94.63 probability points** of worst-case expected regret. The rule is a fixed randomization with weights from 0 to 0.00392 (uniform is 0.00391). No probe data enter it.

So the objective as posed is **not identifiable**.

## 4. What probes can identify, and why some transfer happens

Probes identify the response of the noise and detector to known inputs. If the signal simply adds to the noise, noise-only recordings with signals added afterwards give the same information.

For a weak target whose amplitude a_t does not depend on e:

P_e = 0.05 + (1 - a1)^7 * J(e) * sum_t a_t + smaller terms,

where a1 = 1 - 0.95^(1/8) is the per-observation false-alarm rate (the same in every environment by calibration) and J(e) = sum_k P(K=k) phi(c_e / sd_ek) / sd_ek.

The ranking of environments is then J(e), whatever the signal's shape in time. J peaks at N = 6, as does detection of a signal of amplitude 0.001. This is why transfer to weak and decaying signals works.

For s_e(t) = h(e) a_t the ranking is J(e) h(e). It depends entirely on h, which no probe observes.

A probe can stand in for h only if the target passes through the same environment-dependent channel as the probe and its source does not depend on e. That is ordinary channel identification, and it is an assumption about the target that probe data cannot test.

## 5. The bounded problem

For a stated class G of targets, minimizing worst-case regret over G is well posed: a linear program over selection probabilities. It needs the noise law and the class; probes only help estimate the noise law.

**Arbitrary amplitude in each environment within a range** (constant in time; exact, since worst cases put the top of the range in one environment and the bottom elsewhere):

| Range | Minimax regret | Nominal probe choice (N=5), worst case | Uniform, worst case |
|---|---|---|---|
| 4 | 0.00 | 0.00 | 31.97 |
| 3.8 to 4.2 | 4.49 | 6.25 | 35.47 |
| 3.6 to 4.4 | 9.59 | 12.53 | 39.05 |
| 3 to 5 | 24.92 | 30.80 | 50.03 |
| 2 to 8 | 67.28 | 78.51 | 88.14 |
| 1 to 16 | 86.47 | 90.81 | 93.96 |

A 5% uncertainty in amplitude per environment already costs 4.49 points out of about 41.

**Smooth class** s_e = 4 (N/5)^beta, beta from 0 to beta_max (11 grid values):

| beta_max | Minimax regret | Nominal probe choice, worst case | Environments used |
|---|---|---|---|
| 0.25 | 0.64 | 4.19 | 6, 7 |
| 0.50 | 2.37 | 14.13 | 7, 8 |
| 0.75 | 6.06 | 32.95 | 9, 10 |
| 1.00 | 11.23 | 58.60 | 11, 12 |

A smooth, believed class makes robust selection far better than following one probe. The gain comes from the class assumption and the minimax calculation, both standard, and not from probing.
