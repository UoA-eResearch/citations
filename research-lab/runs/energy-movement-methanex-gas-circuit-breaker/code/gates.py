"""G2 coverage stages and G3 hand traces and invariants, recomputed independently of lib.py where it matters.

Hand traces re-read the raw workbook with openpyxl (not pandas), sum the components by hand and compare with
data/panel.csv. The H1 release is recomputed in plain Python from those raw rows with statistics.median.

  venv/bin/python -I code/gates.py   -> results/tables/coverage.json, results/tables/hand_traces.json
"""
import datetime as dt
import json
import random
import statistics
import sys
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

sys.path.insert(0, str(L.RUN.parents[1] / "tools"))
from coverage import Coverage  # noqa: E402

A = json.loads((L.TAB / "analysis.json").read_text())
cov_path = L.TAB / "coverage.json"
if cov_path.exists():
    cov_path.unlink()
for name in ("coverage_panel.json", "coverage_storage.json"):
    for stage, c in json.loads((L.TAB / name).read_text()).items():
        cv = Coverage(stage, cov_path)
        cv.add_counts(ok=c["ok"], drops=c["drop_reasons"])
        cv.save()
cv = Coverage("dry episodes -> H2 release (baseline >= 81 of 90 days, D2)", cov_path)
eps = A["H2"]["episodes"]
cv.add_counts(ok=sum(o["baseline_computable"] for o in eps),
              drops={"no GIC data before 2018-01-01 (left edge)": sum(not o["baseline_computable"] for o in eps)})
cv.save()
for o in [A["H1"], *eps, A["S4"]]:
    cv = Coverage(f"regression days: {o['label']}", cov_path)
    cv.add_counts(ok=o["reg_days"], drops={"first difference undefined (day before the panel)": o["window_days"] - o["reg_days"]})
    cv.save()

# ---- hand traces from the raw workbook ------------------------------------------------------------------------------
wb = openpyxl.load_workbook(L.DATA / "raw" / "ProductionConsumption.xlsx", read_only=True, data_only=True)
ws = wb["Prod_Cons"]
rows = ws.iter_rows(values_only=True)
hdr = list(next(rows))
col = {h: i for i, h in enumerate(hdr)}
raw = {}
for r in rows:
    d = r[col["Date"]]
    if isinstance(d, dt.datetime):
        d = d.date()
    if isinstance(d, dt.date):
        raw[d] = r


def sums(r):
    return (sum(float(r[col[c]]) for c in L.M_COLS), sum(float(r[col[c]]) for c in L.G_COLS),
            sum(float(r[col[c]]) for c in L.F_COLS))


panel = {}
with open(L.DATA / "panel.csv") as fh:
    h = fh.readline().rstrip("\n").split(",")
    for line in fh:
        v = line.rstrip("\n").split(",")
        panel[dt.date.fromisoformat(v[0][:10])] = (float(v[h.index("M")]), float(v[h.index("G")]), float(v[h.index("F")]))
rnd = random.Random(L.SEED)
days = sorted(raw)
picks = sorted(rnd.sample(days, 3))
traces = []
for d in picks:
    m, g, f = sums(raw[d])
    pm, pg, pf = panel[d]
    traces.append(dict(date=str(d), raw_M=m, raw_G=g, raw_F=f, panel_M=pm, panel_G=pg, panel_F=pf,
                       match=abs(m - pm) < 1e-6 and abs(g - pg) < 1e-6 and abs(f - pf) < 1e-6))

# H1 release by hand
d0, d1 = dt.date(2024, 7, 1), dt.date(2024, 10, 31)
base_days = [d0 - dt.timedelta(days=k) for k in range(1, 91)]
base = statistics.median(sums(raw[d])[0] for d in base_days)
wdays = [d0 + dt.timedelta(days=k) for k in range((d1 - d0).days + 1)]
r_hand = sum(base - sums(raw[d])[0] for d in wdays) / 1000
# 2024 episode release by hand
e0, e1 = dt.date(2024, 7, 9), dt.date(2024, 8, 30)
b2 = statistics.median(sums(raw[e0 - dt.timedelta(days=k)])[0] for k in range(1, 91))
r2 = sum(b2 - sums(raw[e0 + dt.timedelta(days=k)])[0] for k in range((e1 - e0).days + 1)) / 1000
ep24 = [o for o in eps if o["start"] == "2024-07-09"][0]
inv = dict(
    h1_release_lib=A["H1"]["release_pj"], h1_release_hand=r_hand, h1_match=abs(r_hand - A["H1"]["release_pj"]) < 1e-9,
    h1_base_lib=A["H1"]["baseline_tj_day"], h1_base_hand=base,
    ep2024_release_lib=ep24["release_pj"], ep2024_release_hand=r2, ep2024_match=abs(r2 - ep24["release_pj"]) < 1e-9,
    release_equals_days_x_mean_gap=abs(A["H1"]["release_pj"] - 123 * (A["H1"]["baseline_tj_day"] - A["H1"]["mean_M"]) / 1000) < 1e-9,
    episodes_inside_2018_2025=all("2018-01-01" <= o["start"] <= o["end"] <= "2025-12-31" for o in eps),
    no_nan_in_computable_releases=all(o["release_pj"] == o["release_pj"] for o in eps if o["baseline_computable"]),
    raw_days=len(raw), panel_days=len(panel))
out = dict(hand_traces=traces, invariants=inv)
(L.TAB / "hand_traces.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
