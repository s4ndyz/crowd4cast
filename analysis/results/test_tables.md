# test results

Days / samples per horizon: 1h: 10 / 289, 3h: 10 / 249, 24h: 10 / 309

## Daily MAE (pp), mean over days

| model | 1h | 3h | 24h |
|---|---|---|---|
| typical curve (site) | 9.69 | 10.64 | 8.82 |
| persistence | 6.51 | 12.91 | 7.14 |
| ridge | 4.83 | 5.93 | 4.94 |
| ridge_resid | 5.23 | 7.35 | 4.94 |
| rf | **4.03** | 5.74 | 4.65 |
| rf_resid (proposed) | 4.24 | **5.29** | **4.32** |

## RMSE (pp), all samples

| model | 1h | 3h | 24h |
|---|---|---|---|
| typical curve (site) | 16.44 | 17.63 | 15.61 |
| persistence | 8.89 | 16.16 | 11.63 |
| ridge | 7.88 | 11.20 | 7.04 |
| ridge_resid | 10.00 | 16.29 | 7.04 |
| rf | **5.55** | 7.88 | 7.72 |
| rf_resid (proposed) | 5.88 | **7.52** | **6.74** |

## Busy-band accuracy

| model | 1h | 3h | 24h |
|---|---|---|---|
| typical curve (site) | 0.789 | 0.755 | 0.803 |
| persistence | 0.875 | 0.775 | 0.874 |
| ridge | 0.934 | 0.859 | **0.913** |
| ridge_resid | 0.913 | 0.819 | **0.913** |
| rf | **0.938** | **0.871** | 0.900 |
| rf_resid (proposed) | 0.920 | **0.871** | 0.909 |

## Busy-band macro-F1

| model | 1h | 3h | 24h |
|---|---|---|---|
| typical curve (site) | 0.364 | 0.357 | 0.367 |
| persistence | 0.660 | 0.398 | 0.641 |
| ridge | 0.835 | 0.548 | 0.712 |
| ridge_resid | 0.830 | 0.525 | 0.712 |
| rf | **0.885** | **0.774** | 0.682 |
| rf_resid (proposed) | 0.808 | 0.766 | **0.720** |

## Paired tests: rf_resid vs each model (daily MAE)

gain = other's daily MAE − proposed's (positive = proposed better); Wilcoxon signed-rank, Holm-corrected within each horizon.

| comparison | gain | ci | better_days | p | p_holm |
|---|---|---|---|---|---|
| 1h vs typical curve (site) | +5.44 | 3.63 .. 7.12 | 9/10 | 0.004 | 0.016 |
| 1h vs persistence | +2.26 | 1.40 .. 3.20 | 10/10 | 0.002 | 0.010 |
| 1h vs ridge | +0.59 | -0.41 .. 1.93 | 7/10 | 0.557 | 1.000 |
| 1h vs ridge_resid | +0.98 | -0.51 .. 3.25 | 7/10 | 0.557 | 1.000 |
| 1h vs rf | -0.21 | -0.76 .. 0.30 | 5/10 | 0.846 | 1.000 |
| 3h vs typical curve (site) | +5.35 | 3.40 .. 7.25 | 9/10 | 0.004 | 0.016 |
| 3h vs persistence | +7.62 | 5.52 .. 9.68 | 10/10 | 0.002 | 0.010 |
| 3h vs ridge | +0.64 | -0.61 .. 2.66 | 5/10 | 0.770 | 0.770 |
| 3h vs ridge_resid | +2.07 | 0.20 .. 4.98 | 6/10 | 0.084 | 0.252 |
| 3h vs rf | +0.45 | -0.19 .. 0.94 | 9/10 | 0.084 | 0.252 |
| 24h vs typical curve (site) | +4.50 | 3.19 .. 5.69 | 10/10 | 0.002 | 0.010 |
| 24h vs persistence | +2.82 | 1.43 .. 4.28 | 10/10 | 0.002 | 0.010 |
| 24h vs ridge | +0.62 | 0.23 .. 1.03 | 8/10 | 0.037 | 0.082 |
| 24h vs ridge_resid | +0.62 | 0.22 .. 1.04 | 8/10 | 0.027 | 0.082 |
| 24h vs rf | +0.33 | -0.10 .. 0.75 | 6/10 | 0.193 | 0.193 |
