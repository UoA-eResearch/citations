"""Cohorts R and P (plan.md section 0) and the pilot set (section 5) from the Gazetteer and saved Gazette pages.

  python3 -I code/cohort.py   -> results/tables/cohort.csv, pilot_names.csv, cohort_summary.json; G2 stage "cohorts"
"""
import csv
import json
import random
import re
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from names import has_macron  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
RAW = RUN / "data" / "raw"
TAB = RUN / "results" / "tables"
sys.path.insert(0, str(RUN.parents[1] / "tools"))
from coverage import Coverage  # noqa: E402

GAZ = RAW / "gazetteer" / "gaz_20261206.csv"
EXTRACT = date(2026, 12, 4)
R_CUTOFF = EXTRACT - timedelta(days=180)          # 2026-06-07
P_END = date(2026, 12, 6)
UNDERSEA_NOTICES = {"2025-ln2276", "2026-ln2837", "2026-ln6418"}  # D1: ln6418 is an undersea notice too
MONTHS = {m: i for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}


def notice_date(nid):
    p = RAW / "gazette" / f"{nid}.html"
    if not p.exists():
        return None
    t = p.read_text(errors="replace")
    m = re.search(r"Publication Date(?:\s|<[^>]+>)*(\d{1,2})(?:\s|<[^>]+>)*(\w{3})(?:\s|<[^>]+>)*(\d{4})", t)
    return date(int(m.group(3)), MONTHS[m.group(2)], int(m.group(1))) if m else None


def undersea(r):
    return (r["nzgb_ref"] in UNDERSEA_NOTICES or r["feat_type"].lower().startswith("undersea")
            or bool(r.get("gebco", "").strip()) or bool(r.get("scufn", "").strip()))


def main():
    TAB.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader(open(GAZ, encoding="utf-8-sig")))
    official = [r for r in rows if r["status"].startswith("Official")]
    cov = Coverage("cohorts", TAB / "coverage.json")
    out, dates = [], {}
    for r in official:
        if not has_macron(r["name"]) or not re.match(r"^202[56]-ln\d+$", r["nzgb_ref"].strip()):
            continue
        cov.attempt(r["name_id"])
        nid = r["nzgb_ref"].strip()
        if undersea(r):
            cov.drop(r["name_id"], "undersea feature")
            continue
        if nid not in dates:
            dates[nid] = notice_date(nid)
        d = dates[nid]
        if d is None:
            cov.drop(r["name_id"], "notice date not resolved")
            continue
        if d <= R_CUTOFF:
            c = "R"
        elif d <= P_END:
            c = "P"
        else:
            cov.drop(r["name_id"], "notice after 2026-12-06")
            continue
        out.append(dict(name_id=r["name_id"], feat_id=r["feat_id"], name=r["name"], status=r["status"],
                        feat_type=r["feat_type"], notice=nid, notice_date=d.isoformat(),
                        day180=(d + timedelta(days=180)).isoformat(), cohort=c, lat=r["crd_latitude"],
                        lon=r["crd_longitude"], land_district=r["land_district"], geom_type=r["geom_type"]))
        cov.ok(r["name_id"])
    cov.save()
    with open(TAB / "cohort.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    # pilot: 300 official names without macrons, nzgb_ref year 2017-2024 (D1), outside every analysis set
    pool = [r for r in official if not has_macron(r["name"]) and re.match(r"^20(1[7-9]|2[0-4])[- ]", r["nzgb_ref"].strip())
            and not undersea(r)]
    pool.sort(key=lambda r: int(r["name_id"]))
    pilot = random.Random(20261206).sample(pool, 300)
    with open(TAB / "pilot_names.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["name_id", "feat_id", "name", "feat_type", "nzgb_ref", "lat", "lon"])
        w.writeheader()
        for r in pilot:
            w.writerow(dict(name_id=r["name_id"], feat_id=r["feat_id"], name=r["name"], feat_type=r["feat_type"],
                            nzgb_ref=r["nzgb_ref"], lat=r["crd_latitude"], lon=r["crd_longitude"]))
    summ = dict(official=len(official), cohort_counts=Counter(o["cohort"] for o in out),
                by_notice={k: dict(n=v, date=dates[k].isoformat()) for k, v in Counter(o["notice"] for o in out).items()},
                feat_types={c: Counter(o["feat_type"] for o in out if o["cohort"] == c).most_common(15) for c in "RP"},
                pilot_pool=len(pool), pilot=len(pilot), r_cutoff=R_CUTOFF.isoformat())
    (TAB / "cohort_summary.json").write_text(json.dumps(summ, indent=1, ensure_ascii=False))
    print(json.dumps(summ, indent=1, ensure_ascii=False)[:2500])


if __name__ == "__main__":
    main()
