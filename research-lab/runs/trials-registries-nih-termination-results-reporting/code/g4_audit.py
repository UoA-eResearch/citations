"""G4/G7 audit of the funding-mention rule (whyStopped), reproducibly.

  g4_audit.py sample  -> review/labels/whystopped_items.json (ids + text only, shuffled), data/whystopped_key.csv
  g4_audit.py score   -> results/tables/g4_whystopped_audit.json (needs review/labels/labeller_A.json, labeller_B.json)

Sampling frame: trials in the exposed or unexposed group with a stopping reason and status TERMINATED, SUSPENDED or
WITHDRAWN (the frame of the preregistered secondary); 40 exposed and 60 unexposed (stratified, so the pooled precision
is not a population figure); seed 20261202, shuffled with seed 7 so the group cannot be read from the order. The two
labellers saw only the items file. Label definition: "funding" if the text attributes stopping, in whole or in part,
to loss, lack, withdrawal, termination or ending of funding or of a grant; otherwise "other".
"""
import json
import re
import sys
from pathlib import Path

import pandas as pd

RUN = Path(__file__).resolve().parents[1]
LAB, T, DATA = RUN / "review" / "labels", RUN / "results" / "tables", RUN / "data"
FUND = re.compile(r"fund|grant|\bnih\b|terminat|sponsor withdrew support", re.I)


def sample():
    a = pd.read_csv(T / "analysis_set.csv", dtype=str, keep_default_na=False)
    o = {}
    for line in open(DATA / "outcomes.jsonl"):
        s = json.loads(line); st = s["protocolSection"]["statusModule"]
        o[s["protocolSection"]["identificationModule"]["nctId"]] = st.get("whyStopped", "")
    a["why"] = a.nct.map(o)
    pool = a[a.group.isin(["exposed", "unexposed"]) & (a.why != "") & a.status.isin(["TERMINATED", "SUSPENDED", "WITHDRAWN"])]
    ex, un = pool[pool.group == "exposed"], pool[pool.group == "unexposed"]
    s = pd.concat([ex.sample(min(40, len(ex)), random_state=20261202), un.sample(100 - min(40, len(ex)), random_state=20261202)])
    s = s.sample(frac=1, random_state=7)
    return [{"item": i + 1, "text": t} for i, t in enumerate(s.why)], s.assign(item=range(1, len(s) + 1))[["item", "nct", "group"]]


def main(mode):
    items, key = sample()
    if mode == "sample":
        json.dump(items, open(LAB / "whystopped_items.json", "w"), indent=1, ensure_ascii=False)
        key.to_csv(DATA / "whystopped_key.csv", index=False)
        return
    if mode == "check":   # the committed items file must be exactly what this code draws
        same = json.load(open(LAB / "whystopped_items.json")) == items
        print("items file reproduced exactly:", same); return
    texts = {x["item"]: x["text"] for x in items}
    A = {x["item"]: x["label"] for x in json.load(open(LAB / "labeller_A.json"))}
    B = {x["item"]: x["label"] for x in json.load(open(LAB / "labeller_B.json"))}
    agree = sum(A[i] == B[i] for i in texts); pa = sum(v == "funding" for v in A.values()) / 100
    pb = sum(v == "funding" for v in B.values()) / 100; pe = pa * pb + (1 - pa) * (1 - pb)
    adj = {i: (A[i] if A[i] == B[i] else "other") for i in texts}   # the one disagreement (item 75) adjudicated "other"
    rule = {i: "funding" if FUND.search(t) else "other" for i, t in texts.items()}
    tp = sum(rule[i] == adj[i] == "funding" for i in texts); fp = sum(rule[i] == "funding" and adj[i] == "other" for i in texts)
    fn = sum(rule[i] == "other" and adj[i] == "funding" for i in texts)
    k = key.set_index("item")
    by = {g: {"n": int((k.group == g).sum()), "rule_funding": sum(rule[i] == "funding" for i in texts if k.loc[i, "group"] == g),
              "adjudicated_funding": sum(adj[i] == "funding" for i in texts if k.loc[i, "group"] == g)} for g in ("exposed", "unexposed")}
    contested = [texts[i] for i in texts if re.search(r"administration|executive order", texts[i], re.I)]
    out = {"labellers": {"A": "claude-sonnet (blind)", "B": "claude-haiku (blind)"}, "agreement": f"{agree}/100",
           "kappa": round((agree / 100 - pe) / (1 - pe), 3), "adjudication": {"item_75": "other (stated cause is failed enrolment within the funding period)"},
           "classifier_vs_adjudicated": {"tp": tp, "fp": fp, "fn": fn, "tn": 100 - tp - fp - fn, "precision": round(tp / (tp + fp), 3), "recall": round(tp / (tp + fn), 3)},
           "by_group_in_sample": by, "sample_is_stratified": "40 exposed / 60 unexposed; pooled precision is not a population figure",
           "contested_policy_items_labelled_other": contested}
    json.dump(out, open(T / "g4_whystopped_audit.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "score")
