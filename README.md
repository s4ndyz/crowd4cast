# Crowd4Cast: how busy will the ARC be?

CS 441 (Fall 2026) final project. Forecasts occupancy of the ARC (UIUC's main campus gym)
1 hour, 3 hours and 24 hours ahead, as % of capacity and as the site's own busy bands
(< 60% / 60-90% / >= 90%), and compares ML models against the "typical" curve the Campus
Recreation site already publishes.

## Repository layout

| Path | What |
|---|---|
| `collect.py` | Collector (standard library only). Polls the public Campus Rec occupancy API and appends a row only when a value changes. |
| `.github/workflows/collect.yml` | Runs the collector on GitHub Actions and commits the data to the **`data` branch**. |
| `analysis/dataset.py` | Raw data -> 30-min grid -> one sample per (target time, horizon); features use only data available at forecast time. |
| `analysis/weather.py` | Downloads hourly weather forecasts from Open-Meteo. |
| `analysis/evaluate.py` | Hyperparameter search, rolling-origin validation, feature ablation, paired significance tests, final test. |
| `analysis/plots.py` | Figures for the report. |
| `analysis/app.py`, `analysis/forecast.py` | The app (proof of concept): a local web page with the live 1h/3h/24h forecast and busy level, and a replay of a past moment vs what happened. Run `python app.py`, open http://127.0.0.1:8000. |
| `analysis/external/` | Weather CSVs and the hand-coded academic calendar. |
| `analysis/results/`, `analysis/figures/` | Output tables and figures. |

## Data

All evaluation data were collected by this project; no ML dataset is used.

- **Occupancy**: [`data` branch](https://github.com/s4ndyz/crowd4cast/tree/data), collected since 2026-10-28
  from `https://apps.campusrec.illinois.edu/FacilityInfo/api/occupancy/` (public, no login):
  - `day.csv`: the day's full 30-min series for the ARC/CRCE (the modelling target)
  - `week.csv`: the site's hourly "typical" curve, kept with the time each value was first seen
  - `building.csv`, `zones.csv`: live snapshots; `polls.csv`: one row per request (status, errors)
- **Weather**: [Open-Meteo](https://open-meteo.com/) (CC BY 4.0): the historical-forecast API for
  1h/3h, and the previous-runs API (`*_previous_day1`, the forecast issued a day earlier) for 24h.
- **Calendar**: `analysis/external/calendar.csv`, hand-coded from the university calendar.

Known gaps: GitHub ran the 5-minute schedule only ~3-5 times a day, so until 2026-11-27 most
days were captured only up to the last poll (usually 19:00-21:00). Missing evening
intervals are treated as missing, never filled. Closing-time runs were added on
2026-11-27, but GitHub dropped most of them; from 2026-12-01 a local scheduled job (launchd) also
collected at 22:40 / 23:15 / 23:45 and pushed to the `data` branch (commits marked "(local)"). The
evening of 2026-11-30 (first test day) was lost. The ARC was closed for fall break 2026-11-21 to 11-29.

The final test uses 2026-11-30 to 12-09; the data were frozen on 12-10. The GitHub collector kept
running afterwards, but later rows do not change the results (each test day is predicted from
earlier days only, and the weather CSVs are committed).

## Results (final test, 11/30-12/9, run once)

Daily MAE in percentage points of capacity (lower is better):

| model | 1h | 3h | 24h |
|---|---|---|---|
| site's typical curve | 9.69 | 10.64 | 8.82 |
| persistence | 6.51 | 12.91 | 7.14 |
| ridge | 4.83 | 5.93 | 4.94 |
| rf | 4.03 | 5.74 | 4.65 |
| **rf_resid** (proposed) | 4.24 | 5.29 | 4.32 |

rf_resid beats the typical curve at every horizon (paired Wilcoxon on daily MAE, Holm-corrected
p <= 0.016); differences among the ML models are not significant. Full tables:
`analysis/results/test_tables.md`, `analysis/results/dev_tables.md`.

## Reproduce

```bash
git clone https://github.com/s4ndyz/crowd4cast.git
git clone -b data --single-branch https://github.com/s4ndyz/crowd4cast.git crowd4cast-data
pip install -r crowd4cast/analysis/requirements.txt
cd crowd4cast/analysis
python weather.py --end 2026-12-10        # optional: CSVs are committed
python evaluate.py dev                    # development folds, ~3 min
python evaluate.py check                  # test-window coverage only (no models, safe any time)
python evaluate.py dryrun                 # test procedure on the last dev fold (dryrun_* files)
python evaluate.py test                   # final held-out test (run once)
python plots.py dev && python plots.py test
python report_tables.py test             # markdown tables for the report
# or, on freeze day: ./finalize.sh (pull, weather, check, test, plots, tables)
```

`dataset.py` expects the data clone at `../../crowd4cast-data` (or pass `--data-dir`).

## Collector

```bash
python collect.py                               # one poll (auto: building+zones; day+week hourly)
python collect.py --sources all
python collect.py --report --data-dir ../crowd4cast-data   # health, update cadence, curve revisions
```
