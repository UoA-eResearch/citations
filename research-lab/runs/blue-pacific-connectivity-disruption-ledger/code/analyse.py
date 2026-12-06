"""H1, H2 and the secondaries S1-S3, S5-S8 (plan sections 1, 3 and 4; S8 from D2). S4 is in code/s4_alerts.py.

  python3 -I code/analyse.py     -> results/tables/analysis.json

Reads only results/tables/events.csv, cause_codes.csv, cable_panel.csv and coverage_signals.csv.
"""
import csv
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
TAB = RUN / "results" / "tables"
SEED, B = 20261207, 5000
LAND, SEA = {2, 3, 4, 5}, {1}


def wilson(k, n, z=1.959964):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 4), round(c + h, 4)]


def share(k, n):
    return {"k": k, "n": n, "share": round(k / n, 4) if n else None, "ci95": wilson(k, n)}


def h1_rule(land, n15, unknown_share):
    if unknown_share is not None and unknown_share > 0.40:
        return "Inconclusive (unknown > 40%)"
    if n15 < 10:
        return "Inconclusive (fewer than 10 events coded 1-5)"
    p, (lo, hi) = land / n15, wilson(land, n15)
    if p >= 0.50 and lo > 0.35:
        return "Supported"
    if hi < 0.50:
        return "Refuted"
    return "Inconclusive"


def h1_block(codes):
    n_all = len(codes)
    unk = sum(c["category"] == 8 for c in codes)
    c15 = [c for c in codes if c["category"] in LAND | SEA]
    land = sum(c["category"] in LAND for c in c15)
    us = unk / n_all if n_all else None
    return {"coded": n_all, "unknown": unk, "unknown_share": None if us is None else round(us, 4),
            "coded_1_5": len(c15), "on_land": land, "at_sea": len(c15) - land, "on_land_share": share(land, len(c15)),
            "categories": dict(sorted(Counter(c["category"] for c in codes).items())),
            "verdict": h1_rule(land, len(c15), us)}


def cluster_boot_share(c15):
    by = defaultdict(list)
    for c in c15:
        by[c["iso"]].append(c["category"] in LAND)
    keys = sorted(by)
    rng = random.Random(SEED)
    vals = []
    for _ in range(B):
        pick = [x for k in (rng.choice(keys) for _ in keys) for x in by[k]]
        if pick:
            vals.append(sum(pick) / len(pick))
    vals.sort()
    return [round(vals[int(0.025 * len(vals))], 4), round(vals[int(0.975 * len(vals)) - 1], 4)] if vals else None


def incidents(c15):
    """Merge events with the same country and category whose starts fall within 14 days of the previous one."""
    out = []
    for c in sorted(c15, key=lambda c: (c["iso"], c["category"], c["start_utc"])):
        if out and out[-1]["iso"] == c["iso"] and out[-1]["category"] == c["category"] \
                and days_between(out[-1]["last"], c["start_utc"]) <= 14:
            out[-1]["last"] = c["start_utc"]
        else:
            out.append({"iso": c["iso"], "category": c["category"], "last": c["start_utc"]})
    return out


def days_between(a, b):
    from datetime import datetime
    f = "%Y-%m-%dT%H:%MZ"
    return (datetime.strptime(b, f) - datetime.strptime(a, f)).total_seconds() / 86400


def rate_ratio(counts, months, num="single", den="multi"):
    ra = counts[num] / months[num] if months[num] else float("nan")
    rb = counts[den] / months[den] if months[den] else float("nan")
    if rb == 0:
        return float("inf") if ra > 0 else float("nan")
    return ra / rb


def h2_block(events, panel, status_key="status", keep_month=None):
    """Poisson model with cable status as the only covariate: its MLE rate ratio is the ratio of crude rates."""
    cm = {(r["iso"], r["month"]): r[status_key] for r in panel if keep_month is None or keep_month(r)}
    ev_by = Counter()
    for e in events:
        key = (e["iso"], e["start_utc"][:7])
        if key in cm:
            ev_by[key] += 1
    by_country = defaultdict(lambda: {"counts": Counter(), "months": Counter()})
    for (iso, m), s in cm.items():
        by_country[iso]["months"][s] += 1
        by_country[iso]["counts"][s] += ev_by[(iso, m)]
    tot_c, tot_m = Counter(), Counter()
    for d in by_country.values():
        tot_c.update(d["counts"])
        tot_m.update(d["months"])
    rr = rate_ratio(tot_c, tot_m)
    keys = sorted(by_country)
    rng = random.Random(SEED)
    boots = []
    for _ in range(B):
        c, m = Counter(), Counter()
        for k in (rng.choice(keys) for _ in keys):
            c.update(by_country[k]["counts"])
            m.update(by_country[k]["months"])
        boots.append(rate_ratio(c, m))
    finite = sorted(x for x in boots if not math.isnan(x))
    lo = finite[int(0.025 * len(finite))] if finite else None
    hi = finite[int(0.975 * len(finite)) - 1] if finite else None
    if rr >= 2 and lo is not None and lo > 1:
        verdict = "Supported"
    elif hi is not None and hi < 2:
        verdict = "Refuted"
    else:
        verdict = "Inconclusive"
    rnd = lambda x: None if x is None or math.isnan(x) else (x if math.isinf(x) else round(x, 4))  # noqa: E731
    return {"events": dict(tot_c), "country_months": dict(tot_m),
            "rates_per_country_month": {s: round(tot_c[s] / tot_m[s], 4) for s in tot_m if tot_m[s]},
            "rate_ratio_single_vs_multi": rnd(rr), "ci95": [rnd(lo), rnd(hi)],
            "bootstrap_undefined": sum(math.isnan(x) for x in boots), "bootstrap_infinite": sum(math.isinf(x) for x in boots),
            "verdict": verdict}


def main():
    events = [e for e in csv.DictReader(open(TAB / "events.csv")) if e["artefact"] == "0"]
    panel = list(csv.DictReader(open(TAB / "cable_panel.csv")))
    for r in panel:
        r["status_s3"] = "single" if r["status"] == "single" or (r["status"] == "multi" and r["one_station"] == "1") \
            else r["status"]
    s3_status = {(r["iso"], r["month"]): r["status_s3"] for r in panel}
    codes = []
    for c in csv.DictReader(open(TAB / "cause_codes.csv")):
        c["category"] = int(c["category"])
        c["duration_h"] = float(c["duration_h"])
        codes.append(c)
    single = [c for c in codes if c["status"] == "single"]
    out = {"H1": h1_block(single)}
    c15 = [c for c in single if c["category"] in LAND | SEA]

    hl = sum(c["duration_h"] for c in c15 if c["category"] in LAND)
    ht = sum(c["duration_h"] for c in c15)
    out["S1_hours_weighted_on_land_share"] = {"land_hours": round(hl, 2), "coded_1_5_hours": round(ht, 2),
                                             "share": round(hl / ht, 4) if ht else None}
    inc = incidents(c15)
    out["S2"] = {"cluster_bootstrap_ci95": cluster_boot_share(c15),
                 "incidents": share(sum(i["category"] in LAND for i in inc), len(inc))}
    s3_codes = [c for c in codes if s3_status[(c["iso"], c["start_utc"][:7])] == "single"]
    out["S3"] = {"H1": h1_block(s3_codes)}
    out["H2"] = h2_block(events, panel)
    out["S3"]["H2"] = h2_block(events, panel, status_key="status_s3")
    tonga = [{"category": 1, "iso": "TO", "start_utc": s, "duration_h": 0.0}
             for s in ("2019-01-20T00:00Z", "2022-01-15T00:00Z")]
    out["S5_with_pre_window_tonga_sea_faults"] = h1_block(single + tonga)
    s6 = defaultdict(lambda: {"events": 0, "hours": 0.0})
    for e in events:
        for k in (f"country:{e['iso']}", f"status:{e['status']}", f"year:{e['start_utc'][:4]}",
                  f"status_year:{e['status']}/{e['start_utc'][:4]}"):
            s6[k]["events"] += 1
            s6[k]["hours"] = round(s6[k]["hours"] + float(e["duration_h"]), 2)
    out["S6"] = dict(sorted(s6.items()))
    out["S7_outage_confirmed"] = {"all_coded": share(sum(c["outage_confirmed"] == "yes" for c in codes), len(codes)),
                                  "single": share(sum(c["outage_confirmed"] == "yes" for c in single), len(single))}
    cov = {(r["iso"], r["month"]): float(r["detectable_2plus"]) for r in csv.DictReader(open(TAB / "coverage_signals.csv"))}
    out["S8_H2_detectable_months"] = h2_block(events, panel,
                                              keep_month=lambda r: cov.get((r["iso"], r["month"]), 0.0) >= 0.5)
    (TAB / "analysis.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({"H1": out["H1"]["verdict"], "on_land": out["H1"]["on_land_share"], "H2": out["H2"]["verdict"],
                      "RR": out["H2"]["rate_ratio_single_vs_multi"], "ci": out["H2"]["ci95"]}))


if __name__ == "__main__":
    main()
