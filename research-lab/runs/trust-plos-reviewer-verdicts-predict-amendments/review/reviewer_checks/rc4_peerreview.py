"""Reviewer check 4: how many cohort retraction/EoC notices cite peer-review integrity, against the S9 keyword flag;
and exposure among them. usage: python3 -I rc4_peerreview.py RUN_DIR"""
import csv, json, sys, re
from collections import Counter
RUN = sys.argv[1]
nd = {}
for l in open(RUN + "/data/notices.jsonl"):
    n = json.loads(l); nd[n["notice_doi"]] = n
A = {r["doi"]: r for r in csv.DictReader(open(RUN + "/data/analysis.csv"))}
ev = [e for e in csv.DictReader(open(RUN + "/data/events.csv")) if e["kind"] in ("retraction", "eoc")]
ctx = Counter(); rows = []
PR = re.compile(r"peer[- ]review", re.I)
for e in ev:
    b = nd.get(e["notice"], {}).get("body", "")
    hits = [re.sub(r"\s+", " ", b[max(0, m.start() - 45):m.end() + 25]).lower() for m in PR.finditer(b)]
    pr = bool(hits)
    for h in hits[:1]: ctx[re.sub(r"[^a-z ]", "", h)[20:75]] += 1
    rows.append((e["doi"], e["kind"], e["mill"], pr, A[e["doi"]]["exposure"]))
for k, v in ctx.most_common(14): print(v, "|", k)
print("kind x mill-flag x mentions-peer-review:", sorted(Counter((k, m, p) for _, k, m, p, _ in rows).items()))
# first S1 event per article
first = {}
for e in sorted(ev, key=lambda e: e["date"]):
    first.setdefault(e["doi"], e)
t = Counter()
for d, e in first.items():
    b = nd.get(e["notice"], {}).get("body", "")
    t[(bool(PR.search(b)), A[d]["exposure"])] += 1
print("first retraction/EoC per article: (mentions peer review, exposed) ->", sorted(t.items()))
n1 = sum(1 for r in A.values() if r["exposure"] == "1"); n0 = len(A) - n1
for pr in (True, False):
    a, b = t[(pr, "1")], t[(pr, "0")]
    print(f"  peer-review-mention={pr}: exposed {a}/{n1} = {a/n1*1e3:.2f} per 1000; unexposed {b}/{n0} = {b/n0*1e3:.2f} per 1000; crude RR {(a/n1)/(b/n0):.2f}")
json.dump({d: bool(PR.search(nd.get(e["notice"], {}).get("body", ""))) for d, e in first.items()}, open(sys.argv[2], "w"))
