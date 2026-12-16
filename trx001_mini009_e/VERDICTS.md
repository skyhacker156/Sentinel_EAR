# MINI-009-E | Prediction verdicts

Values in minutes, with paired 95% stationary day-block bootstrap intervals. Positive values support each named prediction. The two descriptive comparisons have no multiplicity adjustment. Raw contrasts and all practical labels are in [aggregate.json](run/aggregate.json).

| Prediction | Seed 1 | Seed 2 | Seed 3 | Verdict |
|---|---:|---:|---:|---|
| P480 frozen harm | 0.219863 [0.195168, 0.244877] | 0.183184 [0.155560, 0.212118] | 0.230137 [0.198470, 0.261454] | SUPPORTED |
| P480 loss of observer benefit | 0.437961 [0.368289, 0.506743] | 0.357967 [0.273351, 0.444828] | 0.439347 [0.346912, 0.533961] | SUPPORTED |
| P60 decline vs P120 | 0.073277 [0.049082, 0.093484] | 0.058603 [0.034634, 0.082942] | 0.084721 [0.049387, 0.120105] | SUPPORTED |
| P240 decline vs P120 | 0.101990 [0.072198, 0.132282] | 0.117757 [0.082248, 0.155393] | 0.134159 [0.095686, 0.175406] | SUPPORTED |

## Source pattern and frozen benefit

Source pattern CONFIRMED. Positive B means the frozen observer reduces MAE relative to its frozen baseline. Negative B means increased MAE. All twelve B intervals fall strictly within (−0.5, 0.5).

| P | Seed 1 | Seed 2 | Seed 3 |
|---|---:|---:|---:|
| 120 | 0.031640 [0.007875, 0.053416] | 0.029715 [0.009576, 0.050143] | 0.042824 [0.023024, 0.062419] |
| 60 | -0.041637 [-0.053758, -0.029366] | -0.028888 [-0.043042, -0.015387] | -0.041897 [-0.067159, -0.016819] |
| 240 | -0.070350 [-0.095328, -0.048238] | -0.088042 [-0.115308, -0.063124] | -0.091335 [-0.120902, -0.061233] |
| 480 | -0.219863 [-0.244877, -0.195168] | -0.183184 [-0.212118, -0.155560] | -0.230137 [-0.261454, -0.198470] |

P120 raw Spearman correlations in seed order were −0.167629, −0.146668 and −0.184011. The raw signal was inverted while the fitted observer helped.
