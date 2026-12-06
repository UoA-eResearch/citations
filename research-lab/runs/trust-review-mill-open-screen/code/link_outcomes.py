"""Outcome linkage (plan section 3). Runs only after data/exposure.tsv is frozen: its SHA-256 must match the value
given on the command line (recorded in deviations.md first).

  venv/bin/python -I code/link_outcomes.py <sha256 of data/exposure.tsv>
      -> data/outcomes.tsv (PLOS cohort articles: t and e for primary, S3 all-reason retraction, S4 EoC)
         results/tables/linkage.json (counts only)

Inputs, copied from trust-plos-reviewer-verdicts-predict-amendments/data into data/outcomes/ (SHA-256 recorded):
events.csv (notice events to the 2026-12-05 cutoff, incl. Retraction Watch additions), notices.jsonl (notice texts),
retraction_watch.csv (Crossref's CSV, fetched 2026-12-05).

Primary event: the first retraction whose reasons do not concern peer review. With a Retraction Watch record for the
article (OriginalPaperDOI, RetractionNature "Retraction"): qualifies if no Reason entry contains "Peer Review".
Without one: qualifies if the notice title and text contain none of "peer review", "peer-review", "reviewer"
(case-insensitive). A first retraction that does not qualify censors follow-up at its date. Time origin:
e-publication. Censoring: 2026-12-05.
"""
import csv
import hashlib
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
DATA, TAB = RUN / "data", RUN / "results" / "tables"
SRC = Path("/mnt/citations/research-lab/runs/trust-plos-reviewer-verdicts-predict-amendments/data")
CUTOFF = date(2026, 12, 5)
PR_TEXT = re.compile(r"peer[ -]review|reviewer", re.I)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    if sha(DATA / "exposure.tsv") != sys.argv[1]:
        sys.exit("exposure.tsv does not match the frozen SHA-256; refusing to link outcomes")
    od = DATA / "outcomes"
    od.mkdir(exist_ok=True)
    hashes = {}
    for f in ("events.csv", "notices.jsonl", "retraction_watch.csv"):
        if not (od / f).exists():
            shutil.copy2(SRC / f, od / f)
        hashes[f] = sha(od / f)
    arts = {r["article_id"]: r for r in csv.DictReader(open(DATA / "articles_plos.tsv"), delimiter="\t")
            if r["has_history"] == "1"}
    notices = {}
    for line in open(od / "notices.jsonl"):
        n = json.loads(line)
        notices[n["notice_doi"].lower()] = (n.get("title") or "") + " " + (n.get("body") or "")
    csv.field_size_limit(10 ** 8)
    rw = {}
    with open(od / "retraction_watch.csv", newline="", encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f):
            d = r["OriginalPaperDOI"].strip().lower()
            if d in arts and "Retraction" in r["RetractionNature"]:
                rw.setdefault(d, []).append(r["Reason"])
    ev = {}
    for r in csv.DictReader(open(od / "events.csv")):
        if r["doi"] in arts and r["kind"] in ("retraction", "eoc"):
            ev.setdefault(r["doi"], []).append(r)
    rows, counts = [], {"articles": len(arts), "retracted": 0, "first_retraction_qualifies": 0,
                        "first_retraction_peer_review": 0, "decided_by_rw": 0, "decided_by_notice_text": 0,
                        "eoc": 0, "after_cutoff_ignored": 0}
    for d, a in arts.items():
        pub = date.fromisoformat(a["pub_date"])
        es = sorted(ev.get(d, []), key=lambda r: r["date"])
        es_ok = []
        for r in es:
            if date.fromisoformat(r["date"]) > CUTOFF:
                counts["after_cutoff_ignored"] += 1
            else:
                es_ok.append(r)
        ret = [r for r in es_ok if r["kind"] == "retraction"]
        eoc = [r for r in es_ok if r["kind"] == "eoc"]
        end = (CUTOFF - pub).days
        t_p, e_p, t_all, e_all, t_eoc, e_eoc = end, 0, end, 0, end, 0
        if ret:
            counts["retracted"] += 1
            first = ret[0]
            dt = (date.fromisoformat(first["date"]) - pub).days
            t_all, e_all = dt, 1
            if d in rw:
                counts["decided_by_rw"] += 1
                qualifies = not any("Peer Review" in x for x in rw[d])
            else:
                counts["decided_by_notice_text"] += 1
                qualifies = not PR_TEXT.search(notices.get(first["notice"].lower(), ""))
            if qualifies:
                counts["first_retraction_qualifies"] += 1
                t_p, e_p = dt, 1
            else:
                counts["first_retraction_peer_review"] += 1
                t_p, e_p = dt, 0
        if eoc:
            counts["eoc"] += 1
            t_eoc, e_eoc = (date.fromisoformat(eoc[0]["date"]) - pub).days, 1
        rows.append([d, max(t_p, 0.5), e_p, max(t_all, 0.5), e_all, max(t_eoc, 0.5), e_eoc])
    with open(DATA / "outcomes.tsv", "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["article_id", "t_primary", "e_primary", "t_S3", "e_S3", "t_S4", "e_S4"])
        w.writerows(rows)
    out = {"exposure_sha256": sys.argv[1], "inputs_sha256": hashes, "cutoff": CUTOFF.isoformat(), **counts}
    (TAB / "linkage.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main()
