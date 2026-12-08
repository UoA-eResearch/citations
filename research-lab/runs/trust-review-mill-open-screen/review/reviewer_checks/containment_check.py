"""Reviewer re-implementation of containment for sampled candidate pairs, on word 5-gram strings (no hashing),
from texts cleaned with the study's clean() (cleaning itself is spot-checked separately). Also profiles the pairs
behind the exposed qualifying events. Aggregates printed; shared passages go to data/review_notes/ (git-ignored).

  venv/bin/python -I review/reviewer_checks/containment_check.py RUN_DIR
"""
import csv, gzip, json, random, sys, hashlib
from pathlib import Path
import numpy as np
RUN = Path(sys.argv[1]); D = RUN / "data"
sys.path.insert(0, str(RUN / "code"))
import clean as C   # study's cleaning only

meta = list(csv.DictReader(open(D / "clean_meta.tsv"), delimiter="\t"))
pairs = list(csv.DictReader(open(D / "pairs.tsv"), delimiter="\t"))
for p in pairs:
    p["a"], p["b"] = int(p["a"]), int(p["b"])
    p["mx"] = max(float(p["c_a_in_b"]), float(p["c_b_in_a"]))
rng = random.Random(20261208)
flag = [p for p in pairs if p["mx"] >= 0.5 and p["share_author"] == "0"]
unfl = [p for p in pairs if p["mx"] < 0.5 and p["share_author"] == "0"]
samp = [("flagged", p) for p in rng.sample(flag, 10)] + [("unflagged", p) for p in rng.sample(unfl, 10)]
# pairs behind the exposed qualifying events
rows = json.load(open(D / "review_notes/outcome_rederive.json"))
evd = {r["doi"] for r in rows if r["qualifies"] and r["exp050"]}
for p in flag:
    aa, ab = meta[p["a"]]["article_id"].lower(), meta[p["b"]]["article_id"].lower()
    if (aa in evd and float(p["c_a_in_b"]) >= 0.5) or (ab in evd and float(p["c_b_in_a"]) >= 0.5):
        samp.append(("event", p))
need = {meta[p["a"]]["report_id"] for _, p in samp} | {meta[p["b"]]["report_id"] for _, p in samp}
B = C.load_boiler()
txt = {}
for c in ("plos", "f1000", "elife"):
    for line in gzip.open(D / f"reports_{c}.jsonl.gz", "rt"):
        r = json.loads(line)
        if r["report_id"] in need and r["report_id"] not in txt:
            txt[r["report_id"]] = C.clean(r["text"], B)[0].split()
def grams(w): return {" ".join(w[i:i + 5]) for i in range(len(w) - 4)}
z = np.load(D / "clean.npz"); allh = z["hashes"]
uh, dfc = np.unique(allh, return_counts=True)
def df_of(g):
    h = int.from_bytes(hashlib.blake2b(g.encode(), digest_size=8, key=b"0").digest(), "little")
    k = np.searchsorted(uh, np.uint64(h)); return int(dfc[k]) if k < len(uh) and uh[k] == h else 0
out, notes = [], []
for kind, p in samp:
    ra, rb = meta[p["a"]]["report_id"], meta[p["b"]]["report_id"]
    ga, gb = grams(txt[ra]), grams(txt[rb]); inter = ga & gb
    cab, cba = len(inter) / len(ga), len(inter) / len(gb)
    dfs = [df_of(g) for g in inter] if kind == "event" else []
    out.append(dict(kind=kind, study_cab=float(p["c_a_in_b"]), study_cba=float(p["c_b_in_a"]), own_cab=round(cab, 4),
                    own_cba=round(cba, 4), words_a=len(txt[ra]), words_b=len(txt[rb]),
                    shared=len(inter), shared_df_gt50=sum(d > 50 for d in dfs) if dfs else None,
                    corpora=meta[p["a"]]["corpus"] + "-" + meta[p["b"]]["corpus"]))
    if kind == "event":
        notes.append(dict(a=ra, b=rb, shared=sorted(inter)[:400], text_a=" ".join(txt[ra])[:3000], text_b=" ".join(txt[rb])[:3000]))
mx = max(max(abs(o["own_cab"] - o["study_cab"]), abs(o["own_cba"] - o["study_cba"])) for o in out)
print("pairs checked", len(out), "by kind", {k: sum(o["kind"] == k for o in out) for k in ("flagged", "unflagged", "event")})
print("max |own - study| containment:", round(mx, 4))
for o in out:
    if o["kind"] == "event": print({k: o[k] for k in ("own_cab", "own_cba", "words_a", "words_b", "shared", "shared_df_gt50", "corpora")})
json.dump(out, open(RUN / "review/reviewer_checks/containment_check.json", "w"), indent=1)
json.dump(notes, open(D / "review_notes/event_pairs_text.json", "w"), indent=1)
