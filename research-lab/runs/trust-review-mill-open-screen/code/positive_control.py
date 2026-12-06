"""S7 positive control (plan section 4). Reads no outcome.

  venv/bin/python -I code/positive_control.py   -> results/tables/positive_control.json (counts only)

Source: the open data of Oviedo-Garcia, Aquarius & Bishop (2026), OSF project k5acw, Supplement 1.csv (one row per
review in their target set, with the reviewed article's DOI and publisher), downloaded 2026-12-07 to
data/literature/osf_k5acw/. Only the DOI and publisher columns are read; no reviewer name is read or written.
Output: reviewed articles by publisher, how many fall in C1-C3, and how many of those are exposed at 0.40/0.50/0.60.
"""
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
SRC = RUN / "data" / "literature" / "osf_k5acw" / "Supplement_1.csv"


def main():
    rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig")))
    dois = {}
    for r in rows:
        d = (r.get("REVIEWED ARTICLE DOI") or "").strip().lower()
        if d.startswith("10.12688/"):
            d = re.sub(r"\.v?\d+$", "", d)   # F1000 version DOIs -> article DOI, as in extract.py (D11)
        if d:
            dois[d] = (r.get("REVIEWED ARTICLE PUBLISHER") or "").strip() or "unknown"
    exp = {r["article_id"].lower(): r for r in csv.DictReader(open(RUN / "data" / "exposure.tsv"), delimiter="\t")}
    inside = [d for d in dois if d in exp]
    res = {
        "source_sha256": hashlib.sha256(SRC.read_bytes()).hexdigest(),
        "review_rows": len(rows),
        "reviewed_articles": len(dois),
        "by_publisher": dict(Counter(dois.values()).most_common()),
        "in_C1_C3": len(inside),
        "in_C1_C3_by_corpus": dict(Counter(exp[d]["corpus"] for d in inside)),
        "exposed": {t: sum(exp[d][f"exp{t}"] == "1" for d in inside) for t in ("040", "050", "060")},
        "exposed_050_by_corpus": dict(Counter(exp[d]["corpus"] for d in inside if exp[d]["exp050"] == "1")),
        "base_rate_050_by_corpus": {c: round(sum(r["exp050"] == "1" for r in exp.values() if r["corpus"] == c)
                                             / sum(1 for r in exp.values() if r["corpus"] == c), 4)
                                    for c in ("plos", "f1000", "elife")},
        "note": "Positive control only if the target set overlaps C1-C3; otherwise reported as not possible (plan S7).",
    }
    (RUN / "results" / "tables" / "positive_control.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res))


if __name__ == "__main__":
    main()
