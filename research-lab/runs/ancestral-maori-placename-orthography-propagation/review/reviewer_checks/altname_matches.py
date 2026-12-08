"""Reviewer check 4: name+place matches whose current `name` does not fold to the reference (matched via
name:mi/official_name/alt_name/old_name). Counts only. Run: venv/bin/python -I review/reviewer_checks/altname_matches.py"""
import csv, json, re, unicodedata
from collections import Counter
from pathlib import Path
RUN = Path(__file__).resolve().parents[2]
def fold(s):
    d = "".join(c for c in unicodedata.normalize("NFD", s or "") if not unicodedata.combining(c)).casefold()
    d = re.sub(r"([aeiou])\1", r"\1", d)
    return re.sub(r"[^0-9a-z]", "", d)
c = {r["name_id"]: r for r in csv.DictReader(open(RUN/"results/tables/cohort.csv", encoding="utf-8"))}
ns = {r["name_id"]: r for r in csv.DictReader(open(RUN/"results/tables/name_states.csv", encoding="utf-8"))}
out = Counter(); ex = []
for m in csv.DictReader(open(RUN/"results/tables/cohort_matches.csv", encoding="utf-8")):
    r = c[m["name_id"]]
    if m["route"] == "name+place" and fold(m["osm_name"]) != fold(r["name"]):
        out[f"{r['cohort']}_rows"] += 1
        out[f"{r['cohort']}_names"] += 0
        ex.append((r["cohort"], r["name"], m["osm_name"], m["osm_class"], m["distance_km"], ns[m["name_id"]]["d180_state"]))
names = Counter((e[0]) for e in {(e[0], e[1]) for e in ex})
res = dict(rows=dict((k, v) for k, v in out.items() if v), names_by_cohort=dict(names),
           R_examples=[dict(ref=e[1], osm_name=e[2], osm_class=e[3], km=e[4], name_d180=e[5]) for e in ex if e[0] == "R"])
(Path(__file__).parent/"altname_matches.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
print(json.dumps(res, indent=1, ensure_ascii=False))
