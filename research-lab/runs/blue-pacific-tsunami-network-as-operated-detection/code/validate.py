"""Travel-time validation (plan section 2.4; gates G4 and G7) on the 2009 Samoa and 2021 Kermadec tsunamis.

  venv/bin/python -I code/validate.py picks    -> results/tables/validation_picks.csv
                                                  results/figures/validation/<event>_<station>.png (blind plots)
                                                  data/validation_sources.csv (epicentres, for travel.py points)
  venv/bin/python -I code/travel.py points data/validation_sources.csv data/validation_tt.csv [--res 1|2]
  venv/bin/python -I code/validate.py score [--tt data/validation_tt.csv] [--picks FILE] [--visual data/visual_picks.json]
                                            [--tag _x]
                                               -> results/tables/validation<tag>.csv, validation_summary<tag>.json

Pick rule (plan 2.4 as made precise in D3, written before any event record was opened):
  - Tide. A harmonic fit (mean, linear trend, and M2, S2, N2, K1, O1 and Q1) to the station's standard-mode rows
    (type 1) over the 28 days before origin. At least 14 days of rows are required, or there is no pick.
  - Level. The median of (height - tide) over all rows in the 3 hours before origin is added to the tide.
  - Search. Event-mode rows (types 2 and 3) from origin + (epicentral distance / 2.5 km/s) + 10 minutes, which
    skips the seismic shaking of the pressure sensor, to origin + 10 hours.
  - Pick (D3, kept as RULE = "v1"). The first event-mode sample at least 2 cm from the levelled tide whose next three
    event-mode samples are also at least 2 cm from it, on the same side.
  - Pick (D4, RULE = "v2", post-result: v1 fired on the first sample of event-mode blocks offset from the
    extrapolated tide). Baseline: the median residual of the event-mode samples in the 20 minutes before the sample
    (at least 15 samples, spanning at least 18 minutes, all within 2 cm of that median: a quiet record). Pick: the
    first sample at least 2 cm from its baseline whose next three event-mode samples (within 5 minutes) are also
    at least 2 cm from it, on the same side.
NDBC is the primary set (plan). GeoNet `15s` records of March 2021 are scored as a supplementary set with the same
rule, using GeoNet `15m` rows as standard mode.
"""
import csv
import gzip
import json
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
DATA, TAB, FIG = RUN / "data", RUN / "results" / "tables", RUN / "results" / "figures" / "validation"
EVENTS = {
    "samoa2009": ("2009-09-29T17:48:10.990", -15.489, -172.095),     # USGS usp000h1ys, M8.1
    "kermadec2021": ("2021-03-04T19:28:33.178", -29.7228, -177.2794),  # USGS us7000dflf, M8.1
}
CPH = {"M2": 0.0805114007, "S2": 0.0833333333, "N2": 0.0789992487, "K1": 0.0417807462, "O1": 0.0387306544,
       "Q1": 0.0372185026}
THRESH, PERSIST, HORIZON_H = 0.02, 3, 10.0
RULE = "v2"                 # "v1" = the D3 rule (kept for the record); "v2" = the D4 rule
BASE_MIN, BASE_N = 20.0, 15  # D4: baseline window (minutes before the sample) and minimum event-mode samples in it


def gc_km(la1, lo1, la2, lo2):
    p1, p2, dl = math.radians(la1), math.radians(la2), math.radians(lo2 - lo1)
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0 * math.asin(min(1.0, math.sqrt(h)))


def origin_dt(ev):
    return datetime.strptime(EVENTS[ev][0], "%Y-%m-%dT%H:%M:%S.%f").replace(tzinfo=timezone.utc)


def ndbc_rows(sid, year):
    f = DATA / "ndbc" / f"{sid}t{year}.txt.gz"
    if not f.exists():
        return None
    out = []
    for line in gzip.decompress(f.read_bytes()).decode("ascii", "replace").splitlines():
        if line.startswith("#"):
            continue
        p = line.split()
        if len(p) < 8 or p[7].startswith("9999"):
            continue
        dt = datetime(int(p[0]), int(p[1]), int(p[2]), int(p[3]), int(p[4]), int(float(p[5])), tzinfo=timezone.utc)
        out.append((dt, int(p[6]), float(p[7])))
    return out


def geonet_rows(sta, year, month):
    out = []
    for method, typ in (("15m", 1), ("15s", 3)):
        for f in sorted((DATA / "geonet").glob(f"{sta}_*_{method}_{year}-{month:02d}.json.gz")):
            for series in json.loads(gzip.decompress(f.read_bytes())):
                for rec in series.get("data", []):
                    dt = datetime.strptime(rec["ts"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
                    out.append((dt, typ, float(rec["val"])))
    return out


def tide_model(t_hours, h):
    cols = [np.ones_like(t_hours), t_hours]
    for f in CPH.values():
        w = 2 * math.pi * f
        cols += [np.cos(w * t_hours), np.sin(w * t_hours)]
    A = np.column_stack(cols)
    coef, *_ = np.linalg.lstsq(A, h, rcond=None)

    def predict(t):
        c = [np.ones_like(t), t]
        for f in CPH.values():
            w = 2 * math.pi * f
            c += [np.cos(w * t), np.sin(w * t)]
        return np.column_stack(c) @ coef
    return predict


def pick(rows, t0, dist_km):
    """Returns (status, pick_minutes, series) where series = (minutes, residual, is_event) for plotting."""
    rows = sorted(set(rows))
    hrs = np.array([(r[0] - t0).total_seconds() / 3600.0 for r in rows])
    typ = np.array([r[1] for r in rows])
    h = np.array([r[2] for r in rows])
    std = (typ == 1) & (hrs < 0) & (hrs >= -28 * 24)
    if std.sum() < 14 * 96:
        return "no tide fit (fewer than 14 days of standard rows)", None, None
    pred = tide_model(hrs[std], h[std])
    lev = (hrs < 0) & (hrs >= -3)
    if not lev.any():
        return "no rows in the 3 hours before origin", None, None
    off = float(np.median(h[lev] - pred(hrs[lev])))
    win = (hrs >= -3) & (hrs <= HORIZON_H)
    res = h[win] - (pred(hrs[win]) + off)
    mins, ev = hrs[win] * 60.0, typ[win] != 1
    series = (mins, res, ev)
    start = (dist_km / 2.5) / 60.0 + 10.0
    em = np.flatnonzero(ev & (mins >= start))
    if len(em) == 0:
        return "no event-mode rows in the search window", None, series
    if RULE == "v1":   # D3 rule: departure from the levelled tide
        r = res[em]
        for i in range(len(em) - PERSIST):
            if abs(r[i]) >= THRESH:
                nxt = r[i + 1:i + 1 + PERSIST]
                if np.all(np.abs(nxt) >= THRESH) and np.all(np.sign(nxt) == np.sign(r[i])):
                    return "picked", round(float(mins[em[i]]), 3), series
        return "no persistent 2 cm excursion", None, series
    # D4 rule: departure from a local, quiet baseline of event-mode samples
    evi = np.flatnonzero(ev)
    em_all, r_all = mins[evi], res[evi]
    for i in np.flatnonzero(em_all >= start):
        if i + PERSIST >= len(em_all):
            break
        base = (em_all >= em_all[i] - BASE_MIN) & (em_all <= em_all[i] - 1.0)
        if base.sum() < BASE_N or (em_all[i] - em_all[base].min()) < BASE_MIN - 2.0:
            continue
        b0 = float(np.median(r_all[base]))
        if np.max(np.abs(r_all[base] - b0)) >= THRESH:
            continue
        d = r_all[i] - b0
        nxt = r_all[i + 1:i + 1 + PERSIST] - b0
        if (abs(d) >= THRESH and np.all(np.abs(nxt) >= THRESH) and np.all(np.sign(nxt) == np.sign(d))
                and em_all[i + PERSIST] - em_all[i] <= 5.0):
            return "picked", round(float(em_all[i]), 3), series
    return "no persistent 2 cm departure from a quiet baseline", None, series


def blind_plot(path, title, series):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    mins, res, ev = series
    keep = mins >= 0
    mins, res, ev = mins[keep], res[keep], ev[keep]
    end = float(mins[ev].max()) if ev.any() else float(mins.max())
    rows = max(1, int(math.ceil(end / 90.0)))
    fig, axes = plt.subplots(rows, 1, figsize=(14, 2.2 * rows), squeeze=False)
    for k in range(rows):
        ax = axes[k, 0]
        a, b = 90 * k, 90 * (k + 1)
        m = (mins >= a) & (mins < b)
        if m.any():
            lim = max(0.04, min(0.30, 1.1 * float(np.percentile(np.abs(res[m]), 98))))
        else:
            lim = 0.04
        ax.plot(mins[m & ev], res[m & ev], ".-", ms=2, lw=0.6, color="#1f5f8b", label="event mode")
        ax.plot(mins[m & ~ev], res[m & ~ev], "o", ms=3, color="#888888", label="standard (15 min)")
        ax.set_xlim(a, b)
        ax.set_ylim(-lim, lim)
        ax.set_xticks(range(a, b + 1, 10))
        ax.set_xticks(range(a, b + 1, 2), minor=True)
        ax.grid(True, which="major", lw=0.5, alpha=0.6)
        ax.grid(True, which="minor", lw=0.2, alpha=0.4)
        ax.axhline(0, color="black", lw=0.4)
        ax.set_ylabel("m")
    axes[-1, 0].set_xlabel("minutes after earthquake origin time")
    axes[0, 0].set_title(title)
    axes[0, 0].legend(loc="upper right", fontsize=7)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def stations_ndbc():
    return {r["station"]: (float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(TAB / "inventory.csv"))
            if r["source"] == "ndbc"}


def geonet_deps():
    return [(f"{r['station']}/{r['sensor']}", r["station"], float(r["lat"]), float(r["lon"]), r["first"], r["last"])
            for r in csv.DictReader(open(TAB / "inventory.csv")) if r["source"] == "geonet"]


def picks():
    FIG.mkdir(parents=True, exist_ok=True)
    out, n_plots = [], 0
    with open(DATA / "validation_sources.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["source_id", "lat", "lon"])
        for ev, (_, la, lo) in EVENTS.items():
            w.writerow([ev, la, lo])
    for ev, (_, la, lo) in EVENTS.items():
        t0 = origin_dt(ev)
        cands = []
        for sid, (sla, slo) in stations_ndbc().items():
            rows = []
            for y in {t0.year, (t0 - timedelta(days=28)).year}:
                rows += ndbc_rows(sid, y) or []
            if rows:
                cands.append(("ndbc", sid, sid, sla, slo, rows))
        if ev == "kermadec2021":
            for key, sta, sla, slo, first, last in geonet_deps():
                if not (first[:10] <= t0.strftime("%Y-%m-%d") <= last[:10]):
                    continue
                rows = geonet_rows(sta, 2021, 2) + geonet_rows(sta, 2021, 3)
                if rows:
                    cands.append(("geonet", key, sta, sla, slo, rows))
        for src, key, sta, sla, slo, rows in cands:
            win = [r for r in rows if timedelta(hours=-29 * 24) <= r[0] - t0 <= timedelta(hours=HORIZON_H)]
            if not win:
                continue
            d = gc_km(la, lo, sla, slo)
            status, pm, series = pick(win, t0, d)
            plot_id = ""
            if series is not None and series[2][series[0] >= 0].any():
                n_plots += 1
                plot_id = f"P{n_plots:03d}"
                blind_plot(FIG / f"{plot_id}.png", f"Plot {plot_id}: sea-level residual after removing the tide", series)
            out.append({"event": ev, "set": "primary" if src == "ndbc" else "supplementary_geonet", "station": key,
                        "distance_km": round(d, 1), "status": status, "pick_min": pm, "plot_id": plot_id})
    with open(TAB / ("validation_picks.csv" if RULE == "v2" else "validation_picks_v1.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    from collections import Counter
    print(Counter((r["event"], r["set"], r["status"]) for r in out))


def score():
    args = sys.argv[2:]
    ttf = Path(args[args.index("--tt") + 1]) if "--tt" in args else DATA / "validation_tt.csv"
    tt = {(r["source_id"], r["station"]): r for r in csv.DictReader(open(ttf))}
    pf = Path(args[args.index("--picks") + 1]) if "--picks" in args else TAB / "validation_picks.csv"
    tag = args[args.index("--tag") + 1] if "--tag" in args else ""
    vis = {}
    if "--visual" in args:
        vis = json.loads(Path(args[args.index("--visual") + 1]).read_text())
    rows = []
    for p in csv.DictReader(open(pf)):
        if p["status"] != "picked":
            continue
        t = tt.get((p["event"], p["station"]))
        obs = float(p["pick_min"])
        mod = float(t["minutes"]) if t and t["minutes"] not in ("", "None") else None
        v = vis.get(p["plot_id"])
        rows.append({**p, "model_min": mod, "error_min": None if mod is None else round(mod - obs, 2),
                     "abs_rel_error": None if mod is None else round(abs(mod - obs) / obs, 4),
                     "visual_pick_min": v, "pick_disagreement_min": None if v is None else round(v - obs, 2)})
    summ = {}
    for s in ("primary", "supplementary_geonet"):
        e = [r["abs_rel_error"] for r in rows if r["set"] == s and r["abs_rel_error"] is not None]
        summ[s] = {"n_arrivals": len(e), "median_abs_rel_error": round(float(np.median(e)), 4) if e else None,
                   "max_abs_rel_error": round(float(np.max(e)), 4) if e else None,
                   "median_signed_error_min": round(float(np.median([r["error_min"] for r in rows
                                                     if r["set"] == s and r["error_min"] is not None])), 2) if e else None,
                   "meets_10pct": (float(np.median(e)) <= 0.10) if e else None}
    summ["picks_disagreeing_over_2_min"] = [r["plot_id"] for r in rows if r["pick_disagreement_min"] is not None
                                            and abs(r["pick_disagreement_min"]) > 2]
    summ["tt_file"] = ttf.name
    summ["picks_file"] = pf.name
    out = TAB / f"validation{tag}.csv"
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (TAB / f"validation_summary{tag}.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    {"picks": picks, "score": score}[sys.argv[1]]()
