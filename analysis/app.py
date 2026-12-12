#!/usr/bin/env python3
"""Crowd4Cast app: a small local web page with the final model's ARC forecasts.

  python app.py            then open http://127.0.0.1:8000

Live: today's readings from the Campus Rec API + the current Open-Meteo forecast; forecasts
1h / 3h / 24h after the latest reading. Replay: a past moment, compared with what happened.
Standard library server; nothing leaves this machine except the two API requests.
"""
import argparse
import html
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import pandas as pd

import dataset as D
import evaluate as E
import forecast as F

FC = None                                             # Forecaster, built at startup
DEFAULT_REPLAY = "2026-11-19T19:00"


def test_locked(t):
    """Test-window days stay hidden until the one-time final test has been run."""
    return E.TEST[0] <= f"{t:%Y-%m-%d}" <= E.TEST[1] and not (E.RES / "test_summary.csv").exists()


# ---- chart ---------------------------------------------------------------------------------
W, H, ML, MR, MT, MB = 880, 300, 44, 16, 14, 36


def chart(origin, fc, readings, replay):
    end = max([f["target"] for f in fc] + [origin])
    curve = FC.curve_series(origin, end)
    t0 = origin.normalize() + pd.Timedelta("6h")
    t1 = end.normalize() + pd.Timedelta("23h30min")
    seen = readings[(readings.index >= origin.normalize()) & (readings.index <= origin)]
    later = readings[(readings.index > origin) & (readings.index <= end)] if replay else readings.iloc[:0]
    vals = list(curve.dropna()) + list(seen) + list(later) + [f["forecast"] for f in fc]
    ymax = max(100, 10 * (int(max(vals, default=0)) // 10 + 1))

    def x(t):
        return ML + (t - t0) / (t1 - t0) * (W - ML - MR)

    def y(v):
        return MT + (1 - v / ymax) * (H - MT - MB)

    def paths(s):
        """One polyline per day, so no line is drawn across the closed night."""
        out = []
        for _, d in s.dropna().groupby(s.dropna().index.normalize()):
            out.append(" ".join(f"{x(t):.1f},{y(v):.1f}" for t, v in d.items()))
        return out

    g = []
    for v in range(0, ymax + 1, 20):                  # recessive grid
        g.append(f'<line class="grid" x1="{ML}" x2="{W - MR}" y1="{y(v):.1f}" y2="{y(v):.1f}"/>'
                 f'<text class="tick" x="{ML - 6}" y="{y(v) + 4:.1f}" text-anchor="end">{v}%</text>')
    for v, name in zip(D.BANDS, ["busy", "very busy"]):
        g.append(f'<line class="band" x1="{ML}" x2="{W - MR}" y1="{y(v):.1f}" y2="{y(v):.1f}"/>'
                 f'<text class="tick" x="{W - MR}" y="{y(v) - 4:.1f}" text-anchor="end">{name} ≥ {v}%</text>')
    for day in pd.date_range(t0.normalize(), t1.normalize()):
        for hh in (6, 12, 18):
            t = day + pd.Timedelta(hours=hh)
            if t0 <= t <= t1:
                lab = f"{t:%a %b} {t.day}, {hh:02d}:00" if hh == 6 else f"{hh:02d}:00"
                g.append(f'<line class="xtick" x1="{x(t):.1f}" x2="{x(t):.1f}" y1="{H - MB}" y2="{H - MB + 4}"/>'
                         f'<text class="tick" x="{x(t):.1f}" y="{H - MB + 17}" text-anchor="middle">{lab}</text>')
    g.append(f'<line class="axis" x1="{ML}" x2="{W - MR}" y1="{H - MB}" y2="{H - MB}"/>')
    g.append(f'<line class="now" x1="{x(origin):.1f}" x2="{x(origin):.1f}" y1="{MT}" y2="{H - MB}"/>'
             f'<text class="tick" x="{x(origin) + 4:.1f}" y="{MT + 10}">{"then" if replay else "now"}</text>')
    for p in paths(curve):
        g.append(f'<polyline class="curve" points="{p}"/>')
    for p in paths(seen):
        g.append(f'<polyline class="seen" points="{p}"/>')
    for p in paths(later):
        g.append(f'<polyline class="later" points="{p}"/>')
    hits = []                                         # hover targets larger than the marks
    for t, v in pd.concat([seen, later]).items():
        hits.append((t, f"{t:%a %H:%M} · observed {v:.0f}%" + (f" · curve {curve.get(t):.0f}%" if t in curve.index else "")))
    pts = [(x(f["target"]), y(f["forecast"])) for f in fc]
    boxes = []                                        # placed label boxes (x0, y0, x1, y1)

    def free(bx):
        hit_box = any(bx[0] < b[2] and b[0] < bx[2] and bx[1] < b[3] and b[1] < bx[3] for b in boxes)
        hit_pt = any(bx[0] - 6 < px < bx[2] + 6 and bx[1] - 6 < py < bx[3] + 6 for px, py in pts)
        return not (hit_box or hit_pt)

    for f, (tx, ty) in zip(fc, pts):
        text = f'{f["horizon"]}: {f["forecast"]:.0f}%'
        w = 7 * len(text)
        for dx, dy in ((8, -8), (8, 18), (-8 - w, -8), (-8 - w, 18), (0, -16)):
            bx = (tx + dx, ty + dy - 11, tx + dx + w, ty + dy + 2)
            if free(bx):
                break
        boxes.append(bx)
        g.append(f'<circle class="fc" cx="{tx:.1f}" cy="{ty:.1f}" r="5"/>'
                 f'<text class="label" x="{bx[0]:.1f}" y="{bx[3] - 2:.1f}">{text}</text>')
        tip = f'{f["target"]:%a %H:%M} · forecast {f["forecast"]:.0f}% ({f["band"]}) · curve {f["curve"]:.0f}%'
        if f["actual"] is not None:
            tip += f' · actual {f["actual"]:.0f}%'
        g.append(f'<circle class="hit" cx="{tx:.1f}" cy="{ty:.1f}" r="12" data-tip="{html.escape(tip)}"/>')
    for t, tip in hits:
        g.append(f'<circle class="hit" cx="{x(t):.1f}" cy="{y(readings[t]):.1f}" r="7" data-tip="{html.escape(tip)}"/>')
    legend = ['<span><i class="k-seen"></i>observed</span>',
              '<span><i class="k-curve"></i>typical curve (Campus Rec site)</span>',
              '<span><i class="k-fc"></i>forecast</span>']
    if replay:
        legend.insert(1, '<span><i class="k-later"></i>what happened after</span>')
    return (f'<div class="legend">{"".join(legend)}</div>'
            f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Occupancy and forecasts; the table below has the same numbers">'
            + "".join(g) + "</svg>")


# ---- page ----------------------------------------------------------------------------------
CSS = """
:root { --bg:#fff; --text:#191919; --muted:#666; --rule:#e4e4e4; --grid:#efefef;
        --seen:#257de0; --fc:#f47230; --curve:#9a9a9a; --band:#c9c9c9; }
@media (prefers-color-scheme: dark) {
  :root { --bg:#191919; --text:#efefef; --muted:#9c9c9c; --rule:#333; --grid:#2a2a2a;
          --seen:#338ced; --fc:#e76624; --curve:#7a7a7a; --band:#4a4a4a; } }
body { background:var(--bg); color:var(--text); font:15px/1.5 -apple-system, "Helvetica Neue", Arial, sans-serif;
       max-width:900px; margin:32px auto; padding:0 16px; }
h1 { font-size:20px; font-weight:600; margin:0 0 4px; }
.sub, .note, footer { color:var(--muted); font-size:13px; }
form { display:flex; gap:12px; align-items:center; flex-wrap:wrap; margin:20px 0 8px;
       padding:12px 0; border-top:1px solid var(--rule); border-bottom:1px solid var(--rule); }
input, button, select { font:inherit; font-size:14px; }
button { padding:3px 10px; }
table { border-collapse:collapse; width:100%; margin:16px 0; font-variant-numeric:tabular-nums; }
th, td { text-align:right; padding:6px 10px; border-bottom:1px solid var(--rule); }
th:first-child, td:first-child, th:nth-child(2), td:nth-child(2) { text-align:left; }
th { font-weight:600; font-size:13px; color:var(--muted); }
.legend { display:flex; gap:18px; font-size:13px; color:var(--muted); margin:16px 0 4px; }
.legend i { display:inline-block; width:16px; height:0; border-top:2px solid; vertical-align:middle; margin-right:6px; }
.k-seen { border-color:var(--seen) !important; } .k-curve { border-color:var(--curve) !important; }
.k-later { border-color:var(--seen) !important; border-top-style:dotted !important; }
.k-fc { width:9px !important; height:9px !important; border:none !important; border-radius:50%; background:var(--fc); }
svg { width:100%; height:auto; display:block; }
svg text { fill:var(--muted); font-size:11px; }
svg .label { fill:var(--text); font-size:12px; paint-order:stroke; stroke:var(--bg); stroke-width:4px; stroke-linejoin:round; }
.grid { stroke:var(--grid); } .axis { stroke:var(--band); } .xtick { stroke:var(--band); }
.band { stroke:var(--band); stroke-dasharray:4 3; }
.now { stroke:var(--muted); stroke-dasharray:2 3; }
polyline { fill:none; stroke-width:2; stroke-linejoin:round; stroke-linecap:round; }
.curve { stroke:var(--curve); } .seen { stroke:var(--seen); }
.later { stroke:var(--seen); stroke-dasharray:2 4; opacity:.8; }
.fc { fill:var(--fc); stroke:var(--bg); stroke-width:2; }
.hit { fill:transparent; cursor:default; }
#tip { position:fixed; pointer-events:none; background:var(--bg); color:var(--text); border:1px solid var(--rule);
       padding:4px 8px; font-size:12px; display:none; white-space:nowrap; }
.err { color:#c0392b; }
.muted { color:var(--muted); font-size:13px; }
.now-row td { color:var(--muted); }
a { color:var(--seen); }
"""

JS = """
const tip = document.getElementById('tip');
document.querySelectorAll('.hit').forEach(c => {
  c.addEventListener('mouseenter', () => { tip.textContent = c.dataset.tip; tip.style.display = 'block'; });
  c.addEventListener('mousemove', e => { tip.style.left = (e.clientX + 12) + 'px'; tip.style.top = (e.clientY + 12) + 'px'; });
  c.addEventListener('mouseleave', () => { tip.style.display = 'none'; });
});
"""


def page(mode, at, body):
    sel = lambda m: " checked" if mode == m else ""
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Crowd4Cast · ARC occupancy forecast</title>
<meta name="viewport" content="width=device-width, initial-scale=1"><style>{CSS}</style></head>
<body>
<h1>How busy will the ARC be?</h1>
<div class="sub">Forecasts of ARC occupancy (% of capacity) 1 hour, 3 hours and 24 hours ahead. CS 441 final project.</div>
<form method="get">
  <label><input type="radio" name="mode" value="live"{sel("live")}> Live</label>
  <label><input type="radio" name="mode" value="replay"{sel("replay")}> Replay a past moment</label>
  <input type="datetime-local" name="at" value="{html.escape(at)}" step="1800" min="2026-10-29T06:00">
  <button type="submit">Forecast</button>
</form>
{body}
<footer>
<p>Model: random forest that predicts how far occupancy will be from the site's typical curve
(rf_resid), one per horizon, trained only on days before the forecast day. Busy levels use the
site's thresholds (60% and 90%).</p>
<p>Data: Campus Recreation occupancy feed (collected by this project since 2026-10-28) ·
weather by <a href="https://open-meteo.com/">Open-Meteo.com</a> (CC BY 4.0).</p>
</footer>
<div id="tip"></div><script>{JS}</script>
</body></html>"""


def table(fc, replay, origin, observed):
    """Forecast table; the first row is 0h, i.e. the reading at the forecast origin."""
    head = "<tr><th>Horizon</th><th>Time</th><th>Typical curve</th><th>Forecast</th><th>Busy level</th>"
    head += "<th>Actual</th><th>Forecast error</th><th>Curve error</th></tr>" if replay else "</tr>"
    curve0 = FC.curve.at(origin, origin)
    fc0 = "–" if replay else f'{observed:.0f}% <span class="muted">observed</span>'
    r0 = (f'<tr class="now-row"><td>0h (now)</td><td>{origin:%a %b %d, %H:%M}</td>'
          f'<td>{curve0:.0f}%</td><td>{fc0}</td><td>{F.BAND_NAMES[int(D.band(observed))]}</td>')
    if replay:
        r0 += f'<td>{observed:.0f}%</td><td>–</td><td>{curve0 - observed:+.1f}</td>'
    rows = [r0 + "</tr>"]
    for f in fc:
        r = (f'<tr><td>{f["horizon"]}</td><td>{f["target"]:%a %b %d, %H:%M}</td>'
             f'<td>{f["curve"]:.0f}%</td><td>{f["forecast"]:.0f}%</td><td>{f["band"]}</td>')
        if replay:
            if f["actual"] is None:
                r += "<td>–</td><td>–</td><td>–</td>"
            else:
                r += (f'<td>{f["actual"]:.0f}%</td><td>{f["forecast"] - f["actual"]:+.1f}</td>'
                      f'<td>{f["curve"] - f["actual"]:+.1f}</td>')
        rows.append(r + "</tr>")
    return f"<table>{head}{''.join(rows)}</table>"


def render(q):
    mode = q.get("mode", ["live"])[0]
    at = q.get("at", [DEFAULT_REPLAY])[0]
    if mode == "replay":
        try:
            origin = pd.Timestamp(at).floor("30min")
        except ValueError:
            return page(mode, at, '<p class="err">Could not read that date and time.</p>')
        if test_locked(origin):
            return page(mode, at, f'<p class="err">{origin:%b %d} is in the final test window ({E.TEST[0]} to {E.TEST[1]}), '
                                  "which stays untouched until the one-time final test has been run.</p>")
        if origin not in FC.readings.index:
            return page(mode, at, f'<p class="err">No reading at {origin:%a %b %d %H:%M}. Pick a time when the ARC '
                                  f'was open and data were captured ({FC.readings.index.min():%b %d} to '
                                  f'{FC.readings.index.max():%b %d}).</p>')
        fc = FC.forecast(origin)
        note = f"Forecast as it would have been made on {origin:%A, %B %d at %H:%M}, compared with what happened."
        body = f'<p class="note">{note}</p>' + table(fc, True, origin, FC.readings[origin]) + chart(origin, fc, FC.readings, True)
        return page(mode, f"{origin:%Y-%m-%dT%H:%M}", body)

    live = F.live_readings()
    readings = FC.readings if live is None else live.combine_first(FC.readings)
    origin = readings.index.max()
    fc = FC.forecast(origin, y_extra=live, weather=F.live_weather())
    note = (f"Latest reading: {origin:%A, %B %d at %H:%M} ({readings[origin]:.0f}%)."
            + ("" if live is not None else " The ARC is closed now (or the feed is unreachable), so this uses the "
                                           "last stored reading; horizons that land in closed hours are skipped."))
    body = f'<p class="note">{note}</p>' + table(fc, False, origin, readings[origin]) + chart(origin, fc, readings, False)
    return page("live", at, body)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urlparse(self.path)
        if u.path != "/":
            self.send_error(404)
            return
        try:
            out, code = render(parse_qs(u.query)), 200
        except Exception as e:                        # show the error instead of a blank page
            out, code = page("live", DEFAULT_REPLAY, f'<p class="err">Error: {html.escape(repr(e))}</p>'), 500
        b = out.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, fmt, *args):
        pass


def main():
    global FC
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--data-dir", default=str(D.DATA_DIR))
    a = ap.parse_args()
    print("loading data ...")
    FC = F.Forecaster(a.data_dir)
    print(f"open http://127.0.0.1:{a.port}")
    ThreadingHTTPServer(("127.0.0.1", a.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
