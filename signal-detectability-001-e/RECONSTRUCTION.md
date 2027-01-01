# 001-E Phase 1: independent reconstruction

Synthetic only. Code: `detect_model.py`, `run_analysis.py`; numbers: `results.json`.
The code and outputs of 001-A to 001-D were not available, so the model was rebuilt from the dispatch text.

## A missing assumption, recovered

The dispatch does not name the detection statistic. One detector reproduces all four reported oracle values to two decimals:

- the detector does **not** see K;
- it alarms if any usable observation in the window exceeds one raw threshold c_N;
- c_N gives exactly 5% false alarm over the window, with P(K = 0) included in the calibration.

| Signal (rho = 0.1) | Selected: reported / rebuilt | Oracle: reported / rebuilt | Oracle N |
|---|---|---|---|
| Original | 40.77 / 40.73 | 41.00 / 41.00 | 5 |
| Weak | 16.12 / 16.11 | 16.23 / 16.23 | 6 |
| Decaying | 14.11 / 14.10 | 14.17 / 14.17 | 6 |
| Collective | 11.32 / 11.40 | 29.87 / 29.87 | 256 (grid edge) |

"Selected" differs only by random sampling. A Monte Carlo check of 400,000 windows at four points agrees with the exact formula, with false alarm 4.93% to 5.04%.

Absolute numbers depend on this choice. A detector that sees K gives 47.63% (threshold ignoring K = 0) or 49.12% (calibrated) for the original signal. The collective value is unchanged.

## Assumptions that produce the findings

| Assumption | What it forces |
|---|---|
| Variance N(1 + rho(N-1)) rises with N | Fixed-strength signals get harder to detect as N grows |
| Measurement term 16/K | The interior optimum. Without it, detection falls monotonically and the best N is 1 |
| K ~ Binomial(N, 0.5), K = 0 unusable | Moves the optimum and the level. With every participant observed the best N is 3, at 65.57% |
| Collective amplitude N/4 | Detection rises over all 1 to 256; the "optimum" is the edge of the grid |
| rho | Sets the collective ceiling: signal/noise tends to 1/(4 sqrt(rho)), or grows without bound at rho = 0 |

## By correlation level (oracle probability, best N)

| rho | Original | Weak | Decaying | Collective |
|---|---|---|---|---|
| 0.0 | 48.49 (8) | 18.46 (9) | 16.34 (8) | 100.00 (256) |
| 0.1 | 41.00 (5) | 16.23 (6) | 14.17 (6) | 29.87 (256) |
| 0.3 | 37.24 (3) | 15.29 (2) | 13.19 (3) | 15.55 (256) |
| 0.6 | 36.14 (2) | 15.09 (2) | 12.97 (2) | 11.46 (256) |

Absolute capability is low. At rho = 0.1 the best environment misses 59% of original signals and 84% of weak ones. Expected first-alarm time at the best N, counting a miss as 9: original 7.01, weak 8.25, decaying 8.10, collective 7.59.

## Simple selectors (rho = 0.1)

| Selector | N | Original | Weak | Decaying | Collective |
|---|---|---|---|---|---|
| Probe optimum = analytic noise model | 5 | 41.00 | 16.12 | 14.15 | 10.63 |
| Minimum observed variance | 4 | 40.07 | 15.82 | 13.88 | 9.09 |
| Maximum availability | 104 | 6.84 | 5.86 | 5.55 | 28.87 |
| Participation-dependent probe (N/4) | 256 | 5.71 | 5.34 | 5.22 | 29.87 |
| Uniform random (mean) | any | 9.03 | 6.56 | 6.10 | 27.81 |

Simulated probing uses 256 x 2,500 x 8 = 5,120,000 observation slots per selection and lands 0.27 points below what the noise model gives by calculation.
For the collective signal, uniform random selection beats the constant probe.

## Earlier findings, classified

| Finding | Reconstruction | Kind |
|---|---|---|
| 001-A fixed signals fade with participation | Holds above the peak N, not below it | Consequence of the variance formula |
| 001-A growing signals can do the opposite | Holds for N/4 | Consequence |
| 001-B intermediate optimum | Holds | Consequence of the 16/K term |
| 001-C favorable environments found with no signal | Not reconstructed numerically: the dispatch does not define the quality score | Any label-free score depends only on the noise law, so it cannot change when a signal is absent |
| 001-D transfer to weak and decaying, not collective | Holds | Consequence (see IDENTIFIABILITY.md, result 4) |

None of these is an empirical discovery. Each follows from the stated model.
