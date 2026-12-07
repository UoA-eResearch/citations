"""Figures for the report.

  venv/bin/python -I code/figures.py   -> results/figures/fig1_events.png, fig2_trace_E013.png (+ .txt captions)
"""
import csv
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "code"))
import hand_trace as H  # noqa: E402

TAB, FIG = RUN / "results" / "tables", RUN / "results" / "figures"
COL = {"single": "#c26a1b", "multi": "#1f5f8b", "none": "#6b6b6b"}
MK = {"single": "o", "multi": "s", "none": "^"}
LAB = {"single": "single cable", "multi": "two or more cables", "none": "no cable (satellite)"}
NAMES = {"AS": "American Samoa", "CK": "Cook Islands", "FM": "Micronesia (FSM)", "FJ": "Fiji", "PF": "French Polynesia",
         "GU": "Guam", "KI": "Kiribati", "MH": "Marshall Islands", "NR": "Nauru", "NC": "New Caledonia", "NU": "Niue",
         "MP": "Northern Mariana Is.", "PW": "Palau", "PG": "Papua New Guinea", "PN": "Pitcairn", "WS": "Samoa",
         "SB": "Solomon Islands", "TK": "Tokelau", "TO": "Tonga", "TV": "Tuvalu", "VU": "Vanuatu",
         "WF": "Wallis and Futuna"}


def dt(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%MZ")


def fig1():
    ev = [e for e in csv.DictReader(open(TAB / "events.csv")) if e["artefact"] == "0"]
    order = sorted(NAMES, key=lambda k: NAMES[k], reverse=True)
    y = {k: i for i, k in enumerate(order)}
    fig, ax = plt.subplots(figsize=(8.6, 6.4))
    for i in range(len(order)):
        ax.axhline(i, color="#e4e4e4", lw=0.6, zorder=0)
    for s in ("single", "multi", "none"):
        pts = [e for e in ev if e["status"] == s]
        if pts:
            ax.scatter([dt(e["start_utc"]) for e in pts], [y[e["iso"]] for e in pts],
                       s=[18 + 3.2 * float(e["duration_h"]) for e in pts], marker=MK[s], c=COL[s],
                       edgecolors="white", linewidths=1.0, alpha=0.9, label=f"{LAB[s]} ({len(pts)})", zorder=3)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([NAMES[k] for k in order], fontsize=8)
    ax.set_xlim(datetime(2022, 2, 1), datetime(2026, 12, 1))
    ax.set_xlabel("Start of event (UTC)")
    ax.set_title("National internet disruptions detected, February 2022 to November 2026", fontsize=10, loc="left")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.legend(title="Cable status that month", fontsize=8, title_fontsize=8, loc="lower right", frameon=False,
              markerscale=0.8)
    fig.tight_layout()
    fig.savefig(FIG / "fig1_events.png", dpi=160)
    (FIG / "fig1_events.txt").write_text(
        "Figure 1. Every national-scale disruption the frozen detector found (22 events), by country and start date. "
        "Marker shape and colour give the country's cable status that month; marker area grows with duration "
        "(2 to 83 hours). Countries with no marker had no event that met the rule: at least two of BGP routes, "
        "responsive address blocks and Google traffic at or below half their usual level for at least 2 hours.\n")


def fig2(eid="E013"):
    ev = {e["event_id"]: e for e in csv.DictReader(open(TAB / "events.csv"))}[eid]
    e0, e1 = H.ts(ev["start_utc"]), H.ts(ev["end_utc"])
    t0, t1 = e0 - 9 * 86400, e1 + 2 * 86400
    ser = H.series(ev["iso"], t0, t1)
    fig, ax = plt.subplots(figsize=(8.6, 3.8))
    lab = {"bgp": "BGP routes", "ping-slash24": "responsive address blocks", "gtr": "Google traffic"}
    col = {"bgp": "#1f5f8b", "ping-slash24": "#c26a1b", "gtr": "#2e8b57"}
    for ds in ("bgp", "ping-slash24", "gtr"):
        xs, ys = [], []
        for k in range(e0 - 2 * 86400, e1 + 2 * 86400, 600):
            prev = [ser[ds].get(k - d * 86400) for d in range(1, 8)]
            prev = [p for p in prev if p is not None]
            v = ser[ds].get(k)
            if v is None or len(prev) < 4:
                continue
            b = statistics.median(prev)
            if b <= 0:
                continue
            xs.append(datetime.fromtimestamp(k, timezone.utc).replace(tzinfo=None))
            ys.append(min(v / b, 1.6))
        ax.plot(xs, ys, lw=1.6, color=col[ds], label=lab[ds])
    ax.axhline(0.5, color="#444444", lw=0.8, ls="--")
    ax.text(dt(ev["start_utc"]).replace(hour=0, minute=0), 0.53, "half of usual level", fontsize=7, color="#444444")
    for e in csv.DictReader(open(TAB / "events.csv")):
        if e["iso"] == ev["iso"] and abs(H.ts(e["start_utc"]) - e0) < 3 * 86400:
            ax.axvspan(dt(e["start_utc"]), dt(e["end_utc"]), color="#f0e0d0", zorder=0)
    ax.set_ylim(0, 1.65)
    ax.set_ylabel("Fraction of usual level\n(7-day same-time median)")
    ax.set_title("Vanuatu, 17-18 December 2024 (events E013, 30.2 h, and E014, 3.2 h)", fontsize=10, loc="left")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.legend(fontsize=8, frameon=False, loc="upper right", ncol=1)
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(FIG / "fig2_trace_E013.png", dpi=160)
    (FIG / "fig2_trace_E013.txt").write_text(
        "Figure 2. The three IODA signals for Vanuatu around the December 2024 earthquake, each as a fraction of its "
        "median at the same time of day over the previous 7 days (values above 1.6 are drawn at 1.6). The shaded "
        "spans are the two detected events (E013 and E014, 1.5 hours apart), when at least two signals were at or below half their usual level (dashed "
        "line). The first event ends when routes and responsive blocks recover past half; Google traffic stays at 10-30% of "
        "its usual level for days afterwards, but one signal alone does not count. Both coders found sources "
        "attributing the outage to the cable landing station losing power after the earthquake.\n")


if __name__ == "__main__":
    fig1()
    fig2()
