"""G2 coverage stages from the committed outputs and the raw files (no statistic is recomputed).

  python3 -I code/coverage_build.py   -> results/tables/coverage.json

Stages:
  ioda_signal_requests   country x 60-day window requests (MANIFEST.tsv): ok = fetched and hashed
  ioda_alert_requests    country x year alert requests (S4): ok = file present without an API error
  country_months_h2      cable-panel country-months in the window: ok = two or more signals usable for at least half
                         the month; fallback (allowed) = thinner signals, kept in H2 and left out in S8 (D2)
  events_to_coding       non-artefact detected events: ok = final cause code present
  single_cable_h1        single-cable coded events: ok = coded 1-5 (H1 denominator); drop = coded 6, 7 or 8
"""
import csv
import gzip
import json
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
LAB = RUN.parents[1]
sys.path.insert(0, str(LAB / "tools"))
from coverage import Coverage  # noqa: E402

TAB, IODA = RUN / "results" / "tables", RUN / "data" / "ioda"
COV = TAB / "coverage.json"
THIN = "signals thin (<50% of slots with 2+ usable signals): in H2, excluded in S8"
NAMES = {6: "coded 6 (government shutdown)", 7: "coded 7 (other known cause)", 8: "coded 8 (unknown cause)"}


def main():
    if COV.exists():
        COV.unlink()
    c = Coverage("ioda_signal_requests", COV)
    for r in csv.DictReader(open(IODA / "MANIFEST.tsv"), delimiter="\t"):
        c.attempt(r["file"])
        if r["status"] == "ok" and (IODA / r["file"]).exists():
            c.ok(r["file"])
        else:
            c.drop(r["file"], "request failed after retries")
    c.save()

    c = Coverage("ioda_alert_requests", COV)
    for iso in sorted({r["iso"] for r in csv.DictReader(open(TAB / "cable_panel.csv"))}):
        for y in range(2022, 2027):
            u = f"{iso}/{y}"
            c.attempt(u)
            f = IODA / f"alerts_{iso}_{y}.json.gz"
            if f.exists() and not json.load(gzip.open(f)).get("error"):
                c.ok(u)
            else:
                c.drop(u, "no alert file")
    c.save()

    cov = {(r["iso"], r["month"]): float(r["detectable_2plus"])
           for r in csv.DictReader(open(TAB / "coverage_signals.csv"))}
    c = Coverage("country_months_h2", COV, allowed={THIN})
    for r in csv.DictReader(open(TAB / "cable_panel.csv")):
        u = f"{r['iso']}/{r['month']}"
        c.attempt(u)
        if cov.get((r["iso"], r["month"]), 0.0) >= 0.5:
            c.ok(u)
        else:
            c.fallback(u, THIN)
    c.save()

    codes = {r["event_id"]: r for r in csv.DictReader(open(TAB / "cause_codes.csv"))}
    c = Coverage("events_to_coding", COV)
    for e in csv.DictReader(open(TAB / "events.csv")):
        if e["artefact"] != "0":
            continue
        c.attempt(e["event_id"])
        if e["event_id"] in codes:
            c.ok(e["event_id"])
        else:
            c.drop(e["event_id"], "no final cause code")
    c.save()

    c = Coverage("single_cable_h1", COV)
    for k, r in codes.items():
        if r["status"] != "single":
            continue
        c.attempt(k)
        cat = int(r["category"])
        if 1 <= cat <= 5:
            c.ok(k)
        else:
            c.drop(k, NAMES[cat])
    c.save()


if __name__ == "__main__":
    main()
