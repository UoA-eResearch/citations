"""G3: re-derive three repositories' rows and the H1 share from the raw files, with code independent of analyse.py
(no shared functions; written after the results).

  python3 -I code/hand_traces.py   -> results/tables/hand_traces.json (counts and labels only, no dataset identifiers)
"""
import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
D, T = RUN / "data", RUN / "results" / "tables"
client_repo = {}
for l in open(D / "repos.jsonl"):
    r = json.loads(l)
    for c in r["clients"]:
        client_repo[c] = r["key"]
label = {}
for f in (D / "focus").glob("*.json"):
    j = json.loads(f.read_text())
    label[j["dataset"]] = j["class"]
per = defaultdict(Counter)
n_ds = 0
for l in open(D / "datasets.jsonl"):
    d = json.loads(l)
    n_ds += 1
    per[client_repo.get(d["client"], "?")][label.get(d["dataset"], "missing")] += 1
state = {r["key"]: r["state"] for r in csv.DictReader(open(T / "repo_fetch_state.tsv"), delimiter="\t")}
pol = {r["key"]: r["class"] for r in csv.DictReader(open(T / "policy_labels.tsv"), delimiter="\t")}
tsv = {r["key"]: r for r in csv.DictReader(open(T / "repositories.tsv"), delimiter="\t")}


def status(k):
    s = state.get(k)
    if s == "fetch_failed" or (s == "classified" and pol.get(k) in (None, "")):
        return "missing"
    return "commitment" if s == "classified" and pol.get(k) == "commitment" else "not commitment"


with_focus = sorted(k for k, c in per.items() if c["focus"] > 0 and status(k) != "missing")
rng = random.Random(20261208)
picks = rng.sample(with_focus, 3)
commit_with_focus = [k for k in with_focus if status(k) == "commitment"]
picks.append(rng.choice(commit_with_focus))  # one commitment repository, so that path is traced too
traces = []
for k in picks:
    c, t = per[k], tsv[k]
    traces.append(dict(key=k, focus=c["focus"], variable_only=c["variable_only"], not_=c["not"],
                       fetch_state=state.get(k), policy_class=pol.get(k, ""), status=status(k),
                       tsv=dict(focus=int(t["focus"]), variable_only=int(t["variable_only"]), not_=int(t["not"]),
                                fetch_state=t["fetch_state"], policy_class=t["policy_class"]),
                       match=(c["focus"], c["variable_only"], c["not"]) == (int(t["focus"]), int(t["variable_only"]), int(t["not"]))
                       and t["fetch_state"] == state.get(k) and t["policy_class"] == pol.get(k, "")))
num = sum(per[k]["focus"] for k in per if status(k) == "commitment")
den = sum(per[k]["focus"] for k in per if status(k) != "missing")
miss = sum(per[k]["focus"] for k in per if status(k) == "missing")
a = json.loads((T / "analysis.json").read_text())["H1"]
out = dict(seed=20261208, traces=traces,
           h1=dict(numerator=num, denominator=den, share=num / den, missing=miss, missing_share=miss / (den + miss),
                   analyse=dict(n_in_commitment=a["n_in_commitment"], n_datasets=a["n_datasets"], share=a["share"],
                                missing_datasets=a["missing_datasets"]),
                   match=(num, den, miss) == (a["n_in_commitment"], a["n_datasets"], a["missing_datasets"])),
           invariants=dict(datasets=n_ds, labelled=sum(sum(c.values()) for c in per.values()),
                           unlabelled=sum(c["missing"] for c in per.values()), unmapped_client=sum(per["?"].values()),
                           labels_add_up=sum(sum(c.values()) for c in per.values()) == n_ds,
                           repos_in_tsv=len(tsv), focus_total=sum(c["focus"] for c in per.values())))
(T / "hand_traces.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
