"""D12 (post-result, prompted by the independent review): the lab's own implementation of the outcome
reclassification sensitivities and the event composition. Aggregates only: no DOI, notice text or name is written.

  venv/bin/python -I code/d12_reclassify.py   -> results/tables/d12_reclassify.json

Each rule is applied to the notice text (title + body) of every cohort article's first retraction, not to chosen
units. A retraction that becomes non-qualifying is a competing event: follow-up is censored at its date, as in the
plan's primary rule.
- A: qualifying retractions whose notice names "peer review", "peer-review", "reviewer" or "referee" become
  competing.
- B: A, plus notices citing manipulation of the (peer review and) publication process.
Fits use h1.py's own cox() and exact_rr(). Also: the composition of the exposed qualifying events under these text
rules, and leave-two-out over exposed events (each left-out event censored at its date).
"""
import csv
import itertools
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import h1  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
OD = RUN / "data" / "outcomes"
CUTOFF = date(2026, 12, 5)
PR = re.compile(r"peer[- ]review|reviewer|referee", re.I)
PM = re.compile(r"manipulat\w*\s+(?:of\s+)?(?:the\s+)?(?:peer[- ]review\s+and\s+)?publication\s+process", re.I)

notices = {}
for line in open(OD / "notices.jsonl"):
    n = json.loads(line)
    notices[n["notice_doi"].lower()] = (n.get("title") or "") + " " + (n.get("body") or "")
first_notice = {}
for r in sorted(csv.DictReader(open(OD / "events.csv")), key=lambda r: r["date"]):
    if r["kind"] == "retraction" and date.fromisoformat(r["date"]) <= CUTOFF and r["doi"] not in first_notice:
        first_notice[r["doi"]] = notices.get(r["notice"].lower(), "")

df = h1.load()
has_notice = df["article_id"].map(lambda d: d in first_notice)
txt = df["article_id"].map(lambda d: first_notice.get(d, ""))
q = df["e_primary"] == 1
assert int((df["e_S3"] == 1).sum()) == int(has_notice.sum()), "first-retraction notices do not match e_S3"
flagA = txt.map(lambda s: bool(PR.search(s)))
flagB = flagA | txt.map(lambda s: bool(PM.search(s)))

res = {"retracted": int((df["e_S3"] == 1).sum()), "qualifying_primary": int(q.sum())}
exp_q = q & (df["exp050"] == 1)
res["exposed_qualifying_events"] = int(exp_q.sum())
res["exposed_event_composition"] = {
    "notice_names_peer_review_or_reviewer": int((exp_q & flagA).sum()),
    "notice_cites_publication_process_manipulation_only": int((exp_q & ~flagA & flagB).sum()),
    "neither": int((exp_q & ~flagB).sum())}
res["all_retractions_citing_process_manipulation"] = int(((df["e_S3"] == 1) & txt.map(lambda s: bool(PM.search(s)))).sum())

for name, flag in (("A", flagA), ("B", flagB)):
    d = df.copy()
    d["e_rc"] = ((d["e_primary"] == 1) & ~flag).astype(int)
    c = h1.cox(d, "exp050", "t_primary", "e_rc")
    ex = h1.exact_rr(d, "exp050", "t_primary", "e_rc")
    res[f"sensitivity_{name}"] = {
        "events": int(d["e_rc"].sum()), "events_exposed": c["events_exposed"],
        "cox_HR": c["HR"], "cox_lo": c["lo"], "cox_hi": c["hi"], "cox_verdict": h1.verdict(c["HR"], c["lo"], c["hi"]),
        "exact_RR": ex["RR"], "exact_lo": ex["lo"], "exact_hi": ex["hi"]}

idx = list(df.index[exp_q])
l2o = []
for i, j in itertools.combinations(idx, 2):
    d = df.copy()
    d.loc[[i, j], "e_primary"] = 0
    c = h1.cox(d, "exp050", "t_primary", "e_primary")
    l2o.append((c["HR"], c["lo"], h1.verdict(c["HR"], c["lo"], c["hi"])))
res["leave_two_out"] = {"n": len(l2o), "verdicts": dict(Counter(v for *_, v in l2o)),
                        "HR_min": min(x[0] for x in l2o), "HR_max": max(x[0] for x in l2o),
                        "lo_min": min(x[1] for x in l2o), "lo_max": max(x[1] for x in l2o)}
l1o = []
for i in idx:
    d = df.copy(); d.loc[[i], "e_primary"] = 0
    c = h1.cox(d, "exp050", "t_primary", "e_primary")
    l1o.append((c["HR"], c["lo"], h1.verdict(c["HR"], c["lo"], c["hi"])))
res["leave_one_out"] = {"n": len(l1o), "verdicts": dict(Counter(v for *_, v in l1o)),
                        "HR_min": min(x[0] for x in l1o), "HR_max": max(x[0] for x in l1o),
                        "lo_min": min(x[1] for x in l1o), "lo_max": max(x[1] for x in l1o)}

# design-weighted precision of the flag (finding 4): band precisions from validation.json, weighted by the number
# of flagged pairs (author rule applied) in each containment band; stratified-sample standard error.
import math  # noqa: E402
val = json.loads((RUN / "results" / "tables" / "validation.json").read_text())["by_bin_final"]
pairs = [p for p in csv.DictReader(open(RUN / "data" / "pairs.tsv"), delimiter="\t") if p["share_author"] == "0"]
cmax = [max(float(p["c_a_in_b"]), float(p["c_b_in_a"])) for p in pairs]
bands = {"0.50-0.70": (0.50, 0.70), "0.70-0.90": (0.70, 0.90), "0.90-1.00": (0.90, 1.0001)}
N = {k: sum(lo <= c < hi for c in cmax) for k, (lo, hi) in bands.items()}
Nt = sum(N.values())
w = sum(N[k] * val[k]["precision"] for k in bands) / Nt
se = math.sqrt(sum((N[k] / Nt) ** 2 * val[k]["precision"] * (1 - val[k]["precision"]) / val[k]["n"] for k in bands))
res["weighted_precision"] = {"N_by_band": N, "N_flagged": Nt, "band_precision": {k: val[k]["precision"] for k in bands},
                             "weighted": w, "ci95_normal": [w - 1.96 * se, w + 1.96 * se], "sample_share": 98 / 150}
(RUN / "results" / "tables" / "d12_reclassify.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
