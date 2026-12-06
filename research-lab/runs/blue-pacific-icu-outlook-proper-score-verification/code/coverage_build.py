"""G2 coverage for the ICU study: every stage's units and what happened to them (METHODS.md G2).

  python3 -I code/coverage_build.py   -> results/tables/coverage.json (read by research-lab/tools/coverage.py)

Counts are read from the stage outputs, never typed in.
"""
import collections
import csv
import json
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RUN.parents[1] / "tools"))
from coverage import Coverage  # noqa: E402

DATA, TAB = RUN / "data", RUN / "results" / "tables"
OUT = TAB / "coverage.json"


def main():
    if OUT.exists():
        OUT.unlink()
    man = list(csv.DictReader(open(DATA / "archive" / "MANIFEST.tsv"), delimiter="\t"))
    st = collections.Counter(r["status"] for r in man)
    c = Coverage("crawl_files", OUT)
    c.add_counts(ok=st.pop("200", 0), drops={("not found (404)" if k == "404" else "no response" if k == "0"
                                                 else f"HTTP {k}"): v for k, v in st.items()})
    c.save()

    census = json.loads((TAB / "format_census.json").read_text())["issues"]
    none_early = sum(1 for i, v in census.items() if v["format"] == "none" and int(i) < 265)
    none_late = sum(1 for i, v in census.items() if v["format"] == "none" and int(i) >= 265)
    c = Coverage("issues_with_table", OUT)
    c.add_counts(ok=sum(1 for v in census.values() if v["format"] != "none"),
                 drops={"no outlook table in issue (before 265)": none_early,
                        "map-only outlook (issue 265 on; out of scope)": none_late})
    c.save()

    log = [ln.split() for ln in open(RUN / "logs" / "passA.log") if ln.strip()]
    s = collections.Counter(x[1] for x in log)
    c = Coverage("passA_pages", OUT, allowed=("token limit -> page read by eye against the text parse (D4)",))
    c.add_counts(ok=s.pop("ok", 0), fallbacks={"token limit -> page read by eye against the text parse (D4)":
                                               s.pop("length", 0)}, drops=dict(s))
    c.save()

    final = list(csv.DictReader(open(DATA / "outlooks_final.csv")))
    excl = collections.Counter(r["reason"] for r in csv.DictReader(open(DATA / "outlooks_excluded.csv")))
    c = Coverage("forecast_rows", OUT)
    c.add_counts(ok=len(final), drops=dict(excl))
    c.save()

    for truth in ("gpcp", "cmap"):
        sr = {(r["issue"], r["group"]) for r in csv.DictReader(open(DATA / f"scored_rows_{truth}.csv"))}
        c = Coverage(f"scored_rows_{truth}", OUT)
        c.add_counts(ok=len(sr), drops={"no truth for season": sum(1 for r in final
                                                                   if (r["issue"], r["group"]) not in sr)})
        c.save()

    nf = DATA / "nmme_probs.csv"
    if nf.exists():
        rows = list(csv.DictReader(open(nf)))
        need = [r for r in final if (int(r["issue_year"]), int(r["issue_month"])) >= (2019, 2)]
        have = {(r["issue"], r["group"]) for r in rows if r["kind"] == "raw"}
        c = Coverage("nmme_raw_rows", OUT)
        c.add_counts(ok=sum(1 for r in need if (r["issue"], r["group"]) in have),
                     drops={"no NMME value (cell missing or file missing)":
                            sum(1 for r in need if (r["issue"], r["group"]) not in have)})
        c.save()


if __name__ == "__main__":
    main()
