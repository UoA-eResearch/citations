"""H1, H2 and secondaries S1-S5, S7 (plan sections 1, 2.5 and 3). S6 (sources moved towards the arc) is in
code/s6_shift.py; S8 is results/tables/avail_summary.json from code/avail.py.

  venv/bin/python -I code/analysis.py   -> results/tables/analysis.json

Inputs: data/station_days.npz, results/tables/travel_times.csv, results/tables/sources.csv and, for S7,
results/tables/travel_times_capitals.csv (travel times from each source to each capital's coast).
"""
import csv
import json
import math
from datetime import date, timedelta
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
DATA, TAB = RUN / "data", RUN / "results" / "tables"
SEED, B, OFFSET = 20261207, 5000, 15.0
D0 = date(2016, 1, 1)


def wilson(k, n, z=1.959964):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 4), round(c + h, 4)]


def load():
    z = np.load(DATA / "station_days.npz")
    keys = list(z["keys"])
    dkeys = [json.loads(s) for s in z["deploy_keys"]]
    src = list(csv.DictReader(open(TAB / "sources.csv")))
    tt = {}
    for r in csv.DictReader(open(TAB / "travel_times.csv")):
        tt[(r["source_id"], r["station"])] = float(r["minutes"]) if r["minutes"] not in ("", "None") else np.inf
    nday = z["slots"].shape[1]
    TT = np.full((len(src), len(keys), nday), np.inf)
    for i, s in enumerate(src):
        for k, key in enumerate(keys):
            dep = z["deploy"][k]
            vals = np.array([tt.get((s["source_id"], dk), np.inf) for dk in dkeys[k]])
            TT[i, k] = vals[dep]
    return z, src, TT


def detection(TT, mask, offset=OFFSET):
    """T[s, d] = min over stations in mask[k, d] of TT[s, k, d], plus offset; inf if none."""
    M = np.where(mask[None, :, :], TT, np.inf)
    return M.min(axis=1) + offset


def ratio_block(Tdes, Top, months, rng_seed=SEED):
    def med(x):
        return float(np.median(x))   # inf sorts last; the median is inf only if half the values are inf
    r = med(Top) / med(Tdes)
    um = np.unique(months)
    idx = {m: np.flatnonzero(months == m) for m in um}
    rng = np.random.default_rng(rng_seed)
    boots = []
    for _ in range(B):
        pick = rng.choice(um, size=len(um), replace=True)
        cols = np.concatenate([idx[m] for m in pick])
        boots.append(med(Top[:, cols]) / med(Tdes[:, cols]))
    boots = np.sort(np.array(boots))
    return r, [float(boots[int(0.025 * B)]), float(boots[int(0.975 * B) - 1])]


def verdict_h1(r, lo, hi):
    if r >= 1.25 and lo > 1.10:
        return "Supported"
    if hi < 1.25:
        return "Refuted"
    return "Inconclusive"


def block(TT, des, op, months, offset=OFFSET, rows=None):
    sel = slice(None) if rows is None else rows
    Td, To = detection(TT[sel], des, offset), detection(TT[sel], op, offset)
    r, (lo, hi) = ratio_block(Td, To, months)
    lost = np.where(np.isfinite(To) & np.isfinite(Td), To - Td, np.nan)
    return {"median_designed_min": round(float(np.median(Td)), 2), "median_operated_min": round(float(np.median(To)), 2),
            "R": round(r, 4), "ci95": [round(lo, 4), round(hi, 4)], "verdict_rule": verdict_h1(r, lo, hi),
            "mean_minutes_lost": round(float(np.nanmean(lost)), 2),
            "share_operated_infinite": round(float(np.mean(~np.isfinite(To))), 5),
            "source_days": int(Td.size)}


def main():
    z, src, TT = load()
    nday = z["slots"].shape[1]
    days = [D0 + timedelta(days=i) for i in range(nday)]
    months = np.array([d.year * 12 + d.month for d in days])
    years = np.array([d.year for d in days])
    inst, na, slots = z["installed"], z["not_arch"], z["slots"]
    des = inst & ~na
    op = des & (slots >= 48)
    out = {"H1": block(TT, des, op, months)}

    Tdes0, Top0 = detection(TT, des, 0.0), detection(TT, op, 0.0)
    elig = Tdes0 <= 30.0
    blind = elig & (Top0 > 30.0)
    k, n = int(blind.sum()), int(elig.sum())
    h2 = {"eligible_source_days": n, "blind": k, "share": round(k / n, 4) if n else None, "ci95_wilson": wilson(k, n)}
    if n:
        lo, hi = h2["ci95_wilson"]
        h2["verdict_rule"] = "Supported" if (k / n >= 0.05 and lo > 0.02) else ("Refuted" if hi < 0.05 else "Inconclusive")
    out["H2"] = h2

    regions = sorted({s["region"] for s in src})
    out["S1_by_region"] = {g: block(TT, des, op, months, rows=np.array([s["region"] == g for s in src]))
                           for g in regions}
    s2 = {}
    for y in range(2016, 2026):
        m = years == y
        Td, To = detection(TT[:, :, m], des[:, m]), detection(TT[:, :, m], op[:, m])
        lost = np.where(np.isfinite(To) & np.isfinite(Td), To - Td, np.nan)
        s2[str(y)] = {"R": round(float(np.median(To)) / float(np.median(Td)), 4),
                      "mean_minutes_lost": round(float(np.nanmean(lost)), 2)}
    out["S2_by_year"] = s2
    out["S3_partner_not_archived_as_outage"] = block(TT, inst, inst & (slots >= 48), months)
    out["S4_reporting_90_of_96"] = block(TT, des, des & (slots >= 90), months)
    out["S5_offset_0"] = block(TT, des, op, months, offset=0.0)

    capf = TAB / "travel_times_capitals.csv"
    if capf.exists():
        cap = {}
        for r in csv.DictReader(open(capf)):
            cap[(r["source_id"], r["station"])] = float(r["minutes"]) if r["minutes"] not in ("", "None") else np.inf
        Td, To = detection(TT, des), detection(TT, op)
        s7 = {}
        for c in sorted({k_[1] for k_ in cap}):
            tc = np.array([cap.get((s["source_id"], c), np.inf) for s in src])
            rows = tc <= 180.0
            if not rows.any():
                continue
            late_d = (Td[rows] > tc[rows][:, None]).mean()
            late_o = (To[rows] > tc[rows][:, None]).mean()
            lost = np.where(np.isfinite(To[rows]) & np.isfinite(Td[rows]), To[rows] - Td[rows], np.nan)
            s7[c] = {"sources_within_3h": int(rows.sum()), "mean_minutes_lost": round(float(np.nanmean(lost)), 2),
                     "share_detected_after_arrival_designed": round(float(late_d), 4),
                     "share_detected_after_arrival_operated": round(float(late_o), 4)}
        out["S7_capitals"] = s7
    (TAB / "analysis.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({"H1": out["H1"], "H2": out["H2"]}, indent=1))


if __name__ == "__main__":
    main()
