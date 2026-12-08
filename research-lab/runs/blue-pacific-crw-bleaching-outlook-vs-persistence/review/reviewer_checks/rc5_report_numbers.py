"""Dump every report-table number from summary.json / exploratory.json / secondary summary (incl. the widened bounds
lo_w/hi_w the report does not show for secondaries), reliability of the S10 centroid-cell mapping from pairs.csv,
and G6 spot checks that need only local files.   venv/bin/python -I review/reviewer_checks/rc5_report_numbers.py"""
import csv, json, os, collections
import numpy as np
RUN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(RUN, "review", "reviewer_checks")
T = os.path.join(RUN, "results", "tables")
S = json.load(open(os.path.join(T, "primary", "summary.json")))
X = json.load(open(os.path.join(T, "primary", "exploratory.json")))
S2 = json.load(open(os.path.join(T, "secondary", "summary.json")))
keep = ("n_pairs", "n_issues", "event_rate", "bs_a", "bs_b", "bss", "lo", "hi", "lo_w", "hi_w")
def pick(d):
    return None if d is None else {k: round(d[k], 4) if isinstance(d[k], float) else d[k] for k in keep if k in d}
out = {"primary": pick(S["primary_set"]), "S1_o": pick(S["S1_outlook_vs_climatology"]),
       "S1_b": pick(S["S1_baseline_vs_climatology"]), "S2": pick(S["S2_alert_level_2"]), "S3": S["S3_auc"],
       "S5": {m: pick(v) for m, v in S["S5_by_lead"].items()}, "S6": {k: pick(v) for k, v in S["S6_enso"].items()},
       "S7": pick(S["S7_global_event_2023_25"]), "S8": pick(S["S8_hawaii"]),
       "S10": {k: pick(v) for k, v in S["S10_cells"].items()}, "S11": pick(S["S11_hgb_baseline"]),
       "S12": S["S12_two_way"], "S9_primary_set": pick(S2["primary_set"]),
       "S9_S1_o": pick(S2["S1_outlook_vs_climatology"]), "S9_S1_b": pick(S2["S1_baseline_vs_climatology"]),
       "S9_auc": S2["S3_auc"], "S9_bins_o": [[b["bin"], b["n"], round(b["obs"], 3)] for b in S2["S4_murphy"]["p_o"]["bins"]],
       "E": X}
bs = {s: v for s, v in S["by_station"].items() if v}
order = sorted(bs, key=lambda s: bs[s]["bss"])
out["by_station_n_positive"] = sum(1 for s in bs if bs[s]["bss"] > 0)
out["by_station_worst3"] = [[s, round(bs[s]["bss"], 2)] for s in order[:4]]
out["by_station_best3"] = [[s, round(bs[s]["bss"], 2)] for s in order[-3:]]
out["marquesas"] = bs.get("marquesas_islands")
# S10 centroid mapping reliability
rows = [r for r in csv.DictReader(open(os.path.join(T, "primary", "pairs.csv"))) if r["hawaii"] == "0"]
y = np.array([float(r["e"]) for r in rows])
for col in ("p_o", "p_o_cent", "p_o_max"):
    p = np.array([float(r[col]) for r in rows]); k = np.rint(p * 10).astype(int)
    out[f"reliability_{col}"] = {"mean_p": round(float(p.mean()), 4),
                                 "bins": [[b / 10, int((k == b).sum()), round(float(y[k == b].mean()), 3)] for b in range(11) if (k == b).any()]}
# per-year event rate vs mean P_O and mean P_B
out["by_year"] = {}
for yy in sorted({r["ic"][:4] for r in rows}):
    m = np.array([r["ic"][:4] == yy for r in rows])
    out["by_year"][yy] = dict(rate=round(float(y[m].mean()), 3),
                              mean_po=round(float(np.mean([float(r["p_o"]) for r, k in zip(rows, m) if k])), 3),
                              mean_pb=round(float(np.mean([float(r["p_b"]) for r, k in zip(rows, m) if k])), 3))
# G6 spot checks from local files
poly = json.load(open(os.path.join(RUN, "data", "raw", "meta", "vs_polygons.json")))
reg = collections.Counter()
for f in poly["features"]:
    if f["geometry"]["type"] == "Point":
        tf = f["properties"].get("ts_fig", "")
        reg[tf.split("/")[-2] if "/" in tf else tf] += 1
out["A5_points_total"] = sum(reg.values()); out["A5_regions_sample"] = reg.most_common(60)
mx = 0
for fn in os.listdir(os.path.join(RUN, "data", "raw", "stations")):
    for ln in open(os.path.join(RUN, "data", "raw", "stations", fn)):
        f = ln.split()
        if len(f) == 10 and f[0].isdigit():
            mx = max(mx, int(f[9]))
out["A4_max_BAA_code_in_37_station_files"] = mx
json.dump(out, open(os.path.join(OUT, "rc5_out.json"), "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in out.items() if k not in ("A5_regions_sample",)}, default=str)[:6000])
