"""S1 prevalence and S6 network / co-signal (plan section 4). Reads no outcome.

  venv/bin/python -I code/prevalence.py   -> results/tables/prevalence.json (aggregates only; no DOI, no name)

S1: flagged reports / reports >= 100 words, and exposed articles / articles with any such report, by corpus, venue
and year, with Wilson 95% intervals; within-corpus vs cross-corpus flagged pairs. S6: component size distribution;
citation-request co-signal among flagged vs unflagged reports; venues by flagged share.
"""
import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
DATA, TAB = RUN / "data", RUN / "results" / "tables"


def wilson(k, n, z=1.959964):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [c - h, c + h]


def share(k, n):
    return {"k": k, "n": n, "share": k / n if n else None, "ci95": wilson(k, n)}


def main():
    meta = list(csv.DictReader(open(DATA / "clean_meta.tsv"), delimiter="\t"))
    pairs = list(csv.DictReader(open(DATA / "pairs.tsv"), delimiter="\t"))
    flag = [False] * len(meta)
    within, cross = 0, 0
    for p in pairs:
        if p["share_author"] == "1":
            continue
        a, b = int(p["a"]), int(p["b"])
        hit = False
        if float(p["c_a_in_b"]) >= 0.5:
            flag[a] = hit = True
        if float(p["c_b_in_a"]) >= 0.5:
            flag[b] = hit = True
        if hit:
            if meta[a]["corpus"] == meta[b]["corpus"]:
                within += 1
            else:
                cross += 1
    year = {}
    for c in ("plos", "f1000", "elife"):
        for r in csv.DictReader(open(DATA / f"articles_{c}.tsv"), delimiter="\t"):
            year[r["article_id"]] = r["pub_date"][:4]
    rep = defaultdict(lambda: [0, 0])
    art = defaultdict(lambda: defaultdict(bool))
    for i, m in enumerate(meta):
        y = year.get(m["article_id"], "")
        for key in (("corpus", m["corpus"]), ("venue", f'{m["corpus"]}/{m["venue"]}'), ("corpus_year",
                                                                                       f'{m["corpus"]}/{y}')):
            rep[key][0] += flag[i]
            rep[key][1] += 1
            art[key][m["article_id"]] |= flag[i]
    s1 = {"reports": {f"{k[0]}:{k[1]}": share(*v) for k, v in sorted(rep.items())},
          "articles": {f"{k[0]}:{k[1]}": share(sum(d.values()), len(d)) for k, d in sorted(art.items())},
          "flagged_pairs_within_corpus": within, "flagged_pairs_cross_corpus": cross}
    ex = list(csv.DictReader(open(DATA / "exposure.tsv"), delimiter="\t"))
    sizes = Counter()
    seen = set()
    for r in ex:
        if int(r["component_size"]) > 1 and r["component"] not in seen:
            seen.add(r["component"])
            sizes[int(r["component_size"])] += 1
    cite_f = [int(m["cite_requests"]) > 0 for i, m in enumerate(meta) if flag[i]]
    cite_u = [int(m["cite_requests"]) > 0 for i, m in enumerate(meta) if not flag[i]]
    s6 = {"components_by_size": {str(k): v for k, v in sorted(sizes.items())},
          "largest_component": max(sizes) if sizes else 0,
          "cite_request_flagged": share(sum(cite_f), len(cite_f)),
          "cite_request_unflagged": share(sum(cite_u), len(cite_u)),
          "venues_by_flagged_report_share": sorted(
              [(k[1], v[0], v[1]) for k, v in rep.items() if k[0] == "venue" and v[1] >= 200],
              key=lambda t: -t[1] / t[2])[:10]}
    out = {"S1": s1, "S6": s6}
    (TAB / "prevalence.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({"flagged_reports_by_corpus": {k: v for k, v in s1["reports"].items() if k.startswith("corpus:")},
                      "S6_components": s6["components_by_size"]}, indent=1))


if __name__ == "__main__":
    main()
