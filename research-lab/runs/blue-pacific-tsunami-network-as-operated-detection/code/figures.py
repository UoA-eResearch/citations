"""Figures for the report (each with a .txt caption).

  venv/bin/python -I code/figures.py
    fig1_network_map      stations (by owner class) and sources, with the coastline from the travel-time grid
    fig2_detection_by_year  median detection time, as-designed and as-operated, by year (S2)
    fig3_reporting_share  share of installed station-days reporting, by owner class and year (S8)
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import csv  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
TAB, FIG, DATA = RUN / "results" / "tables", RUN / "results" / "figures", RUN / "data"
COL = {"NOAA": "#1f5f8b", "partner": "#c26a1b", "GeoNet": "#2e8b57"}


def save(fig, name, caption):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / f"{name}.png", dpi=150, bbox_inches="tight")
    fig.savefig(FIG / f"{name}.svg", bbox_inches="tight")
    (FIG / f"{name}.txt").write_text(caption.strip() + "\n")
    plt.close(fig)


def fig1():
    g = np.load(DATA / "grid_2m.npz")
    elev, lon, lat = g["elev"], g["lon"], g["lat"]
    fig, ax = plt.subplots(figsize=(11, 7.5))
    step = 4
    ax.contour(lon[::step], lat[::step], elev[::step, ::step], levels=[0], colors="#777777", linewidths=0.4)
    inv = list(csv.DictReader(open(TAB / "inventory.csv")))
    for c in ("NOAA", "partner", "GeoNet"):
        pts = [(float(r["lon"]) % 360, float(r["lat"])) for r in inv if r["owner_class"] == c]
        if pts:
            x, y = zip(*pts)
            ax.scatter(x, y, s=18, color=COL[c], label=f"{c} ({len(pts)} {'deployments' if c == 'GeoNet' else 'stations'})",
                       zorder=3, edgecolor="white", linewidth=0.4)
    src = list(csv.DictReader(open(TAB / "sources.csv")))
    ax.scatter([float(s["lon"]) % 360 for s in src], [float(s["lat"]) for s in src], marker="x", s=14,
               color="#b22222", label=f"sources ({len(src)})", zorder=4)
    ax.set_xlim(120, 290)
    ax.set_ylim(-60, 60)
    ax.set_xlabel("longitude (degrees east)")
    ax.set_ylabel("latitude")
    ax.legend(loc="lower left", fontsize=8)
    ax.set_aspect(1.0)
    save(fig, "fig1_network_map", """
Figure 1. Deep-ocean tsunami stations in the study (NDBC station-page positions; GeoNet positions per sensor
deployment) and the 59 sources (100 km trench segments of Tonga-Kermadec, New Hebrides and Solomon-Bougainville,
plus Hunga Tonga-Hunga Ha'apai). Coastline: the zero contour of the ETOPO 2022 grid used for travel times.""")


def fig2():
    a = json.loads((TAB / "analysis.json").read_text())
    ys = sorted(a["S2_by_year"])
    lost = [a["S2_by_year"][y]["mean_minutes_lost"] for y in ys]
    R = [a["S2_by_year"][y]["R"] for y in ys]
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    axes[0].bar(ys, R, color="#1f5f8b", width=0.6)
    axes[0].axhline(1.0, color="black", lw=0.6)
    axes[0].axhline(1.25, color="#b22222", lw=0.8, ls="--")
    axes[0].set_ylabel("R (median operated / median designed)")
    axes[0].set_title("Ratio of median detection times, by year")
    axes[1].bar(ys, lost, color="#c26a1b", width=0.6)
    axes[1].set_ylabel("minutes")
    axes[1].set_title("Mean minutes of detection lost, by year")
    for ax in axes:
        ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    save(fig, "fig2_detection_by_year", """
Figure 2 (S2). Left: R, the median as-operated detection time divided by the median as-designed detection time,
over all 59 sources and the days of each year; the dashed line is H1's 1.25 bar. Right: mean minutes lost
(as-operated minus as-designed) over source-days where both are finite.""")


def fig3():
    s = json.loads((TAB / "avail_summary.json").read_text())
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ys = list(range(2016, 2026))
    for c in ("NOAA", "partner", "GeoNet"):
        v = [s.get(f"{c}/{y}", {}).get("share") for y in ys]
        xs = [y for y, x in zip(ys, v) if x is not None]
        ax.plot(xs, [x for x in v if x is not None], "o-", color=COL[c], label=c, lw=1.6, ms=5)
    ax.set_ylim(0, 1.02)
    ax.set_ylabel("share of installed station-days reporting")
    ax.legend(fontsize=8, loc="lower left")
    ax.grid(alpha=0.3)
    save(fig, "fig3_reporting_share", """
Figure 3 (S8). Share of installed station-days with at least 48 of 96 fifteen-minute slots holding a real-time value,
by owner class and year (partner station-years that are not archived are excluded, as in H1). Descriptive only: owner
classes differ in where and how their buoys are deployed, and this is not a ranking of operators.""")


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    print("figures written")
