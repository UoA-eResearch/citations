"""Reviewer spot-check of G7 labels: for 10 random sampled flagged pairs and for every flagged pair labelled C,
profile the shared 5-grams on the FULL cleaned texts (share of shared grams with corpus df > 50, i.e. template-like;
position of the shared run relative to the 600-word excerpt). Aggregates to stdout and reviewer_checks/; snippets of
shared text only to data/review_notes/ (git-ignored)."""
import csv, gzip, json, random, sys, hashlib
from pathlib import Path
import numpy as np
RUN = Path(sys.argv[1]); D = RUN / "data"
sys.path.insert(0, str(RUN / "code")); import clean as C
meta = list(csv.DictReader(open(D / "clean_meta.tsv"), delimiter="\t"))
S = {x["pair"]: x for x in csv.DictReader(open(D / "validation/sample.tsv"), delimiter="\t")}
L1 = json.load(open(D / "validation/labels_L1_bypair.json")); L2 = json.load(open(D / "validation/labels_L2_bypair.json"))
ADJ = json.load(open(D / "validation/labels_adjudicated_bypair.json"))
final = {p: (ADJ[p]["label"] if p in ADJ else L1[p]["label"]) for p in S}
flagged = [p for p in S if S[p]["bin"] != "0.30-0.50"]
rng = random.Random(8)
spot = rng.sample(flagged, 10)
cpairs = [p for p in flagged if final[p] == "C"]
need = {meta[int(S[p][s])]["report_id"] for p in spot + cpairs for s in ("a", "b")}
B = C.load_boiler(); txt = {}
for c in ("plos", "f1000", "elife"):
    for line in gzip.open(D / f"reports_{c}.jsonl.gz", "rt"):
        r = json.loads(line)
        if r["report_id"] in need and r["report_id"] not in txt:
            txt[r["report_id"]] = C.clean(r["text"], B)[0].split()
z = np.load(D / "clean.npz"); uh, dfc = np.unique(z["hashes"], return_counts=True)
def df_of(g):
    h = int.from_bytes(hashlib.blake2b(g.encode(), digest_size=8, key=b"0").digest(), "little")
    k = np.searchsorted(uh, np.uint64(h)); return int(dfc[k]) if k < len(uh) and uh[k] == h else 0
def prof(p):
    wa, wb = txt[meta[int(S[p]["a"])]["report_id"]], txt[meta[int(S[p]["b"])]["report_id"]]
    ga = {" ".join(wa[i:i + 5]): i for i in range(len(wa) - 4)}
    gb = {" ".join(wb[i:i + 5]): i for i in range(len(wb) - 4)}
    sh = set(ga) & set(gb)
    dfs = [df_of(g) for g in sh]
    lowdf = [g for g, d in zip(sh, dfs) if d <= 50]
    in_ex = sum(1 for g in lowdf if ga[g] < 596 and gb[g] < 596)
    snip = " ".join(sorted(lowdf, key=lambda g: ga[g])[:12])
    return dict(pair=p, bin=S[p]["bin"], label=final[p], L1=L1[p]["label"], L2=L2[p]["label"], words=(len(wa), len(wb)),
                shared=len(sh), shared_lowdf=len(lowdf), lowdf_both_in_excerpt=in_ex), snip
agg, notes = [], {}
for kind, ps in (("spot", spot), ("C", cpairs)):
    for p in ps:
        a, snip = prof(p); a["kind"] = kind; agg.append(a); notes[p] = snip
        print({k: a[k] for k in ("kind", "pair", "bin", "label", "words", "shared", "shared_lowdf", "lowdf_both_in_excerpt")})
json.dump(agg, open(RUN / "review/reviewer_checks/label_spotcheck.json", "w"), indent=1)
json.dump(notes, open(D / "review_notes/label_spotcheck_snippets.json", "w"), indent=1)
