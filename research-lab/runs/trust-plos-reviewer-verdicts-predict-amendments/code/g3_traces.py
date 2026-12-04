"""G3 hand traces and invariants after linkage. Prints DOIs, dates, answers and classes only (no notice text).

  python3 -I code/g3_traces.py   -> results/g3_traces.txt
"""
import csv
import json
import random
import re
import zipfile
from collections import Counter
from datetime import date
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
rows = {r["doi"]: r for r in csv.DictReader(open(RUN / "data" / "analysis.csv"))}
events = list(csv.DictReader(open(RUN / "data" / "events.csv")))
notices = {}
for l in open(RUN / "data" / "notices.jsonl"):
    n = json.loads(l)
    for d in n["related"]:
        notices.setdefault(d, []).append(n)
classes = {r["notice_doi"]: r["class"] for r in csv.DictReader(open(RUN / "results" / "tables" / "notice_classes.csv"))}
z = zipfile.ZipFile(RUN / "data" / "raw" / "allofplos.zip")
cutoff = date.fromisoformat(json.load(open(RUN / "results" / "tables" / "harvest.json"))["cutoff"])
rng = random.Random(20261205)
pick = []
for cond in (lambda r: r["exposure"] == "1" and r["e_primary"] == "1",
             lambda r: r["exposure"] == "0" and r["e_primary"] == "1",
             lambda r: r["exposure"] == "1" and r["e_primary"] == "0" and r["e_S3_negative_control_minor"] == "1"):
    cands = sorted(d for d, r in rows.items() if cond(r))
    pick.append(rng.choice(cands))
lines = []
for d in pick:
    r = rows[d]
    x = z.read(d.replace("10.1371/", "") + ".xml").decode("utf-8", "replace")
    pub = re.search(r'<pub-date pub-type="epub">.*?<day>(\d+)</day>\s*<month>(\d+)</month>\s*<year>(\d+)</year>', x, re.S)
    raw_pub = date(int(pub.group(3)), int(pub.group(2)), int(pub.group(1))).isoformat()
    lines.append(f"TRACE {d} ({r['journal']}): raw epub {raw_pub} vs cohort {r['pub_date']}; final round {r['final_round']}; "
                 f"Q1 {r['final_q1']}; Q2 {r['final_q2'] or '-'}; exposure {r['exposure']}")
    for n in sorted(notices.get(d, []), key=lambda n: n["date"]):
        cls = classes.get(n["notice_doi"], "-") if n["type"] == "correction" else "-"
        lines.append(f"    notice {n['notice_doi']} {n['type']} {n['date']} class {cls} source {n['source']}")
    for e in events:
        if e["doi"] == d:
            lines.append(f"    event {e['kind']} {e['date']} ({e['source']})")
    exp_t = None
    prim = sorted(e["date"] for e in events if e["doi"] == d and e["kind"] in ("retraction", "eoc", "corr_substantive"))
    if prim:
        exp_t = (date.fromisoformat(prim[0]) - date.fromisoformat(r["pub_date"])).days + 0.5
    else:
        exp_t = (cutoff - date.fromisoformat(r["pub_date"])).days + 0.5
    lines.append(f"    primary: e={r['e_primary']} t={r['t_primary']} (by hand: e={int(bool(prim))} t={exp_t})")
# invariants
ev_dates = [(e["doi"], date.fromisoformat(e["date"])) for e in events]
before = sum(1 for d, dt in ev_dates if dt < date.fromisoformat(rows[d]["pub_date"]))
after = sum(1 for d, dt in ev_dates if dt > cutoff)
prim_articles = len({e["doi"] for e in events if e["kind"] in ("retraction", "eoc", "corr_substantive")})
lines.append(f"INVARIANT events dated before publication: {before} of {len(events)}")
lines.append(f"INVARIANT events dated after the cutoff: {after}")
lines.append(f"INVARIANT articles with a primary-kind event in events.csv = {prim_articles}; e_primary sum = "
             f"{sum(int(r['e_primary']) for r in rows.values())}")
lines.append(f"INVARIANT negative times: {sum(float(r['t_primary']) <= 0 for r in rows.values())}; "
             f"max follow-up days {max(float(r['t_primary']) for r in rows.values()):.1f}")
mult = Counter(e["doi"] for e in events if e["kind"] in ("retraction", "eoc", "corr_substantive"))
lines.append(f"INFO articles with more than one primary-kind event: {sum(v > 1 for v in mult.values())}")
(RUN / "results" / "g3_traces.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
