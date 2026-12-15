# TRX-001-EFF-B1 | Recommend C for ratification

Both candidates passed every §6 gate. Bounded dual HiGHS-IPM was fastest. The frozen solver remains A. This is a synthetic computational result on one BOS world and fold 0 only. No V1, production change, data acquisition or financial activity. HFX-001 STOP. Activation NONE.

[Pre-execution declaration](PLAN.md) at ba7a21ef97cca497fa57d52fde7558dfdf476df1. All 18 fits reached optimal status in separate processes. Aggregate elapsed 1,317.15 s including build. No guard triggered.

| Arm | M3 s | M4 s | M4x s | M4x speedup | Peak MB | Serial fit hours |
|---|---:|---:|---:|---:|---:|---:|
| A primal default |283.433|338.269|487.316|1.00×|678.88|245.82|
| B dual DS |5.487|10.067|16.612|29.34×|524.21|8.38|
| C dual IPM |2.973|7.998|12.978|37.55×|524.23|6.55|
| D primal IPM diagnostic |17.820|22.200|32.405|15.04×|680.16|16.35|

Times are medians for B and C and single fits otherwise. D shows that changing the algorithm alone accounted for a substantial speedup. C was another 2.50× faster than D on M4x.

| Fold 0 minutes | M3 MAE | M4 MAE | M4x MAE | ΔH | ΔH minus A |
|---|---:|---:|---:|---:|---:|
| A |3.801656|3.801348|3.786545|+0.000308|0|
| B |3.801420|3.801104|3.786432|+0.000316|+0.000008|
| C |3.800988|3.801040|3.786557|−0.000052|−0.000360|
| D |3.800733|3.800909|3.786534|−0.000176|−0.000484|

* E1. All three prediction vectors matched byte for byte within each candidate's two optimal runs.
* E2. Worst relative discrepancy of recomputed training loss versus A was 2.46e−15 for B and 1.68e−15 for C, below 1e−9.
* E3. Both M4x medians met 47 s and 10×. E4. Both peaks were below 1 decimal GB.
* E5. Across every optimal run, MAE ranges were 0.000923, 0.000439 and 0.000126 min respectively, below 0.01. ΔH spread was 0.000492 min, below 0.02. The sign changes close to zero. These results cannot establish direction stability for a sign-only gate elsewhere.
* Individual forecasts vary across arms. C versus A mean absolute prediction differences were 0.011518, 0.014811 and 0.016084 min, maxima 0.245088, 0.313525 and 0.276720 min. Matching objectives do not guarantee matching coefficients or predictions.

## Conditional projection and proposed amendment

Serial fit time uses 1,816 × measured M4x time. Adding 126 shared host builds at the measured 13.882 s per three-design build gives C about 7.03 h, B 8.87 h and A 246.31 h. This assumes V0-style reuse. Building afresh at that cost for every fit would put C near 13.55 h. Neither scenario includes full calibration, additional design work, bootstrap, audits, process management or I/O overhead beyond the measured build. Peak fit RSS excludes concurrent workers and campaign storage. No parallel speedup assumed.

Proposed §8.5 change only upon separate ratification. Minimize −yᵀd subject to Xᵀd=0 with each d in [−1,1], using SciPy linprog with CSR transpose, highs-ipm and default crossover. Recover β as negative equality marginals, predict X_test β, require optimality and retain the existing design, folds and scoring rules. Confirm the amendment delta before any V1 decision.

## Evidence and reproduction

[Fit records](fits.csv) include LP and recomputed losses, iterations, dimensions, prediction hashes, residual diagnostics and speedups. Zero uses absolute residual ≤1e−7 and inner additionally requires |d| < 1−1e−9 as in Claude's toy. [Gate results](results.json) · [World](run/world.json) · [Resource ledger](run/ledger.json) · [Lock](environment.lock).

For an independently authorized reproduction only, use a clean Linux directory with the locked environment and run python bench.py then python evaluate.py. The former builds one world and fresh run directory. The latter compares raw little-endian float64 predictions, paired ΔH by repeat, and all arm spreads. Binary predictions and sparse caches are regenerated locally. The original generator source through pair creation was retained with only the seed and module description changed. No benchmark rerun is authorized by this record. Verify the published snapshot with sha256sum -c SHA256SUMS before any reproduction. Timings and resource measurements vary.
