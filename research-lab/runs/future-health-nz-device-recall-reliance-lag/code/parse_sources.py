"""Parse raw collections into one action table per source. Links nothing; computes no lag.

  venv/bin/python -I code/parse_sources.py   -> data/actions_nz.jsonl, data/actions_tga.jsonl, data/actions_fda.jsonl,
                                               results/tables/coverage_parse.json, results/tables/parse_summary.json
"""
import calendar
import glob
import json
import re
import sys
import zipfile
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

import pandas as pd

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN.parents[1] / "tools"))
from coverage import Coverage  # noqa: E402

RAW = RUN / "data" / "raw"
PRODUCT_LABELS = ("Brand Name:", "Model:", "Affected:", "Software version:", "Recalling Organisation:",
                  "Contact Information:", "Manufacturer:")
KEYS = {"Brand Name:": "brand", "Model:": "model", "Affected:": "affected", "Software version:": "software",
        "Recalling Organisation:": "org", "Manufacturer:": "manufacturer"}


def cells(x):
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", x, re.S | re.I):
        c = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t).replace("&nbsp;", " ")).strip()
             for t in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S | re.I)]
        if len(c) >= 2 and c[0].endswith(":"):
            yield c[0], " ".join(c[1:]).strip()


def nz_date(s):
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", s)
    return date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat() if m else ""


def parse_nz(cov_list):
    listed = sorted(set(re.findall(r"RecallDetail\.asp\?ID=(\d+)", (RAW / "mord_device_list.html").read_text(encoding="latin-1"))), key=int)
    out = []
    for i in listed:
        u = f"nz {i}"
        cov_list.attempt(u)
        f = RAW / "mord" / f"{i}.html"
        if not f.exists():
            cov_list.drop(u, "detail page not crawled")
            continue
        x = f.read_text(encoding="latin-1")
        rec = dict(id=i, products=[], issue="", action_type="", action="", level="", date="", ref="", type="")
        cur = None
        for k, v in cells(x):
            if k == "Brand Name:":
                cur = {}
                rec["products"].append(cur)
            if k in KEYS and cur is not None:
                cur[KEYS[k]] = v
            elif k == "Issue:":
                rec["issue"] = v
            elif k == "Recall action type:":
                rec["action_type"] = v
            elif k == "Recall action:":
                rec["action"] = v
            elif k == "Level of recall:":
                rec["level"] = v
            elif k == "Date Commenced:":
                rec["date"] = nz_date(v)
            elif k == "Medsafe Reference:":
                rec["ref"] = v
            elif k == "Type of Product:":
                rec["type"] = v
        if not rec["date"]:
            cov_list.drop(u, "no parseable Date Commenced")
            continue
        if not rec["products"]:
            cov_list.drop(u, "no product block")
            continue
        out.append(rec)
        cov_list.ok(u)
    return out, len(listed)


def parse_tga(cov):
    rows, month_checks = [], {}
    for f in sorted(glob.glob(str(RAW / "tga" / "20[0-9][0-9]-[0-9][0-9].xls*"))):
        tag = Path(f).stem
        y, m = map(int, tag.split("-"))
        d = pd.read_excel(f, dtype=str, keep_default_na=False)
        footer = d["Type of Product"].str.strip() == ""  # each export ends with a report timestamp and disclaimer text
        n_footer = int(footer.sum())
        d = d[~footer].copy()
        dt = pd.to_datetime(d["Action Commencement Date"], format="ISO8601", errors="coerce")
        lo, hi = date(y, m, 1), date(y, m, calendar.monthrange(y, m)[1])
        inside = dt.dt.date.between(lo, hi)
        month_checks[tag] = dict(rows=len(d), footer_rows=n_footer, no_date=int(dt.isna().sum()), outside_month=int((~inside & dt.notna()).sum()))
        d["_date"] = dt.dt.date.astype(str).where(dt.notna(), "")
        d["_month"] = tag
        rows.append(d)
    if not rows:
        return [], month_checks
    d = pd.concat(rows, ignore_index=True)
    acts = []
    for aid, g in d.groupby("TGA Action ID", sort=True):
        u = f"tga {aid}"
        cov.attempt(u)
        dates = sorted(x for x in g["_date"] if x)
        if not dates:
            cov.drop(u, "no commencement date on any row")
            continue
        acts.append(dict(id=aid, date=dates[0], products=sorted(set(g["Product Name/Description"])),
                         artg=sorted(set(x for x in g["ARTG Number"] if x)),
                         udi=sorted(set(x for x in g["Unique Device Identifier (UDI)"] if x)),
                         firm=sorted(set(g["Responsible Entity"])), reason=" ".join(sorted(set(g["Reason for the Action"]))),
                         action_type=sorted(set(g["Action Type"])), level=sorted(set(g["Action Level"])),
                         hazard=sorted(set(x for x in g["Hazard Classification"] if x)), rows=len(g),
                         duplicated_across_months=int(g["_month"].nunique() > 1)))
        cov.ok(u)
    return acts, month_checks


def parse_fda(cov):
    z = zipfile.ZipFile(RAW / "device-recall.json.zip")
    rec = json.loads(z.read(z.namelist()[0]))["results"]
    z2 = zipfile.ZipFile(RAW / "device-enforcement-0001-of-0001.json.zip")
    enf = {r["recall_number"]: r.get("classification", "") for r in json.loads(z2.read(z2.namelist()[0]))["results"]}
    ev = defaultdict(list)
    for r in rec:
        ev[r.get("res_event_number") or f"cfres{r.get('cfres_id')}"].append(r)
    rank = {"Class I": 1, "Class II": 2, "Class III": 3}
    acts = []
    for eid, rs in sorted(ev.items()):
        u = f"fda {eid}"
        cov.attempt(u)
        dates = sorted(r["event_date_initiated"] for r in rs if r.get("event_date_initiated"))
        if not dates:
            cov.drop(u, "no event_date_initiated")
            continue
        classes = [enf.get(r.get("product_res_number", ""), "") for r in rs]
        cls = min((c for c in classes if c in rank), key=rank.get, default="")
        acts.append(dict(id=eid, date=dates[0], products=[r.get("product_description", "") for r in rs],
                         code_info=[r.get("code_info", "") for r in rs], firm=sorted(set(r.get("recalling_firm", "") for r in rs)),
                         reason=" ".join(sorted(set(r.get("reason_for_recall", "") for r in rs))),
                         root_cause=sorted(set(r.get("root_cause_description", "") or "" for r in rs)),
                         specialty=sorted(set((r.get("openfda") or {}).get("medical_specialty_description", "") or "" for r in rs)),
                         device_name=sorted(set((r.get("openfda") or {}).get("device_name", "") or "" for r in rs)),
                         product_code=sorted(set(r.get("product_code", "") or "" for r in rs)),
                         distribution=" | ".join(sorted(set(r.get("distribution_pattern", "") or "" for r in rs))),
                         fda_class=cls, n_products=len(rs)))
        cov.ok(u)
    return acts


def main():
    cp = RUN / "results" / "tables" / "coverage_parse.json"
    if cp.exists():
        cp.unlink()
    cov = Coverage("parse raw collections", cp, allowed=())
    nz, n_listed = parse_nz(cov)
    tga, months = parse_tga(cov)
    fda = parse_fda(cov)
    cov.save()
    for name, acts in (("nz", nz), ("tga", tga), ("fda", fda)):
        with open(RUN / "data" / f"actions_{name}.jsonl", "w") as f:
            for a in acts:
                f.write(json.dumps(a) + "\n")
    summ = dict(parsed_at=datetime.now().astimezone().isoformat(timespec="minutes"), nz_listed=n_listed, nz_parsed=len(nz),
                nz_by_year=dict(sorted(Counter(a["date"][:4] for a in nz).items())),
                nz_products_per_action=dict(sorted(Counter(min(len(a["products"]), 5) for a in nz).items())),
                tga_months=len(months), tga_rows=sum(v["rows"] for v in months.values()),
                tga_rows_no_date=sum(v["no_date"] for v in months.values()),
                tga_rows_outside_month=sum(v["outside_month"] for v in months.values()),
                tga_months_with_rows_outside=[k for k, v in months.items() if v["outside_month"]],
                tga_months_empty=[k for k, v in months.items() if v["rows"] == 0],
                tga_actions=len(tga), tga_actions_spanning_months=sum(a["duplicated_across_months"] for a in tga),
                tga_by_year=dict(sorted(Counter(a["date"][:4] for a in tga).items())),
                fda_events=len(fda), fda_by_year=dict(sorted(Counter(a["date"][:4] for a in fda).items())),
                fda_class=dict(Counter(a["fda_class"] or "none" for a in fda)),
                fda_distribution_names_nz=sum(bool(re.search(r"\bnew zealand\b", a["distribution"], re.I) or re.search(r"\bNZ\b", a["distribution"])) for a in fda))
    (RUN / "results" / "tables" / "parse_summary.json").write_text(json.dumps(summ, indent=1))
    (RUN / "results" / "tables" / "tga_month_checks.json").write_text(json.dumps(months, indent=1))
    print(json.dumps({k: v for k, v in summ.items() if not k.endswith("by_year")}, indent=1))


if __name__ == "__main__":
    main()
