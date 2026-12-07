"""G2 coverage for the NAGPRA study: every stage's units and what happened to them.

Usage: python -I code/coverage_build.py   (after the fetch, extraction, MIA walk, validation and analyse.py)
"""
import json
import os
import sys

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RUN, "..", "..", "tools"))
from coverage import Coverage  # noqa: E402

OUT = os.path.join(RUN, "results", "tables", "coverage.json")
if os.path.exists(OUT):
    os.remove(OUT)
MONTHS = ["2022-04", "2022-10", "2023-04", "2023-10", "2024-04", "2025-04"]

cov = Coverage("dpla_part_files", OUT)
for m in MONTHS:
    man = os.path.join(RUN, "data", "dpla", m, "manifest.json")
    if not os.path.exists(man):
        cov.attempt(m)
        cov.drop(m, "no manifest")
        continue
    mj = json.load(open(man))
    for p in mj["parts"]:  # 3 parts a month in 2022-2024, 12 in 2025-04
        u = f"{m}/{p['local']}"
        cov.attempt(u)
        cov.ok(u) if mj.get("complete") else cov.drop(u, "fetch incomplete")
cov.save()

cov = Coverage("dpla_records_extracted", OUT)
for m in MONTHS:
    s = os.path.join(RUN, "data", "slim", f"dpla_{m}", "_summary.json")
    if os.path.exists(s):
        d = json.load(open(s))
        cov.add_counts(ok=d["rows"], drops={})  # extract_dpla.py asserts rows == parquet metadata rows
    else:
        cov.add_counts(ok=0, drops={f"{m} not extracted": 1})
cov.save()

cov = Coverage("mia_boundaries", OUT)
b = json.load(open(os.path.join(RUN, "data", "slim", "mia", "mia_boundaries.json")))
for date, v in b.items():
    cov.attempt(date)
    cov.ok(date) if v["present"] > 0 else cov.drop(date, "no objects present")
cov.save()

a = json.load(open(os.path.join(RUN, "results", "tables", "analysis.json")))
rows = [r.split("\t") for r in open(os.path.join(RUN, "results", "tables", "strata.tsv")).read().splitlines()]
hdr, rows = rows[0], [dict(zip(rows[0], r)) for r in rows[1:]]
for w in ("T", "P1", "P2"):
    cov = Coverage(f"strata_{w}", OUT)
    for r in rows:
        if r["window"] != w:
            continue
        u = f"{r['source']}|{r['hub']}|{r['dp']}"
        cov.attempt(u)
        if r["eligible"] == "True":
            cov.ok(u)
        elif r["excluded"]:
            cov.drop(u, r["excluded"].split(" 0.")[0].split(" 1.")[0])
        else:
            cov.drop(u, "fewer than 10 A or 10 B records")
    cov.save()

v = os.path.join(RUN, "results", "tables", "validation.json")
if os.path.exists(v):
    d = json.load(open(v))
    cov = Coverage("validation_items", OUT)
    cov.add_counts(ok=d["n"], drops={})
    cov.save()
