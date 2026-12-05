"""Lags and decision rules (plan.md sections 1-2). Run only after the G7 metrics exist (results/tables/g7_metrics.json).

  venv/bin/python -I code/analyse.py   -> results/tables/analysis.json, results/tables/lags_primary.csv (IDs, dates, lags)
"""
import csv
import json
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np
from rapidfuzz import fuzz

sys.path.insert(0, str(Path(__file__).resolve().parent))
import match as M  # noqa: E402
import subgroups as S  # noqa: E402

TAB = M.RUN / "results" / "tables"
B, SEED = 2000, 20261205
NZ_RE = (re.compile(r"\bnew zealand\b", re.I), re.compile(r"\bNZ\b"))


def d(s):
    return date.fromisoformat(s)


def nz_core(a):
    for p in a["products"]:
        c = M.firm_core(p.get("manufacturer", "")) or M.firm_core(p.get("org", ""))
        if c:
            return c
    return "unknown"


def cluster_boot(units, stat, clusters, b=B, seed=SEED):
    """Percentile CI from resampling clusters with replacement; units is a list, clusters parallel to it."""
    rng = np.random.default_rng(seed)
    groups = defaultdict(list)
    for u, c in zip(units, clusters):
        groups[c].append(u)
    keys = list(groups)
    vals = []
    for _ in range(b):
        pick = rng.integers(0, len(keys), len(keys))
        sample = [u for k in pick for u in groups[keys[k]]]
        v = stat(sample)
        if v is not None and not (isinstance(v, float) and np.isnan(v)):
            vals.append(v)
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return float(lo), float(hi), len(vals)


def med(x):
    return float(np.median(x)) if len(x) else float("nan")


def share_over(x, k=90):
    return float(np.mean(np.array(x) > k)) if len(x) else float("nan")


def load_links(name):
    p = M.DATA / name / "links.jsonl"
    return [json.loads(line) for line in open(p)] if p.exists() else []


def lags_for(nz, links, osd, kinds=None, srcs=("tga", "fda")):
    by = defaultdict(list)
    for l in links:
        if (kinds is None or l["kind"] in kinds) and l["src"] in srcs:
            by[l["nz"]].append(osd[l["src"]][l["os"]])
    out = {}
    for a in nz:
        if a["id"] in by:
            e = min(d(o["date"]) for o in by[a["id"]])
            out[a["id"]] = (d(a["date"]) - e).days
    return out, by


def h1_block(nz, lag, label):
    ids = [a["id"] for a in nz if a["id"] in lag]
    x = [lag[i] for i in ids]
    cl = {a["id"]: nz_core(a) for a in nz}
    res = dict(label=label, n_linked=len(x), median=med(x), share_over_90=share_over(x),
               nz_first=float(np.mean(np.array(x) < 0)) if x else float("nan"),
               same_day=float(np.mean(np.array(x) == 0)) if x else float("nan"))
    if len(x) >= 20:
        res["median_ci"] = cluster_boot(x, med, [cl[i] for i in ids])[:2]
        res["share_over_90_ci"] = cluster_boot(x, share_over, [cl[i] for i in ids])[:2]
    return res


def verdict_h1(r, gate_ok):
    if not gate_ok:
        return "Inconclusive (matcher gate)"
    (mlo, mhi), (slo, shi) = r["median_ci"], r["share_over_90_ci"]
    if mlo >= 14 and slo >= 0.15:
        return "Supported"
    if mhi < 14 or shi < 0.15:
        return "Refuted"
    return "Inconclusive"


def three_way(lo, hi, thr):
    return "Supported" if lo >= thr else ("Refuted" if hi < thr else "Inconclusive")


def wilson(k, n, z=1.959964):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (float(c - h), float(c + h))


def main():
    g7 = json.loads((TAB / "g7_metrics.json").read_text())
    nz_all = M.load("nz")
    nz = [a for a in nz_all if "2016-01-01" <= a["date"] <= "2025-12-31"]
    tga, fda = M.load("tga"), M.load("fda")
    osd = {"tga": {a["id"]: a for a in tga}, "fda": {a["id"]: a for a in fda}}
    links = load_links("primary")
    lag, by = lags_for(nz, links, osd)
    assert all(-365 <= v <= 365 for v in lag.values()), "lag outside the block"
    res = dict(n_primary_nz=len(nz), g7=g7)
    gate_ok = g7["precision_adjudicated"] >= 0.80 and len(lag) >= 300
    res["matcher_gate"] = dict(precision=g7["precision_adjudicated"], n_linked=len(lag), passed=gate_ok)
    h1 = h1_block(nz, lag, "H1 primary (earliest of TGA and FDA)")
    h1["verdict"] = verdict_h1(h1, gate_ok)
    res["H1"] = h1
    # H2 linkage rate
    cl_all = [nz_core(a) for a in nz]
    linked_flag = [int(a["id"] in lag) for a in nz]
    lo, hi, _ = cluster_boot(linked_flag, lambda s: float(np.mean(s)), cl_all)
    rate = float(np.mean(linked_flag))
    res["H2"] = dict(rate=rate, ci=(lo, hi), verdict=three_way(lo, hi, 0.70),
                     recall_adjusted_exploratory=(rate / g7["recall_adjusted"]) if g7.get("recall_adjusted") else None)
    # H3 subgroups
    grp = {}
    for a in nz:
        if a["id"] not in lag:
            continue
        ov = by[a["id"]]
        fe = [o for o in ov if "specialty" in o]
        grp[a["id"]] = dict(ivd_sw=S.ivd(a, fe) or S.software(a, fe), implant=S.implant(a, ov))
    ids = list(grp)
    cl = {a["id"]: nz_core(a) for a in nz}

    def diff(sample):
        x = [lag[i] for i in sample if grp[i]["ivd_sw"]]
        y = [lag[i] for i in sample if grp[i]["implant"]]
        return (med(x) - med(y)) if x and y else None

    xs = [lag[i] for i in ids if grp[i]["ivd_sw"]]
    ys = [lag[i] for i in ids if grp[i]["implant"]]
    h3 = dict(n_ivd_or_software=len(xs), n_implant=len(ys), median_ivd_or_software=med(xs), median_implant=med(ys),
              difference=(med(xs) - med(ys)) if xs and ys else None)
    if len(xs) >= 10 and len(ys) >= 10:
        lo, hi, nb = cluster_boot(ids, diff, [cl[i] for i in ids])
        h3.update(ci=(lo, hi), boot_valid=nb, verdict=three_way(lo, hi, 7))
    else:
        h3["verdict"] = "Inconclusive (fewer than 10 actions in a group)"
    res["H3"] = h3
    # S1 per regulator, S6 sensitivities, S7 pilot
    res["S1_tga_only"] = h1_block(nz, lags_for(nz, links, osd, srcs=("tga",))[0], "S1 against TGA only")
    res["S1_fda_only"] = h1_block(nz, lags_for(nz, links, osd, srcs=("fda",))[0], "S1 against FDA only")
    res["S6_rule_links_only"] = h1_block(nz, lags_for(nz, links, osd, kinds={"rule"})[0], "S6 rule links only")
    nz_date = {a["id"]: d(a["date"]) for a in nz}
    links180 = [l for l in links if abs((nz_date[l["nz"]] - d(osd[l["src"]][l["os"]]["date"])).days) <= 180]
    l180 = lags_for(nz, links180, osd)[0]
    res["S6_block_180"] = h1_block(nz, l180, "S6 +-180-day block")
    tt = {}
    for a in nz:
        if a["id"] in lag:
            orgc = {M.firm_core(p.get("org", "")) for p in a["products"]} - {""}
            tt[a["id"]] = any(c in orgc for o in by[a["id"]] if "artg" in o for c in {M.firm_core(f) for f in o["firm"]})
    res["S6_trans_tasman"] = h1_block([a for a in nz if tt.get(a["id"])], lag, "S6 trans-Tasman sponsor")
    res["S6_not_trans_tasman"] = h1_block([a for a in nz if a["id"] in lag and not tt.get(a["id"])], lag, "S6 other")
    pilot_links = load_links("pilot_frozen")
    if pilot_links:
        pnz = [a for a in nz_all if "2012-07-01" <= a["date"] <= "2015-12-31"]
        res["S7_pilot"] = h1_block(pnz, lags_for(pnz, pilot_links, osd)[0], "S7 pilot window 2012-2015")
    # S3 by year
    res["S3_by_year"] = {y: dict(n=len(v), median=med(v)) for y, v in sorted(
        {y: [lag[a["id"]] for a in nz if a["id"] in lag and a["date"][:4] == y] for y in sorted({a["date"][:4] for a in nz})}.items())}
    # S4 FDA events naming NZ in their distribution, 2016-01-01..2024-12-31; links from primary + pilot runs
    allnz = {a["id"]: a for a in nz_all}
    link_by_os = defaultdict(list)
    for l in links + pilot_links:
        link_by_os[(l["src"], l["os"])].append(allnz[l["nz"]])
    s4 = [e for e in fda if "2016-01-01" <= e["date"] <= "2024-12-31" and any(r.search(e["distribution"]) for r in NZ_RE)]
    times, events = [], []
    within = 0
    for e in s4:
        ls = [(d(a["date"]) - d(e["date"])).days for a in link_by_os.get(("fda", e["id"]), [])]
        if ls and min(ls) <= 180:
            within += 1
        t = max(min(ls), 0) if ls else 365
        times.append(t)
        events.append(int(bool(ls)))
    km = []
    s_val, at_risk = 1.0, len(times)
    for t in sorted(set(t for t, ev in zip(times, events) if ev)):
        dcount = sum(1 for tt_, ev in zip(times, events) if tt_ == t and ev)
        at_risk = sum(1 for tt_ in times if tt_ >= t)
        s_val *= 1 - dcount / at_risk
        km.append((t, 1 - s_val))
    res["S4_fda_distribution_names_nz"] = dict(n_events=len(s4), with_nz_action_within_180=within,
                                               share=within / len(s4) if s4 else None, ci=wilson(within, len(s4)),
                                               km_cumulative=[(t, round(v, 4)) for t, v in km if t in (0, 7, 14, 30, 60, 90, 180, 365) or t == km[-1][0]] if km else [],
                                               km_cumulative_full=[(t, round(v, 4)) for t, v in km])
    # S5 Pharmac coverage (Class I, 2016-01-01..2025-06-30)
    import pandas as pd
    ph = pd.read_excel(M.DATA / "raw" / "pharmac_devices_2026-12.xlsx", header=1, dtype=str, keep_default_na=False)
    brands = defaultdict(set)
    for sname, bname in zip(ph["SupplierName"], ph["BrandName"]):
        c = M.firm_core(sname)
        if c and bname.strip():
            brands[c].add(M.norm_text(bname))
    s5 = []
    for src, acts in (("tga", tga), ("fda", fda)):
        for o in acts:
            if not ("2016-01-01" <= o["date"] <= "2025-06-30"):
                continue
            cls1 = ("Class I" in o.get("hazard", [])) if src == "tga" else (o.get("fda_class") == "Class I")
            if not cls1:
                continue
            text = M.norm_text(" ".join(o["products"]))[:1500]
            hit = any(fuzz.token_set_ratio(b, text) >= 90 for c in {M.firm_core(f) for f in o["firm"]} for b in brands.get(c, ()) if b)
            if hit:
                ls = [(d(a["date"]) - d(o["date"])).days for a in link_by_os.get((src, o["id"]), [])]
                s5.append(int(bool(ls) and min(ls) <= 180))
    res["S5_pharmac_class1"] = dict(n=len(s5), without_nz_action_within_180=len(s5) - sum(s5),
                                    share_without=(1 - np.mean(s5)) if s5 else None, ci=wilson(len(s5) - sum(s5), len(s5)))
    (TAB / "analysis.json").write_text(json.dumps(res, indent=1, default=float))
    with open(TAB / "lags_primary.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["nz_id", "nz_date", "earliest_overseas", "lag_days", "n_linked_overseas"])
        for a in nz:
            if a["id"] in lag:
                ov = by[a["id"]]
                w.writerow([a["id"], a["date"], min(o["date"] for o in ov), lag[a["id"]], len(ov)])
    print(json.dumps({k: res[k] for k in ("matcher_gate", "H1", "H2", "H3")}, indent=1, default=float))


if __name__ == "__main__":
    main()
