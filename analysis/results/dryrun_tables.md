# dryrun results

Days / samples per horizon: 1h: 3 / 83, 3h: 3 / 71, 24h: 3 / 89

## Daily MAE (pp), mean over days

| model | 1h | 3h | 24h |
|---|---|---|---|
| typical curve (site) | 5.86 | 6.06 | 5.63 |
| persistence | 4.55 | 9.43 | 7.30 |
| ridge | 3.06 | **3.26** | 4.68 |
| ridge_resid | **2.89** | 4.19 | 4.66 |
| rf | 3.61 | 4.60 | 4.86 |
| rf_resid (proposed) | 3.37 | 4.00 | **3.68** |

## RMSE (pp), all samples

| model | 1h | 3h | 24h |
|---|---|---|---|
| typical curve (site) | 9.07 | 9.59 | 8.79 |
| persistence | 6.11 | 11.53 | 10.40 |
| ridge | 4.09 | **4.17** | 7.32 |
| ridge_resid | **3.87** | 5.66 | 7.31 |
| rf | 4.60 | 6.96 | 7.36 |
| rf_resid (proposed) | 4.64 | 5.53 | **4.97** |

## Busy-band accuracy

| model | 1h | 3h | 24h |
|---|---|---|---|
| typical curve (site) | 0.892 | 0.873 | 0.899 |
| persistence | **0.928** | 0.845 | 0.899 |
| ridge | 0.928 | 0.930 | 0.921 |
| ridge_resid | 0.928 | 0.930 | 0.921 |
| rf | 0.928 | **0.958** | 0.933 |
| rf_resid (proposed) | 0.928 | 0.915 | **0.944** |

## Busy-band macro-F1

| model | 1h | 3h | 24h |
|---|---|---|---|
| typical curve (site) | 0.447 | 0.443 | 0.448 |
| persistence | **0.528** | 0.305 | 0.505 |
| ridge | 0.528 | 0.526 | 0.497 |
| ridge_resid | 0.528 | 0.565 | 0.497 |
| rf | 0.528 | **0.592** | 0.543 |
| rf_resid (proposed) | 0.528 | 0.508 | **0.545** |

## Paired tests: rf_resid vs each model (daily MAE)

gain = other's daily MAE − proposed's (positive = proposed better); Wilcoxon signed-rank, Holm-corrected within each horizon.

| comparison | gain | ci | better_days | p | p_holm |
|---|---|---|---|---|---|
| 1h vs typical curve (site) | +2.48 | 0.21 .. 5.08 | 3/3 | 0.250 | 1.000 |
| 1h vs persistence | +1.17 | -0.60 .. 2.35 | 2/3 | 0.500 | 1.000 |
| 1h vs ridge | -0.32 | -1.45 .. 0.26 | 2/3 | 1.000 | 1.000 |
| 1h vs ridge_resid | -0.49 | -1.70 .. 0.22 | 2/3 | 1.000 | 1.000 |
| 1h vs rf | +0.23 | -0.38 .. 0.71 | 2/3 | 0.750 | 1.000 |
| 3h vs typical curve (site) | +2.05 | 0.01 .. 4.91 | 3/3 | 0.250 | 1.000 |
| 3h vs persistence | +5.43 | 0.39 .. 8.93 | 3/3 | 0.250 | 1.000 |
| 3h vs ridge | -0.74 | -1.50 .. 0.52 | 1/3 | 0.500 | 1.000 |
| 3h vs ridge_resid | +0.19 | -0.42 .. 0.69 | 2/3 | 0.750 | 1.000 |
| 3h vs rf | +0.59 | 0.51 .. 0.72 | 3/3 | 0.250 | 1.000 |
| 24h vs typical curve (site) | +1.95 | -0.30 .. 3.92 | 2/3 | 0.500 | 1.000 |
| 24h vs persistence | +3.62 | 0.62 .. 8.01 | 3/3 | 0.250 | 1.000 |
| 24h vs ridge | +1.00 | -0.13 .. 2.90 | 2/3 | 0.500 | 1.000 |
| 24h vs ridge_resid | +0.98 | -0.17 .. 2.89 | 2/3 | 0.500 | 1.000 |
| 24h vs rf | +1.18 | -0.37 .. 2.01 | 2/3 | 0.500 | 1.000 |
