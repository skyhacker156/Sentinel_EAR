# MARKET-012 review (RETROSPECTIVE_EXPLORATORY, one IEX session)

Seal `5960405711b100df`; detections `5bb842a862ca1a6d`; manifest `5a834c6d73e3d1290968e462c01c34ac5465fdcc4665c93ac4d8640db5f89c81`.
IEX top of book only; associations, not mechanisms. D1 and D2 overlap heavily.

## D1

**Decision (protocol rule): INCONCLUSIVE (too few matched usable C2 pairs at delays >= 5 s)**

MARKET-011 reproduction: OK (reproduced {'primary': (397, 289, 116), 'activity_matched': (387, 280, 107)}; expected {'primary': (397, 289, 116), 'activity_matched': (387, 280, 107)}).
Effective: 451 cases, 408 clusters, 9 symbols; next onset within 61 s for 107 cases.

### C0 (matched 397 of 451; unmatched {'market011_rule': 54})

| delay | n uncond | case % | ctrl % | delta pp | 95% cluster boot | n stable | delta pp stable | excl. NVDA delta | detection-anchored delta |
|---|---|---|---|---|---|---|---|---|---|
| 0s | 397 | 72.8 | 29.22 | 43.58 | [36.93, 50.0] | 397 | 43.58 | 49.39 | -26.95 |
| 0.1s | 384 | 36.72 | 18.75 | 17.97 | [12.34, 23.92] | 144 | 25.0 | 11.72 | 3.65 |
| 0.5s | 364 | 32.14 | 17.03 | 15.11 | [9.09, 20.66] | 78 | 12.82 | 8.44 | 8.52 |
| 1s | 351 | 32.48 | 17.66 | 14.81 | [8.86, 21.02] | 54 | 16.67 | 5.61 | 12.54 |
| 5s | 269 | 29.0 | 17.84 | 11.15 | [4.48, 17.74] | 9 | 22.22 | 7.14 | 11.27 |
| 10s | 254 | 25.59 | 20.87 | 4.72 | [-2.39, 11.49] | 3 | 0.0 | 3.85 | 4.86 |
| 30s | 220 | 28.18 | 22.27 | 5.91 | [-1.83, 13.57] | 1 | 100.0 | 1.87 | 5.02 |
| 60s | 189 | 25.93 | 26.98 | -1.06 | [-8.7, 6.28] | 0 | None | 2.33 | 1.59 |

### C1 (matched 434 of 451; unmatched {'no_same_dollar_spread': 8, 'candidates_in_episodes_motivating_or_unusable': 9})

| delay | n uncond | case % | ctrl % | delta pp | 95% cluster boot | n stable | delta pp stable | excl. NVDA delta | detection-anchored delta |
|---|---|---|---|---|---|---|---|---|---|
| 0s | 434 | 73.73 | 38.48 | 35.25 | [28.94, 41.01] | 434 | 35.25 | 41.6 | -36.18 |
| 0.1s | 434 | 37.33 | 23.04 | 14.29 | [8.7, 19.5] | 148 | 26.35 | 9.92 | 0.46 |
| 0.5s | 434 | 31.57 | 20.28 | 11.29 | [5.76, 16.43] | 85 | 10.59 | 9.16 | 5.53 |
| 1s | 434 | 31.8 | 18.89 | 12.9 | [7.85, 17.91] | 59 | 18.64 | 8.78 | 10.37 |
| 5s | 373 | 27.88 | 21.72 | 6.17 | [0.27, 11.89] | 13 | 23.08 | 2.96 | 7.96 |
| 10s | 377 | 28.12 | 21.75 | 6.37 | [0.27, 12.14] | 2 | 0.0 | 6.8 | 3.5 |
| 30s | 368 | 26.09 | 19.84 | 6.25 | [0.82, 12.3] | 0 | None | 7.14 | 4.05 |
| 60s | 381 | 20.47 | 24.15 | -3.67 | [-9.02, 1.62] | 0 | None | 1.43 | -1.05 |

### C2 (matched 257 of 451; unmatched {'no_same_dollar_spread': 159, 'case_anchor_features_unavailable': 9, 'candidates_in_episodes_motivating_or_unusable': 22, 'prior_instability_bucket': 2, 'spread_excursion': 1, 'prior5s_activity': 1})

| delay | n uncond | case % | ctrl % | delta pp | 95% cluster boot | n stable | delta pp stable | excl. NVDA delta | detection-anchored delta |
|---|---|---|---|---|---|---|---|---|---|
| 0s | 257 | 74.32 | 41.63 | 32.68 | [25.29, 40.62] | 257 | 32.68 | 44.79 | -37.74 |
| 0.1s | 257 | 45.91 | 26.85 | 19.07 | [12.02, 26.64] | 99 | 30.3 | 12.5 | 6.61 |
| 0.5s | 257 | 41.25 | 26.07 | 15.18 | [7.81, 22.78] | 50 | 24.0 | 15.62 | 10.89 |
| 1s | 257 | 41.25 | 23.35 | 17.9 | [10.81, 24.81] | 30 | 23.33 | 11.46 | 16.34 |
| 5s | 243 | 33.74 | 24.69 | 9.05 | [1.23, 17.55] | 9 | 11.11 | 4.82 | 11.84 |
| 10s | 238 | 36.13 | 25.63 | 10.5 | [2.12, 18.57] | 2 | 0.0 | 11.54 | 5.08 |
| 30s | 240 | 30.83 | 27.08 | 3.75 | [-3.75, 10.92] | 0 | None | -1.27 | 1.24 |
| 60s | 235 | 25.11 | 28.09 | -2.98 | [-10.3, 5.08] | 0 | None | -2.67 | 1.7 |

## D2

**Decision (protocol rule): INCONCLUSIVE (too few matched usable C2 pairs at delays >= 5 s)**

MARKET-011 reproduction: OK (reproduced {'primary': (473, 372, 134), 'activity_matched': (464, 366, 132)}; expected {'primary': (473, 372, 134), 'activity_matched': (464, 366, 132)}).
Effective: 530 cases, 473 clusters, 9 symbols; next onset within 61 s for 141 cases.

### C0 (matched 473 of 530; unmatched {'market011_rule': 57})

| delay | n uncond | case % | ctrl % | delta pp | 95% cluster boot | n stable | delta pp stable | excl. NVDA delta | detection-anchored delta |
|---|---|---|---|---|---|---|---|---|---|
| 0s | 473 | 78.65 | 28.33 | 50.32 | [44.92, 55.63] | 473 | 50.32 | 56.68 | -27.27 |
| 0.1s | 448 | 39.51 | 17.19 | 22.32 | [16.96, 27.46] | 148 | 30.41 | 17.74 | 9.15 |
| 0.5s | 420 | 32.86 | 16.67 | 16.19 | [11.03, 22.65] | 76 | 11.84 | 12.4 | 12.14 |
| 1s | 396 | 33.84 | 19.19 | 14.65 | [9.64, 20.0] | 58 | 18.97 | 11.59 | 13.89 |
| 5s | 295 | 32.2 | 24.41 | 7.8 | [1.01, 14.72] | 10 | 10.0 | 4.86 | 9.4 |
| 10s | 265 | 28.3 | 26.42 | 1.89 | [-4.15, 8.37] | 5 | 20.0 | 0.0 | 4.14 |
| 30s | 245 | 27.35 | 26.12 | 1.22 | [-5.88, 8.61] | 1 | 0.0 | -0.99 | 4.98 |
| 60s | 226 | 22.57 | 32.74 | -10.18 | [-17.78, -3.51] | 0 | None | -4.65 | -7.89 |

### C1 (matched 514 of 530; unmatched {'no_same_dollar_spread': 5, 'candidates_in_episodes_motivating_or_unusable': 11})

| delay | n uncond | case % | ctrl % | delta pp | 95% cluster boot | n stable | delta pp stable | excl. NVDA delta | detection-anchored delta |
|---|---|---|---|---|---|---|---|---|---|
| 0s | 514 | 78.99 | 40.86 | 38.13 | [32.81, 43.11] | 514 | 38.13 | 41.72 | -39.69 |
| 0.1s | 514 | 41.25 | 22.37 | 18.87 | [13.75, 24.12] | 156 | 27.56 | 11.72 | 4.86 |
| 0.5s | 514 | 33.27 | 18.09 | 15.18 | [9.85, 20.04] | 79 | 17.72 | 11.38 | 11.67 |
| 1s | 514 | 33.46 | 19.26 | 14.2 | [9.52, 19.57] | 57 | 22.81 | 9.66 | 13.62 |
| 5s | 450 | 30.89 | 25.33 | 5.56 | [0.22, 10.94] | 8 | 0.0 | 5.31 | 6.95 |
| 10s | 451 | 25.94 | 20.84 | 5.1 | [0.44, 10.33] | 4 | 0.0 | 6.99 | 5.27 |
| 30s | 445 | 23.82 | 17.3 | 6.52 | [2.0, 11.83] | 1 | 0.0 | 2.69 | 7.92 |
| 60s | 456 | 22.37 | 25.22 | -2.85 | [-7.76, 2.65] | 0 | None | 1.28 | -1.09 |

### C2 (matched 284 of 530; unmatched {'no_same_dollar_spread': 212, 'case_anchor_features_unavailable': 8, 'prior_instability_bucket': 6, 'candidates_in_episodes_motivating_or_unusable': 19, 'prior5s_activity': 1})

| delay | n uncond | case % | ctrl % | delta pp | 95% cluster boot | n stable | delta pp stable | excl. NVDA delta | detection-anchored delta |
|---|---|---|---|---|---|---|---|---|---|
| 0s | 284 | 81.34 | 42.25 | 39.08 | [31.67, 46.88] | 284 | 39.08 | 44.57 | -40.49 |
| 0.1s | 284 | 50.0 | 27.11 | 22.89 | [15.55, 30.0] | 91 | 29.67 | 18.48 | 8.45 |
| 0.5s | 284 | 39.44 | 25.35 | 14.08 | [6.97, 21.28] | 37 | 21.62 | 13.04 | 13.73 |
| 1s | 284 | 44.37 | 26.06 | 18.31 | [10.56, 26.12] | 24 | 41.67 | 16.3 | 17.96 |
| 5s | 270 | 37.04 | 30.74 | 6.3 | [-1.85, 13.7] | 4 | 0.0 | 6.41 | 7.81 |
| 10s | 271 | 30.26 | 28.41 | 1.85 | [-5.15, 8.96] | 2 | 0.0 | 8.64 | 2.6 |
| 30s | 268 | 29.48 | 26.49 | 2.99 | [-4.15, 9.74] | 1 | 0.0 | 7.69 | 4.15 |
| 60s | 266 | 25.56 | 30.08 | -4.51 | [-10.73, 2.62] | 0 | None | -1.32 | -1.13 |

Same-side outward >= 5 bp within each 1 s window. Full detail (opposite side, midpoint, spread, 2 and 10 bp, censoring, strata, per-symbol, adequacy, oscillation) is in MARKET012_review.json.
