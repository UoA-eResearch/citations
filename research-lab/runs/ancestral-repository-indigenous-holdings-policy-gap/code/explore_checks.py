"""Exploratory checks after the results (D6; no verdict depends on them).

  python3 -I code/explore_checks.py   -> results/tables/explore_checks.json (counts only, no dataset identifiers)

E1. H1 and H2 with the adjudicated validation labels in place of the policy classifier's, for the 40 validated
    repositories (every predicted commitment was validated).
E2. Concentration: the share of focus datasets held by the largest repository, and how many of its focus records
    mention photographs or images in their title or description (a rough check of what kind of "dataset" they are).
"""
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyse as A  # noqa: E402  (helpers only; main() is not run)

ds = [json.loads(l) for l in open(A.DATA / "datasets.jsonl")]
focus = {r["dataset"]: r["class"] for r in A.tsv(A.TAB / "focus_labels.tsv")}
repos = [json.loads(l) for l in open(A.DATA / "repos.jsonl")]
c2k = {c: r["key"] for r in repos for c in r["clients"]}
name = {r["key"]: r["name"] for r in repos}
state = {r["key"]: r["state"] for r in A.tsv(A.TAB / "repo_fetch_state.tsv")}
pol = {r["key"]: r["class"] for r in A.tsv(A.TAB / "policy_labels.tsv")}
val = json.loads((A.TAB / "validation.json").read_text())["policy"]["final_labels"]
pol_v = dict(pol, **val)
F = []
for d in ds:
    if focus.get(d["dataset"]) == "focus":
        d["key"] = c2k.get(d["client"], f"client:{d['client']}")
        d["sig"] = A.signals(d)
        F.append(d)


def status(k, labels):
    st = state.get(k, "fetch_failed")
    if st == "fetch_failed":
        return "missing"
    if st == "no_policy_found":
        return "not"
    c = labels.get(k, "")
    return "missing" if not c else ("commit" if c == "commitment" else "not")


def h1(labels):
    per = defaultdict(lambda: [0, 0])
    for d in F:
        s = status(d["key"], labels)
        if s == "missing":
            continue
        per[d["key"]][1] += 1
        per[d["key"]][0] += s == "commit"
    units = [tuple(v) for v in per.values()]
    pt, bs = A.share_boot(units, random.Random(A.SEED))
    return dict(share=pt, ci95=A.pct(bs, 0.025, 0.975), n_in_commitment=sum(u[0] for u in units),
                n_datasets=sum(u[1] for u in units), n_commitment_repositories=sum(1 for u in units if u[0]),
                commitment_repositories=sorted(name.get(k, k) for k, v in per.items() if v[0]))


def h2(labels):
    grp = {"commit": defaultdict(lambda: [0, 0]), "not": defaultdict(lambda: [0, 0])}
    for d in F:
        s = status(d["key"], labels)
        if s == "missing":
            continue
        g = grp[s][d["key"]]
        g[1] += 1
        g[0] += int(d["sig"]["any"])
    uc, un = [tuple(v) for v in grp["commit"].values()], [tuple(v) for v in grp["not"].values()]
    pc, bc = A.share_boot(uc, random.Random(A.SEED))
    pn, bn = A.share_boot(un, random.Random(A.SEED + 1))
    diff = [100 * (a - b) for a, b in zip(bc, bn)]
    return dict(share_commit=pc, share_not=pn, diff_pp=100 * (pc - pn), ci90=A.pct(diff, 0.05, 0.95),
                n_commit_repos=len(uc), n_commit_datasets=sum(u[1] for u in uc),
                rule_note="fewer than 5 commitment repositories -> Inconclusive (plan section 1)" if len(uc) < 5 else "")


changed = sorted(k for k in val if val[k] != pol.get(k))
out = {"E1_validated_policy_labels": dict(
    relabelled=[dict(repository=name.get(k, k), classifier=pol.get(k), validated=val[k]) for k in changed],
    H1=h1(pol_v), H2=h2(pol_v), H1_classifier=h1(pol), H2_classifier=h2(pol))}
cnt = Counter(d["key"] for d in F)
top, n_top = cnt.most_common(1)[0]
img = re.compile(r"photograph|\bphoto|\bimage|negative|lantern slide|postcard|print\b", re.I)
recs = [d for d in F if d["key"] == top]
out["E2_concentration"] = dict(repository=name.get(top, top), focus_datasets=n_top, share_of_focus=n_top / len(F),
                              share_of_h1_denominator=n_top / json.loads((A.TAB / "analysis.json").read_text())["H1"]["n_datasets"],
                              with_image_words=sum(bool(img.search(f"{d.get('title') or ''} {d.get('description') or ''}")) for d in recs),
                              years=dict(sorted(Counter(d.get("year") for d in recs).most_common(5))))
V = A.DATA / "validation" / "focus"
samp = {r["id"]: r for r in A.tsv(V / "sample.tsv")}
rd = lambda f: {r["id"]: r["class"] for r in A.tsv(f)}  # noqa: E731
la, lb, adj = rd(V / "labels_A.tsv"), rd(V / "labels_B.tsv"), rd(V / "adjudicated.tsv")
fin = {i: (la[i] if la[i] == lb[i] else adj[i]) for i in samp}
key_of = {d["dataset"]: c2k.get(d["client"], f"client:{d['client']}") for d in ds}
e3 = {}
for grp, sel in (("largest repository", lambda k: k == top), ("all other repositories", lambda k: k != top)):
    ids = [i for i in samp if samp[i]["predicted"] == "focus" and sel(key_of.get(samp[i]["dataset"]))]
    e3[grp] = dict(predicted_focus=len(ids), true_focus=sum(fin[i] == "focus" for i in ids))
out["E3_precision_by_holder"] = dict(repository=name.get(top, top), **e3)
(A.TAB / "explore_checks.json").write_text(json.dumps(out, indent=1, default=str))
print(json.dumps(out, indent=1, default=str))
