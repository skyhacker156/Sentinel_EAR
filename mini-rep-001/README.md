# MINI-REP-001 · SIGN-MISMATCH DOMINANT

Evidence sufficient at 45cb8f82449c4b17fb0ac99e790789fb10e7f39b. All 69 manifest entries verified. Independent arithmetic from run/evidence_k{1,2,3}.npz matched 16 forward contrasts, both source effects and forward s* with their 95% intervals in every seed within 1e-12 absolute. The original 2,000 stationary day-block index draws per seed were reconstructed from frozen labels. No experiment reruns or new seeds.

Effects in minutes [95% CI], dimensionless s* and ratios of mean effects. D/Total measures recovery of the matched gap. D/Harm uses the smaller frozen-baseline gap and can exceed 100%.

| k | Harm | Total | Gain B | Gain C | Gain D | Gain Q | s* | D/Total | D/Harm |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.20307 [0.17905, 0.22731] | 0.67655 [0.59206, 0.75729] | 0.27384 [0.24973, 0.29808] | 0.47073 [0.42279, 0.51863] | 0.62507 [0.53376, 0.71379] | 0.01169 [0.01019, 0.01311] | -2.94449 [-3.22424, -2.58695] | 92.391% | 307.819% |
| 2 | 0.20045 [0.16996, 0.23444] | 0.62965 [0.51555, 0.74063] | 0.27350 [0.23832, 0.30884] | 0.45918 [0.39063, 0.52972] | 0.57092 [0.45729, 0.68922] | 0.01584 [0.01247, 0.01918] | -2.60745 [-2.89271, -2.28243] | 90.671% | 284.814% |
| 3 | 0.23601 [0.21471, 0.25437] | 0.65986 [0.56159, 0.76400] | 0.30991 [0.28596, 0.33531] | 0.51075 [0.46409, 0.55891] | 0.61667 [0.53786, 0.69737] | 0.02082 [0.01925, 0.02249] | -2.36209 [-2.55809, -2.15641] | 93.455% | 261.290% |

On available rows with nonzero gh, neither side of s* carries over half the absolute gh weight in (y − p0)/gh. All upper bounds are negative. Both source directions confirm. P0, PT, P1–P3, P4a, P4b and P5 pass, leaving only the dominant class. Recovery alone does not establish causation.

Inherited inputs include frozen predictions, arm errors, controls C1–C9 and fixture evidence. Classification is conditional on those controls. Run `python mini-rep-001/check.py` from the root with NumPy and SciPy.

MINI-010-E remains SOURCE-WEAK. Sequence CLOSED. HFX-001 STOP. All holds preserved. Activation NONE.
