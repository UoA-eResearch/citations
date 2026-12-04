"""Snapshot Health NZ's diagnostic wait-time dashboard (Power BI publish-to-web) before preregistration.

  python3 -I code/snapshot.py schema     -> data/raw/models_and_exploration.json (+ sha256); prints tables and columns
  python3 -I code/snapshot.py pull       -> data/raw/<table>.json raw responses (+ sha256), data/diagnostic_extract.csv,
                                            data/waitlist.csv; prints row counts, districts, modalities and months only

The endpoint is the public one the embedded report itself calls; the resource key is the one in the page's embed URL
(https://www.healthnz.govt.nz/about-us/health-data/data-sets-and-collections/diagnostic-data-and-statistics). It is
unofficial and could change, which is why the raw responses are kept with hashes. Standard library only.

Blindness: this script prints no outcome value (no numerator, denominator, share or waitlist count, and no trend).
plan.md is written after the snapshot and before any outcome is looked at.
"""
import base64
import csv
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
RAW = RUN / "data" / "raw"
EMBED_R = "eyJrIjoiMTgzYTUyZTItYjNmZC00MWU0LWI2ZWUtYTkyNzU0OWFmNDdmIiwidCI6ImJlZDRkYTUxLTNjZGItNGQwZC1iYWY4LWZiODBkNTMyNjhlMyJ9"
KEY = json.loads(base64.b64decode(EMBED_R + "=" * (-len(EMBED_R) % 4)))["k"]
API = "https://wabi-australia-east-b-primary-api.analysis.windows.net/public/reports"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"


def http(url, body=None):
    req = urllib.request.Request(url, data=None if body is None else json.dumps(body).encode(),
                                 headers={"X-PowerBI-ResourceKey": KEY, "User-Agent": UA, "Accept": "application/json",
                                          **({"Content-Type": "application/json"} if body is not None else {})})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def save(name, raw):
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / name).write_bytes(raw)
    h = hashlib.sha256(raw).hexdigest()
    with open(RAW / "SHA256SUMS", "a") as f:
        f.write(f"{h}  {name}\n")
    return json.loads(raw)


def schema():
    me = save("models_and_exploration.json", http(f"{API}/{KEY}/modelsAndExploration?preferReadOnlySession=true"))
    m = me["models"][0]
    print("model id", m["id"], "| dbName", m["dbName"], "| report", me["exploration"]["report"]["objectId"])
    print("pages:", [s.get("displayName") for s in me["exploration"]["sections"]])
    cs = save("conceptual_schema.json", http(f"{API}/conceptualschema", {"modelIds": [m["id"]], "userPreferredLocale": "en-US"}))
    for e in cs["schemas"][0]["schema"]["Entities"]:
        props = [(p["Name"], "measure" if "Measure" in p else "column") for p in e.get("Properties", [])]
        print(f"table {e['Name']!r}: {props}")


def query(entity, groups, measures, model, window=60000):
    """One semantic query: group by `groups` and evaluate the dashboard's own (masked) `measures`.

    Only the published, masked measures are queried, never the raw NUMERATOR / DENOMINATOR / WAITLIST columns, so Health
    NZ's small-cell suppression is respected."""
    sel = [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": g}, "Name": f"t.{g}"} for g in groups]
    sel += [{"Measure": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": s}, "Name": f"t.{s}"} for s in measures]
    body = {"version": "1.0.0", "queries": [{"Query": {"Commands": [{"SemanticQueryDataShapeCommand": {
        "Query": {"Version": 2, "From": [{"Name": "t", "Entity": entity, "Type": 0}], "Select": sel},
        "Binding": {"Primary": {"Groupings": [{"Projections": list(range(len(sel)))}]},
                    "DataReduction": {"DataVolume": 4, "Primary": {"Window": {"Count": window}}}, "Version": 1}}}]},
        "QueryId": "", "ApplicationContext": {"DatasetId": model["dbName"], "Sources": [{"ReportId": model["report"]}]}}],
        "cancelQueries": [], "modelId": model["id"]}
    return http(f"{API}/querydata?synchronous=true", body)


def decode(resp, ncols):
    """Decode a Power BI DSR response (value dictionaries, R = repeat-previous bitmask, Ø = null bitmask)."""
    data = resp["results"][0]["result"]["data"]
    dsr = data["dsr"]["DS"][0]
    dicts = dsr.get("ValueDicts", {})
    ph = dsr["PH"][0]
    rows_raw = next(v for k, v in ph.items() if k.startswith("DM"))
    if dsr.get("IC") is False or "RT" in dsr:
        raise RuntimeError("incomplete result (window too small or restart token present)")
    schema_s = rows_raw[0]["S"]
    out, prev = [], [None] * ncols
    for r in rows_raw:
        c = r.get("C", [])
        rep, nul = r.get("R", 0), r.get("Ø", 0)
        row, it = [], iter(c)
        for i in range(ncols):
            if rep >> i & 1:
                v = prev[i]
            elif nul >> i & 1:
                v = None
            else:
                v = next(it)
                dn = schema_s[i].get("DN")
                if dn is not None and isinstance(v, int):
                    v = dicts[dn][v]
            row.append(v)
        prev = row
        out.append(row)
    return out


def pull():
    me = json.loads((RAW / "models_and_exploration.json").read_text())
    m = me["models"][0]
    model = {"id": m["id"], "dbName": m["dbName"], "report": me["exploration"]["report"]["objectId"]}
    specs = {
        "diagnostic_extract": ("Diagnostic Extract", ["District", "Region", "MONTH_YEAR", "Modality"],
                               ["Masked_Numerator", "Masked_Denominator"]),
        "waitlist": ("Waitlist Data", ["District", "Region", "MONTH_YEAR", "Modality"], ["Masked_Waitlist"]),
    }
    for name, (entity, groups, sums) in specs.items():
        resp = save(f"{name}.json", query(entity, groups, sums, model))
        rows = decode(resp, len(groups) + len(sums))
        with open(RUN / "data" / f"{name}.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(groups + sums)
            w.writerows(rows)
        print(f"{name}: {len(rows)} rows; columns {groups + sums}")
        for i, g in enumerate(groups):
            vals = sorted({str(r[i]) for r in rows})
            show = vals if len(vals) <= 25 else vals[:3] + ["..."] + vals[-3:]
            print(f"   {g}: {len(vals)} distinct: {show}")
        for j, s in enumerate(sums):
            k = len(groups) + j
            tokens = sorted({str(r[k]) for r in rows if r[k] is not None and not isinstance(r[k], (int, float))})
            print(f"   {s}: {sum(r[k] is None for r in rows)} null, "
                  f"{sum(isinstance(r[k], (int, float)) for r in rows)} numeric, non-numeric tokens {tokens[:10]}")


if __name__ == "__main__":
    {"schema": schema, "pull": pull}[sys.argv[1]]()
