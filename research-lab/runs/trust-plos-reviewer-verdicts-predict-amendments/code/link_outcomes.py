"""Join frozen notice classes to the cohort (plan.md sections 0 and 3). Run only after data/notice_classes.csv exists.

  python3 -I code/link_outcomes.py   -> data/analysis.csv, data/events.csv, results/tables/linkage.json,
                                        results/tables/coverage_linkage.json
"""
import csv
import json
import re
import sys
from collections import Counter
from datetime import date, datetime
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN.parents[1] / "tools"))
from coverage import Coverage  # noqa: E402

PAPER_MILL = re.compile(r"paper[- ]mill|manipulat\w* (?:of )?(?:the )?peer[- ]review|compromised peer[- ]review|"
                        r"peer[- ]review (?:process )?(?:was|had been) compromised|fake peer[- ]review|third[- ]part(?:y|ies)",
                        re.I)
RW_MILL = re.compile(r"paper mill|fake peer review|compromised peer review|third party", re.I)
OUTCOMES = {
    "primary": {"retraction", "eoc", "corr_substantive"},
    "S1_retraction_eoc": {"retraction", "eoc"},
    "S2_corr_substantive": {"corr_substantive"},
    "S3_negative_control_minor": {"corr_minor"},
    "S8_unclear_as_substantive": {"retraction", "eoc", "corr_substantive", "corr_unclear"},
    "S9_paper_mill_censored": {"retraction", "eoc", "corr_substantive"},
}


def rw_date(s):
    s = s.strip().split(" ")[0]
    for fmt in ("%m/%d/%Y", "%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None


def main():
    window = {r["doi"]: r for r in csv.DictReader(open(RUN / "data" / "cohort.csv"))}
    cohort = {d: r for d, r in window.items() if int(r["final_round"]) >= 0}
    cutoff = date.fromisoformat(json.load(open(RUN / "results" / "tables" / "harvest.json"))["cutoff"])
    classes = {r["notice_doi"]: r["class"] for r in csv.DictReader(open(RUN / "data" / "notice_classes.csv"))}
    notices = [json.loads(l) for l in open(RUN / "data" / "notices.jsonl")]
    cov_path = RUN / "results" / "tables" / "coverage_linkage.json"
    if cov_path.exists():
        cov_path.unlink()
    cov = Coverage("notices -> cohort links", cov_path, allowed=())
    events, diag = [], Counter()
    seen = set()
    for n in notices:
        diag[f"notices_{n['type']}"] += 1
        if not n["related"]:
            diag["notices_without_related"] += 1
            continue
        if any(d in window for d in n["related"]):
            diag[f"notices_to_window_research_{n['type']}"] += 1
        if n["type"] == "retraction":
            for d in n["related"]:
                if d in window:
                    diag["retracted_window_articles"] += 1
                    diag["retracted_window_articles_with_history"] += int(window[d]["has_history"])
        for d in n["related"]:
            u = f"{n['notice_doi']} -> {d}"
            if d not in cohort:
                diag["links_to_non_cohort"] += 1
                continue
            cov.attempt(u)
            if not n["date"]:
                cov.drop(u, "notice has no date")
                continue
            if n["type"] == "correction":
                c = classes.get(n["notice_doi"], "")
                if c not in ("substantive", "minor", "unclear"):
                    cov.drop(u, "correction without a frozen class")
                    continue
                kind = "corr_" + c
            else:
                kind = "retraction" if n["type"] == "retraction" else "eoc"
            mill = int(kind in ("retraction", "eoc") and bool(PAPER_MILL.search(n["body"])))
            events.append(dict(doi=d, kind=kind, date=n["date"], source=n["source"], notice=n["notice_doi"], mill=mill))
            seen.add((d, kind))
            cov.ok(u)
    # Retraction Watch: retractions / EoCs of cohort DOIs missed above
    added = Counter()
    with open(RUN / "data" / "retraction_watch.csv", newline="", encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f):
            d = (r.get("OriginalPaperDOI") or "").strip().lower()
            nat = (r.get("RetractionNature") or "").strip().lower()
            kind = {"retraction": "retraction", "expression of concern": "eoc"}.get(nat)
            if d not in cohort or not kind or (d, kind) in seen:
                continue
            dt = rw_date(r.get("RetractionDate") or "")
            if dt is None or dt > cutoff:
                continue
            events.append(dict(doi=d, kind=kind, date=dt.isoformat(), source="retraction_watch",
                               notice=(r.get("RetractionDOI") or "").strip().lower(),
                               mill=int(bool(RW_MILL.search(r.get("Reason") or "")))))
            seen.add((d, kind))
            added[kind] += 1
    cov.save()
    ev_by = {}
    for e in events:
        ev_by.setdefault(e["doi"], []).append(e)
    rows, flags = [], Counter()
    for d, c in cohort.items():
        pub = date.fromisoformat(c["pub_date"])
        row = dict(c)
        evs = sorted(ev_by.get(d, []), key=lambda e: e["date"])
        for e in evs:
            ed = date.fromisoformat(e["date"])
            if ed < pub:
                flags["event_before_publication"] += 1
            if ed > cutoff:
                flags["event_after_cutoff"] += 1
        for name, kinds in OUTCOMES.items():
            first = None
            censor = cutoff
            for e in evs:
                if e["kind"] not in kinds:
                    continue
                if name == "S9_paper_mill_censored" and e["mill"]:
                    censor = min(censor, date.fromisoformat(e["date"]))
                    break
                first = e
                break
            if first:
                t, s = (date.fromisoformat(first["date"]) - pub).days, 1
            else:
                t, s = (censor - pub).days, 0
            row[f"t_{name}"] = max(t, 0) + 0.5
            row[f"e_{name}"] = s
        rows.append(row)
    with open(RUN / "data" / "analysis.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(RUN / "data" / "events.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["doi", "kind", "date", "source", "notice", "mill"])
        w.writeheader()
        w.writerows(sorted(events, key=lambda e: (e["doi"], e["date"])))
    diag["window_research_articles"] = len(window)
    diag["window_articles_with_history"] = sum(int(r["has_history"]) for r in window.values())
    out = dict(cutoff=cutoff.isoformat(), cohort=len(cohort), events_by_kind=dict(Counter(e["kind"] for e in events)),
               events_by_source=dict(Counter(e["source"] for e in events)), retraction_watch_added=dict(added),
               paper_mill_flagged=sum(e["mill"] for e in events), flags=dict(flags), diagnostics=dict(diag),
               articles_with_event={k: sum(r[f"e_{k}"] for r in rows) for k in OUTCOMES})
    (RUN / "results" / "tables" / "linkage.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
