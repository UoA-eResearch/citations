"""G3 hand traces: three linked primary NZ actions (seeded), each re-derived from the RAW sources without the parser.

Reads the MORD HTML page's Date Commenced with its own regex, each linked TGA action's commencement date from the raw
monthly Excel exports, and each linked FDA event's earliest event_date_initiated from the raw openFDA zip; recomputes
the lag and compares it with results/tables/lags_primary.csv. Writes results/tables/hand_traces.json (IDs, dates and
lags only; no notice text).

  venv/bin/python -I code/hand_trace.py
"""
import csv
import json
import random
import re
import zipfile
from datetime import date
from pathlib import Path

import pandas as pd

RUN = Path(__file__).resolve().parents[1]
RAW, TAB = RUN / "data" / "raw", RUN / "results" / "tables"
lags = {r["nz_id"]: r for r in csv.DictReader(open(TAB / "lags_primary.csv"))}
links = [json.loads(line) for line in open(RUN / "data" / "primary" / "links.jsonl")]
pick = sorted(lags)
random.Random(20261205).shuffle(pick)
pick = pick[:3]


def nz_date(i):
    s = (RAW / "mord" / f"{i}.html").read_text(encoding="utf-8", errors="replace")
    m = re.search(r"Date(?:&nbsp;|\s)Commenced:</td><td>(\d{1,2})/(\d{1,2})/(\d{4})", s)
    return date(int(m[3]), int(m[2]), int(m[1]))


want_tga = {r["os"] for r in links if r["nz"] in pick and r["src"] == "tga"}
want_fda = {r["os"] for r in links if r["nz"] in pick and r["src"] == "fda"}
tga = {}
for f in sorted((RAW / "tga").glob("20*.xls*")):
    d = pd.read_excel(f, dtype=str, keep_default_na=False)
    idc = [c for c in d.columns if "action id" in c.lower() or c.lower().strip() in ("recall action id", "id")][0]
    dc = [c for c in d.columns if "commencement" in c.lower()][0]
    for _, row in d[d[idc].isin(want_tga)].iterrows():
        dt = pd.to_datetime(row[dc], format="ISO8601").date()
        tga[row[idc]] = min(dt, tga.get(row[idc], dt))
fda = {}
with zipfile.ZipFile(RAW / "device-recall.json.zip") as z:
    recs = json.loads(z.read(z.namelist()[0]))["results"]
for r in recs:
    ev = str(r.get("res_event_number", ""))
    if ev in want_fda and r.get("event_date_initiated"):
        dt = date.fromisoformat(r["event_date_initiated"][:10])
        fda[ev] = min(dt, fda.get(ev, dt))
out = []
for i in pick:
    d0 = nz_date(i)
    mine = [r for r in links if r["nz"] == i]
    starts = [(tga if r["src"] == "tga" else fda)[r["os"]] for r in mine]
    e = min(starts)
    lag = (d0 - e).days
    rec = dict(nz_id=i, nz_date_raw=str(d0), linked=[dict(src=r["src"], os=r["os"], kind=r["kind"], start_raw=str(s)) for r, s in zip(mine, starts)],
               earliest_raw=str(e), lag_raw=lag, lag_pipeline=int(lags[i]["lag_days"]), nz_date_pipeline=lags[i]["nz_date"],
               earliest_pipeline=lags[i]["earliest_overseas"], match=lag == int(lags[i]["lag_days"]))
    out.append(rec)
(TAB / "hand_traces.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
