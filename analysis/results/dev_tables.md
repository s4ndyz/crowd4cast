# dev results

Days / samples per horizon: 1h: 17 / 426, 3h: 17 / 358, 24h: 17 / 460

## Daily MAE (pp), mean over days

| model | 1h | 3h | 24h |
|---|---|---|---|
| typical curve (site) | 5.48 | 5.70 | 5.37 |
| persistence | 5.79 | 11.31 | 6.89 |
| ridge | 4.82 | 5.19 | 4.95 |
| ridge_resid | 5.03 | 5.23 | 4.97 |
| rf | **4.72** | 5.09 | 5.19 |
| rf_resid (proposed) | 4.83 | **5.00** | **4.45** |

## RMSE (pp), all samples

| model | 1h | 3h | 24h |
|---|---|---|---|
| typical curve (site) | 9.56 | 10.20 | 9.30 |
| persistence | 8.03 | 14.68 | 10.45 |
| ridge | **7.71** | 8.66 | **7.28** |
| ridge_resid | 8.64 | 9.21 | 7.31 |
| rf | 7.97 | **8.37** | 8.30 |
| rf_resid (proposed) | 8.43 | 8.88 | 7.39 |

## Busy-band accuracy

| model | 1h | 3h | 24h |
|---|---|---|---|
| typical curve (site) | **0.906** | 0.888 | 0.913 |
| persistence | 0.894 | 0.830 | 0.902 |
| ridge | 0.901 | 0.902 | 0.917 |
| ridge_resid | **0.906** | 0.891 | 0.920 |
| rf | 0.904 | **0.905** | 0.924 |
| rf_resid (proposed) | 0.904 | 0.891 | **0.933** |

## Busy-band macro-F1

| model | 1h | 3h | 24h |
|---|---|---|---|
| typical curve (site) | 0.533 | 0.530 | 0.535 |
| persistence | 0.545 | 0.316 | 0.670 |
| ridge | 0.578 | 0.610 | 0.701 |
| ridge_resid | 0.533 | 0.538 | 0.705 |
| rf | **0.633** | **0.696** | 0.673 |
| rf_resid (proposed) | 0.577 | 0.672 | **0.727** |

## Paired tests: rf_resid vs each model (daily MAE)

gain = other's daily MAE − proposed's (positive = proposed better); Wilcoxon signed-rank, Holm-corrected within each horizon.

| comparison | gain | ci | better_days | p | p_holm |
|---|---|---|---|---|---|
| 1h vs typical curve (site) | +0.65 | -0.05 .. 1.44 | 11/17 | 0.120 | 0.481 |
| 1h vs persistence | +0.96 | 0.20 .. 1.68 | 13/17 | 0.027 | 0.133 |
| 1h vs ridge | -0.01 | -0.57 .. 0.69 | 9/17 | 0.747 | 1.000 |
| 1h vs ridge_resid | +0.20 | -0.33 .. 0.85 | 11/17 | 0.517 | 1.000 |
| 1h vs rf | -0.11 | -0.55 .. 0.35 | 6/17 | 0.487 | 1.000 |
| 3h vs typical curve (site) | +0.70 | 0.01 .. 1.48 | 12/17 | 0.089 | 0.355 |
| 3h vs persistence | +6.31 | 4.88 .. 7.67 | 17/17 | 0.000 | 0.000 |
| 3h vs ridge | +0.19 | -0.38 .. 0.81 | 9/17 | 0.644 | 1.000 |
| 3h vs ridge_resid | +0.23 | -0.04 .. 0.52 | 11/17 | 0.159 | 0.478 |
| 3h vs rf | +0.09 | -0.42 .. 0.61 | 11/17 | 0.517 | 1.000 |
| 24h vs typical curve (site) | +0.91 | 0.40 .. 1.49 | 14/17 | 0.004 | 0.013 |
| 24h vs persistence | +2.44 | 1.01 .. 3.88 | 14/17 | 0.003 | 0.013 |
| 24h vs ridge | +0.50 | -0.01 .. 1.13 | 11/17 | 0.089 | 0.177 |
| 24h vs ridge_resid | +0.52 | -0.01 .. 1.19 | 11/17 | 0.159 | 0.177 |
| 24h vs rf | +0.74 | 0.46 .. 1.01 | 16/17 | 0.000 | 0.001 |
