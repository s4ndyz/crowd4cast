#!/usr/bin/env python3
"""Turn results/<stage>_summary.csv and <stage>_tests.csv into markdown tables for the report.

Usage: python report_tables.py test      (or dev / dryrun)  -> results/<stage>_tables.md
"""
import sys

import pandas as pd

from evaluate import BASELINES, ML, PROPOSED, RES

NAMES = {"curve": "typical curve (site)", "persistence": "persistence", "ridge": "ridge",
         "ridge_resid": "ridge_resid", "rf": "rf", "rf_resid": "rf_resid (proposed)"}
H = ["1h", "3h", "24h"]


def table(df, index, columns, fmt):
    cols = list(df.columns)
    lines = ["| " + " | ".join([index] + cols) + " |", "|" + "---|" * (len(cols) + 1)]
    for i, r in df.iterrows():
        lines.append("| " + " | ".join([str(i)] + [fmt(v) for v in r]) + " |")
    return "\n".join(lines)


def main(stage):
    s = pd.read_csv(RES / f"{stage}_summary.csv")
    t = pd.read_csv(RES / f"{stage}_tests.csv")
    order = BASELINES + ML
    out = [f"# {stage} results\n"]
    n = s.groupby("horizon").agg(days=("n_days", "first"), samples=("n", "first")).reindex(H)
    out.append("Days / samples per horizon: " +
               ", ".join(f"{h}: {int(r.days)} / {int(r.samples)}" for h, r in n.iterrows()) + "\n")

    def pivot(col):
        p = s.pivot(index="model", columns="horizon", values=col).reindex(order)[H]
        p.index = [NAMES[m] for m in p.index]
        return p

    for col, title, f in [("daily_MAE_mean", "Daily MAE (pp), mean over days", "{:.2f}"),
                          ("RMSE", "RMSE (pp), all samples", "{:.2f}"),
                          ("band_acc", "Busy-band accuracy", "{:.3f}"),
                          ("band_macroF1", "Busy-band macro-F1", "{:.3f}")]:
        p = pivot(col)
        best = p.min() if col in ("daily_MAE_mean", "RMSE") else p.max()   # bold every tie
        out.append(f"## {title}\n")
        rows = p.apply(lambda r: [("**" + f.format(v) + "**") if f.format(v) == f.format(best[h]) else f.format(v)
                                  for h, v in r.items()], axis=1, result_type="expand")
        rows.columns = H
        out.append(table(rows, "model", H, str) + "\n")

    out.append(f"## Paired tests: {PROPOSED} vs each model (daily MAE)\n")
    out.append("gain = other's daily MAE − proposed's (positive = proposed better); "
               "Wilcoxon signed-rank, Holm-corrected within each horizon.\n")
    t = t.assign(gain=t.daily_MAE_diff.map("{:+.2f}".format),
                 ci=t.ci_lo.map("{:.2f}".format) + " .. " + t.ci_hi.map("{:.2f}".format),
                 better_days=t.wins.astype(str) + "/" + t.days.astype(str),
                 p=t.p_wilcoxon.map("{:.3f}".format), p_holm=t.p_holm.map("{:.3f}".format))
    t["vs"] = t["vs"].map(NAMES)
    t = t.set_index(["horizon", "vs"])[["gain", "ci", "better_days", "p", "p_holm"]]
    t.index = [f"{h} vs {v}" for h, v in t.index]
    out.append(table(t, "comparison", list(t.columns), str) + "\n")

    path = RES / f"{stage}_tables.md"
    path.write_text("\n".join(out))
    print(path.read_text())


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "test")
