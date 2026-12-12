"""Forecasting for the app: train the final model on days before a moment, forecast 1h / 3h / 24h.

Used by app.py. Every model is trained only on days before the forecast day, as a
nightly-retrained app would be.
"""
import json

import numpy as np
import pandas as pd
import requests

import dataset as D
import evaluate as E

MODEL = E.PROPOSED                                   # "rf_resid"
CHOSEN = json.loads((E.RES / "chosen_params.json").read_text())
BAND_NAMES = ["not busy", "busy", "very busy"]
DAY_URL = "https://apps.campusrec.illinois.edu/FacilityInfo/api/occupancy/day/" + D.ARC_ID
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


class Forecaster:
    def __init__(self, data_dir=D.DATA_DIR):
        self.data_dir = data_dir
        self.reload()

    def reload(self):
        """Read the data clone again (after a git pull)."""
        self.tables = D.build(self.data_dir)
        self.readings = D.load_readings(self.data_dir)
        self.curve = D.TypicalCurve(self.data_dir)
        self._models = {}

    def model(self, h, day):
        """rf_resid for horizon h, trained on every sample whose target is before `day`."""
        key = (h, day)
        if key not in self._models:
            train = E.usable(self.tables[h])
            train = train[train.date < day]
            cols = E.features(E.ALL_GROUPS)
            m = E.make_model("rf", CHOSEN[h][MODEL], cols)
            m.fit(train[cols], train["y"] - train["typ_target"])
            self._models[key] = (m, cols)
        return self._models[key]

    def forecast(self, origin, y_extra=None, weather=None):
        origin = pd.Timestamp(origin)
        rows = D.build(self.data_dir, origin=origin, y_extra=y_extra)
        out = []
        for h, r in rows.items():
            if r.empty:                              # target falls outside opening hours
                continue
            r = r.copy()
            if weather is not None:                  # fill weather the archive does not have yet
                hour = r.target.dt.floor("h")
                for v in D.WEATHER_VARS + ["precip_prev3h"]:
                    r["w_" + v] = r["w_" + v].fillna(hour.map(weather[v]))
            m, cols = self.model(h, origin.normalize())
            pred = float(m.predict(r[cols])[0] + r.typ_target.iloc[0])
            actual = r.y.iloc[0]
            out.append({"horizon": h, "target": r.target.iloc[0], "curve": float(r.typ_target.iloc[0]),
                        "forecast": pred, "band": BAND_NAMES[int(D.band(pred))],
                        "actual": None if np.isnan(actual) else float(actual)})
        return out

    def curve_series(self, origin, end):
        """The site's typical curve as shown at `origin`, for origin's day through `end`'s day."""
        grid = D.open_grid(origin.normalize(), end.normalize(), set())
        return pd.Series([self.curve.at(t, origin) for t in grid], index=grid)


def live_readings():
    """Today's 30-min ARC series from the Campus Rec API (None if closed or unreachable)."""
    try:
        r = requests.get(DAY_URL, timeout=20)
        r.raise_for_status()
        recs = r.json()
    except Exception:
        return None
    if not recs:
        return None
    s = pd.Series({pd.Timestamp(str(x["dateIntervalEnd"])[:19]): float(x["count"]) for x in recs})
    return s.sort_index()


def live_weather():
    """Hourly Open-Meteo forecast for the ARC, yesterday to two days ahead (CC BY 4.0)."""
    p = dict(latitude=40.1013, longitude=-88.2405, timezone="America/Chicago",
             hourly=",".join(D.WEATHER_VARS), past_days=1, forecast_days=3)
    try:
        h = requests.get(WEATHER_URL, params=p, timeout=20).json()["hourly"]
    except Exception:
        return None
    w = pd.DataFrame(h).assign(time=lambda d: pd.to_datetime(d.time)).set_index("time")
    w["precip_prev3h"] = w["precipitation"].rolling(3, min_periods=1).sum().shift(1)
    return w
