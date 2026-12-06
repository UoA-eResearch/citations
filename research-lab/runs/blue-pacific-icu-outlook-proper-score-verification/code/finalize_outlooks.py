"""Build the frozen forecast table from parsed and transcribed rows (plan section 2).

  python3 -I code/finalize_outlooks.py   -> data/outlooks_final.csv, results/tables/forecast_coverage.json,
                                            data/audit_sample.csv (seeded G4 audit rows)

Inputs: data/outlooks_parsed.csv (HTML and PDF-text rows), data/transcription_final.csv (adjudicated image rows;
optional until transcription is done), results/tables/format_census.json.
"""
import csv
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import ALIASES, key  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
DATA = RUN / "data"
TAB = RUN / "results" / "tables"
SEED = 20261207


def main():
    census = json.loads((TAB / "format_census.json").read_text())["issues"]
    note_issues = sorted(int(i) for i, v in census.items() if v.get("model_note"))
    model_era_issue = note_issues[0] if note_issues else None
    rows = []
    for r in csv.DictReader(open(DATA / "outlooks_parsed.csv")):
        rows.append(dict(r))
    # Cross-check corrections (code/adjudicate.py merge): set or drop a text-parsed row after viewing the page image.
    cf = DATA / "parsed_corrections.csv"
    n_corr = Counter()
    if cf.exists():
        for c in csv.DictReader(open(cf)):
            hit = [r for r in rows if r["issue"] == c["issue"] and ALIASES.get(key(r["group_raw"])) == c["group"]]
            if c["action"] == "drop":
                rows = [r for r in rows if r not in hit]
            elif hit:
                hit[0].update(b=c["b"], n=c["n"], a=c["a"])
                for extra in hit[1:]:
                    rows.remove(extra)
            else:
                tmpl = next(r for r in rows if r["issue"] == c["issue"])
                rows.append(dict(tmpl, group_raw=c["group"], b=c["b"], n=c["n"], a=c["a"], label="", conf="", note=""))
            n_corr[c["action"] + ("" if hit or c["action"] == "drop" else "_added")] += 1
    tf = DATA / "transcription_final.csv"
    if tf.exists():
        for r in csv.DictReader(open(tf)):
            c = census[str(int(r["issue"]))]
            s = c.get("season") or [None, None, None]
            rows.append(dict(issue=r["issue"], year=c["year"], month=c["month"], fmt="pdf_image", source=c["source"],
                             season_start=s[0] or "", season_end=s[1] or "", season_year=s[2] or "",
                             group_raw=r["group_raw"], b=r["b"], n=r["n"], a=r["a"], label=r.get("label", ""),
                             conf=r.get("conf", ""), note=""))
    out, excl, unknown = [], Counter(), Counter()
    seen, excl_rows = set(), []

    def drop(r, why):
        excl[why] += 1
        excl_rows.append(dict(issue=r["issue"], group_raw=r["group_raw"], b=r.get("b", ""), n=r.get("n", ""),
                              a=r.get("a", ""), reason=why))

    # A group printed twice in one issue with different numbers (issue 38: Tuamotu Islands) has no single forecast to
    # score, so both rows are excluded (D4); an identical repeat keeps one row.
    versions = defaultdict(set)
    for r in rows:
        g = ALIASES.get(key(r["group_raw"]))
        if g is not None:
            versions[(int(r["issue"]), g)].add((r.get("b"), r.get("n"), r.get("a")))
    for r in rows:
        issue = int(r["issue"])
        g = ALIASES.get(key(r["group_raw"]))
        if g is None:
            unknown[r["group_raw"]] += 1
            drop(r, "group not in aliases")
            continue
        if len(versions[(issue, g)]) > 1:
            drop(r, "group printed twice with different numbers")
            continue
        if (issue, g) in seen:
            drop(r, "duplicate group in issue")
            continue
        try:
            b, n, a = int(r["b"]), int(r["n"]), int(r["a"])
        except (TypeError, ValueError):
            drop(r, "missing probability")
            continue
        tot = b + n + a
        if not 95 <= tot <= 105:
            drop(r, "sum outside 95-105")
            continue
        seen.add((issue, g))
        y, m = int(r["year"]), int(r["month"])
        # Target season = issue month M to M+2 for every issue (plan section 0). The first season statement parsed
        # from the page is kept for information; issues where it differs are flagged (season_conflict) for S11.
        if r.get("season_start") and r.get("season_end") and r.get("season_year"):
            ps, pe, py_end = int(r["season_start"]), int(r["season_end"]), int(r["season_year"])
            psy = py_end - 1 if ps > pe else py_end
            parsed = 1
        else:
            ps, psy, parsed = m, y, 0
        ss, sy = m, y
        out.append(dict(issue=issue, group=g, group_raw=r["group_raw"], fmt=r["fmt"], issue_year=y, issue_month=m,
                        season_start=ss, season_year_start=sy, season_parsed=parsed,
                        parsed_season_start=ps, parsed_season_year=psy, season_conflict=int(parsed and (ps, psy) != (m, y)),
                        p_below=round(b / tot, 6), p_normal=round(n / tot, 6), p_above=round(a / tot, 6),
                        sum_raw=tot, rescaled=int(tot != 100),
                        climatology_label=int(bool(re.search(r"c[li]{1,2}matolog", r.get("label", "") or "", re.I))),  # incl. the misprint "CIIMATOLOGY" (issue 201)
                        model_era=int(model_era_issue is not None and issue >= model_era_issue),
                        label=r.get("label", ""), conf=r.get("conf", "")))
    out.sort(key=lambda x: (x["issue"], x["group"]))
    with (DATA / "outlooks_final.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    with (DATA / "outlooks_excluded.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["issue", "group_raw", "b", "n", "a", "reason"])
        w.writeheader()
        w.writerows(excl_rows)
    # G4 audit samples: 10% of image rows, 5% of parsed rows (seeded)
    rng = random.Random(SEED)
    img = [r for r in out if r["fmt"] == "pdf_image"]
    par = [r for r in out if r["fmt"] != "pdf_image"]
    sample = rng.sample(img, max(1, round(0.10 * len(img)))) if img else []
    sample += rng.sample(par, max(1, round(0.05 * len(par))))
    with (DATA / "audit_sample.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["issue", "group", "group_raw", "fmt", "p_below", "p_normal", "p_above",
                                          "sum_raw", "checked_value", "error"])
        w.writeheader()
        for r in sorted(sample, key=lambda x: (x["issue"], x["group"])):
            w.writerow({k: r.get(k, "") for k in ["issue", "group", "group_raw", "fmt", "p_below", "p_normal",
                                                  "p_above", "sum_raw"]})
    cov = dict(rows_in=len(rows), rows_out=len(out), parsed_corrections=dict(n_corr), issues_out=len({r["issue"] for r in out}),
               excluded=dict(excl), unknown_names=dict(unknown), model_era_issue=model_era_issue,
               by_fmt=dict(Counter(r["fmt"] for r in out)), rescaled=sum(r["rescaled"] for r in out),
               season_unparsed=sum(1 for r in out if not r["season_parsed"]),
               season_conflict_issues=sorted({r["issue"] for r in out if r["season_conflict"]}),
               climatology_rows=sum(r["climatology_label"] for r in out),
               groups=dict(Counter(r["group"] for r in out)))
    (TAB / "forecast_coverage.json").write_text(json.dumps(cov, indent=1))
    print(json.dumps({k: v for k, v in cov.items() if k != "groups"}, indent=1))


if __name__ == "__main__":
    main()
