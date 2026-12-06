"""Near-duplicate detection (plan section 2, steps 4-8). Reads no notice and no outcome.

  python3 -I code/detect.py [--pilot] [--cap 500]
      -> data/pairs[_pilot].tsv        every verified candidate pair with C(a|b) >= 0.30 (both directions)
         data/exposure[_pilot].tsv     article-level exposure at 0.40 / 0.50 / 0.60, S5 variant, component id
         results/tables/detect[_pilot].json   counts (no DOI)

Candidates: pairs of reports on different articles sharing at least 3 shingles whose document frequency is <= cap.
Verification: C(a|b) = |S_a ∩ S_b| / |S_a| over all shingles. A report is flagged at threshold t if some partner b
on a different article, with no author in common, has C(a|b) >= t. Exposure (C1 articles only): at least one flagged
report. Components: connected components of the article graph whose edges are flagged pairs at 0.50 (author rule
applied).
"""
import csv
import json
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
DATA, TAB = RUN / "data", RUN / "results" / "tables"
MIN_SHARED = 3
KEEP_PAIRS = 0.30

G = {}


def load(suf):
    z = np.load(DATA / f"clean{suf}.npz")
    meta = list(csv.DictReader(open(DATA / f"clean_meta{suf}.tsv"), delimiter="\t"))
    return z["indptr"], z["hashes"], meta


def build_postings(indptr, hashes, cap):
    """CSR postings restricted to hashes with 2 <= df <= cap: (uniq hashes, post_ptr, post_rid)."""
    rid = np.repeat(np.arange(len(indptr) - 1, dtype=np.int32), np.diff(indptr))
    order = np.argsort(hashes, kind="stable")
    h, r = hashes[order], rid[order]
    uniq, start, df = np.unique(h, return_index=True, return_counts=True)
    keep = (df >= 2) & (df <= cap)
    mask = np.repeat(keep, df)
    h2, r2 = h[mask], r[mask]
    u2, s2, c2 = np.unique(h2, return_index=True, return_counts=True)
    ptr = np.zeros(len(u2) + 1, dtype=np.int64)
    ptr[1:] = np.cumsum(c2)
    return u2, ptr, r2, int(keep.sum()), int(len(uniq))


def _cands(i):
    indptr, hashes, art = G["indptr"], G["hashes"], G["art"]
    u, ptr, post = G["u"], G["ptr"], G["post"]
    s = hashes[indptr[i]:indptr[i + 1]]
    pos = np.searchsorted(u, s)
    ok = pos < len(u)
    ok[ok] = u[pos[ok]] == s[ok]
    pos = pos[ok]
    if not len(pos):
        return i, []
    parts = [post[ptr[p]:ptr[p + 1]] for p in pos]
    allr = np.concatenate(parts)
    allr = allr[art[allr] != art[i]]
    if not len(allr):
        return i, []
    cand, cnt = np.unique(allr, return_counts=True)
    cand = cand[cnt >= MIN_SHARED]
    out = []
    for j in cand:
        t = hashes[indptr[j]:indptr[j + 1]]
        inter = len(np.intersect1d(s, t, assume_unique=True))
        c_ab = inter / len(s)
        c_ba = inter / len(t)
        if max(c_ab, c_ba) >= KEEP_PAIRS:
            out.append((int(j), inter, round(c_ab, 4), round(c_ba, 4)))
    return i, out


def main():
    pilot = "--pilot" in sys.argv
    cap = int(sys.argv[sys.argv.index("--cap") + 1]) if "--cap" in sys.argv else 500
    suf = "_pilot" if pilot else ""
    indptr, hashes, meta = load(suf)
    arts = sorted({m["article_id"] for m in meta})
    aidx = {a: k for k, a in enumerate(arts)}
    art = np.array([aidx[m["article_id"]] for m in meta], dtype=np.int32)
    u, ptr, post, n_rare, n_uniq = build_postings(indptr, hashes, cap)
    G.update(indptr=indptr, hashes=hashes, art=art, u=u, ptr=ptr, post=post)
    pairs = {}
    with Pool(30) as pool:
        for i, out in pool.imap_unordered(_cands, range(len(meta)), chunksize=200):
            for j, inter, c_ab, c_ba in out:
                key = (min(i, j), max(i, j))
                pairs[key] = (inter, c_ab, c_ba) if i < j else (inter, c_ba, c_ab)
    authors = load_authors(suf)
    sig = [m["signed_hash"] for m in meta]

    def share(a, b):
        return bool(authors.get(meta[a]["article_id"], set()) & authors.get(meta[b]["article_id"], set()))

    with open(DATA / f"pairs{suf}.tsv", "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["a", "b", "shared", "c_a_in_b", "c_b_in_a", "share_author", "same_signer"])
        rows = []
        for (a, b), (inter, cab, cba) in sorted(pairs.items()):
            sa = share(a, b)
            ss = bool(sig[a]) and sig[a] == sig[b]
            rows.append((a, b, inter, cab, cba, sa, ss))
            w.writerow([a, b, inter, cab, cba, int(sa), int(ss)])
    # flags per report and exposure per article
    flag = {t: np.zeros(len(meta), bool) for t in (0.40, 0.50, 0.60)}
    flag_s5 = np.zeros(len(meta), bool)
    edges = []
    for a, b, inter, cab, cba, sa, ss in rows:
        if sa:
            continue
        for t in flag:
            if cab >= t:
                flag[t][a] = True
            if cba >= t:
                flag[t][b] = True
        if not ss:
            if cab >= 0.50:
                flag_s5[a] = True
            if cba >= 0.50:
                flag_s5[b] = True
        if cab >= 0.50 or cba >= 0.50:
            edges.append((art[a], art[b]))
    comp = components(len(arts), edges)
    with open(DATA / f"exposure{suf}.tsv", "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["article_id", "corpus", "n_reports", "exp040", "exp050", "exp060", "exp050_s5", "component",
                    "component_size", "cite_requests_flagged"])
        per = defaultdict(list)
        for i, m in enumerate(meta):
            per[art[i]].append(i)
        size = defaultdict(int)
        for c in comp:
            size[c] += 1
        for k, a in enumerate(arts):
            idx = per[k]
            w.writerow([a, meta[idx[0]]["corpus"], len(idx), int(flag[0.40][idx].any()), int(flag[0.50][idx].any()),
                        int(flag[0.60][idx].any()), int(flag_s5[idx].any()), comp[k], size[comp[k]],
                        sum(int(meta[i]["cite_requests"]) for i in idx if flag[0.50][i])])
    corp = np.array([m["corpus"] for m in meta])
    summary = {"reports": len(meta), "articles": len(arts), "cap": cap, "unique_shingles": n_uniq,
               "shingles_2_to_cap": n_rare, "verified_pairs_c030": len(rows),
               "pairs_author_shared": sum(r[5] for r in rows),
               "flagged_reports": {str(t): {c: int((flag[t] & (corp == c)).sum()) for c in sorted(set(corp))}
                                   for t in flag},
               "components_gt1": sum(1 for c, s in size.items() if s > 1)}
    (TAB / f"detect{suf}.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary))


def load_authors(suf):
    out = {}
    for c in ("plos", "f1000", "elife"):
        f = DATA / (f"articles_{c}_pilot.tsv" if (suf and c == "plos") else f"articles_{c}.tsv")
        if not f.exists():
            continue
        for r in csv.DictReader(open(f), delimiter="\t"):
            out[r["article_id"]] = set(filter(None, r["authors"].split(";")))
    return out


def components(n, edges):
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b in edges:
        ra, rb = find(int(a)), find(int(b))
        if ra != rb:
            parent[ra] = rb
    return [find(i) for i in range(n)]


if __name__ == "__main__":
    main()
