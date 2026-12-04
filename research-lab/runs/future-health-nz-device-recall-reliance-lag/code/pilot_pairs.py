"""Pilot (NZ actions 2012-07-01..2015-12-31 only): candidate pairs with features, for tuning. Writes no dates and no lag.

  venv/bin/python -I code/pilot_pairs.py   -> data/pilot/pairs.jsonl, data/pilot/unblocked_firms.tsv, data/pilot/tfidf.pkl
"""
import json
import pickle
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

sys.path.insert(0, str(Path(__file__).resolve().parent))
import match as M  # noqa: E402

OUT = M.DATA / "pilot"
OUT.mkdir(parents=True, exist_ok=True)
nz_all = M.load("nz")
nz = [a for a in nz_all if "2012-07-01" <= a["date"] <= "2015-12-31"]
tga, fda = M.load("tga"), M.load("fda")
nzv = [M.nz_view(a) for a in nz]
tv = [M.os_view(a, "tga") for a in tga]
fv = [M.os_view(a, "fda") for a in fda]
pairs = list(M.block(list(zip(nz, nzv)), [("tga", tga, tv), ("fda", fda, fv)]))
# TF-IDF vocabulary from pilot texts only: pilot NZ issues and the reasons of overseas actions in pilot candidate pairs
os_used = {(s, j) for _, s, j in pairs}
texts = [v["issue"] for v in nzv] + [(tv if s == "tga" else fv)[j]["reason"] for s, j in sorted(os_used)]
vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, stop_words="english").fit(texts)
pickle.dump(vec, open(OUT / "tfidf.pkl", "wb"))


NZM = vec.transform([v["issue"] or "" for v in nzv])
OSM = {"tga": vec.transform([v["reason"] or "" for v in tv]), "fda": vec.transform([v["reason"] or "" for v in fv])}

rows = []
for i, s, j in pairs:
    o = (tv if s == "tga" else fv)[j]
    t = float(NZM[i].multiply(OSM[s][j]).sum())
    f = M.features(nzv[i], o, lambda a, b, t=t: t)
    rows.append(dict(nz=nz[i]["id"], src=s, os=(tga if s == "tga" else fda)[j]["id"], **f))
with open(OUT / "pairs.jsonl", "w") as fh:
    for r in rows:
        fh.write(json.dumps(r) + "\n")
blocked = Counter(r["nz"] for r in rows)
unblocked = Counter()
for a, v in zip(nz, nzv):
    if a["id"] not in blocked:
        for p in a["products"]:
            unblocked[(p.get("manufacturer", ""), M.firm_core(p.get("manufacturer", "")), p.get("org", ""), M.firm_core(p.get("org", "")))] += 1
with open(OUT / "unblocked_firms.tsv", "w") as fh:
    for k, n in unblocked.most_common():
        fh.write("\t".join(map(str, (n,) + k)) + "\n")
P = np.array([r["P"] for r in rows]); I = np.array([r["I"] for r in rows]); T = np.array([r["T"] for r in rows])
print(json.dumps(dict(pilot_nz=len(nz), pairs=len(rows), nz_with_candidates=len(blocked), by_src=dict(Counter(r["src"] for r in rows)),
                      P_ge_85=int((P >= 85).sum()), I_ge_1=int((I >= 1).sum()), T_ge_03=int((T >= 0.3).sum()),
                      I1_P50=int(((I >= 1) & (P >= 50)).sum()), pairs_per_nz_median=float(np.median(list(blocked.values()))) if blocked else 0)))
