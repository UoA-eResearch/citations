"""G2 completeness: printed rows against final rows, for every text-PDF issue (plan section 2).

  python3 -I code/row_count_check.py   -> results/tables/row_count_check.json; lists issues to view

Two-source agreement cannot see a row that both readings miss. For each cross-checked PDF issue this counts the
probability triples (a:b:c, not "e.g." examples) printed inside the rainfall table's box (code/table_crop.py), or
for the 2016-2022 column tables the distinct text rows that start with a number, and
compares the count with the issue's rows in data/outlooks_final.csv plus rows excluded there (e.g. sums outside
95-105). A mismatch is viewed with table_crop.py and settled in code/adjudication_decisions.py.
"""
import collections
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from table_crop import table_box  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
DATA = RUN / "data"
TRIPLE = re.compile(r"(?<![\d:])(\d{1,2})\s*:\s*(\d{1,2})\s*:\s*(\d{1,2})(?![\d:])")


def printed(issue):
    lines, bx = table_box(issue)
    if bx is None:
        return None
    xl, y0, x1, y1 = bx
    inside = [ln for ln in lines if y0 < ln[1] < y1 and ln[2] > xl and ln[0] < x1 - 25]  # rows start left of the edge
    n = 0
    for lx0, ly0, lx1, ly1, text in inside:
        if lx0 > xl + 0.6 * (x1 - xl):  # a line starting in the confidence column runs into the SST table
            continue
        for m in TRIPLE.finditer(text):
            if "e.g" in text[max(0, m.start() - 8):m.start()]:
                continue
            n += 1
    if n:
        return n
    # Column tables (2016-2022): probabilities in separate columns; count the distinct text rows (y positions, 3 pt
    # bins) right of the name column that start with an integer.
    ys = sorted({round(ln[1] / 3) for ln in inside if ln[1] > y0 + 20 and ln[0] > xl + 60
                 and re.match(r"\d{1,3}(\s|$)", ln[4].strip())})
    rows = [y for k, y in enumerate(ys) if k == 0 or y - ys[k - 1] > 1]  # merge neighbouring bins
    return len(rows)


def main():
    q = [r for r in csv.DictReader(open(DATA / "image_tables.csv")) if r["role"] == "crosscheck"]
    final = collections.Counter(r["issue"] for r in csv.DictReader(open(DATA / "outlooks_final.csv")))
    excl = collections.Counter()
    ef = DATA / "outlooks_excluded.csv"
    if ef.exists():
        excl = collections.Counter(r["issue"] for r in csv.DictReader(open(ef)))
    res, view = {}, []
    for r in q:
        i = str(int(r["issue"]))
        p = printed(int(i))
        got = final[i] + excl[i]
        res[i] = dict(printed=p, final=final[i], excluded=excl[i])
        if p is None or p != got:
            view.append((i, p, got))
    out = RUN / "results" / "tables" / "row_count_check.json"
    out.write_text(json.dumps(dict(issues=len(q), mismatches=len(view), per_issue=res), indent=1) + "\n")
    print("issues", len(q), "mismatches", len(view))
    for v in view:
        print("  view: issue %s printed %s final+excluded %s" % v)


if __name__ == "__main__":
    main()
