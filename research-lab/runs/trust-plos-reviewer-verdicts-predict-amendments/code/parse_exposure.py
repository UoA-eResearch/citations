"""Cohort and exposure from the allofplos corpus (research articles only; no notice is read).

  python3 -I code/parse_exposure.py   -> data/cohort.csv, results/tables/cohort_summary.json,
                                         results/tables/coverage_cohort.json
Prints counts only.

For each research article with an electronic publication date 2019-05-01..2025-12-31: DOI, journal, dates,
author count, corresponding-author country, top-level subjects, and the structured reviewer answers in every
decision / acceptance letter of its published peer-review history. Questions are matched by text, not number
(later rounds renumber them). The final reviewer round is the last letter with at least one answer to Q1.
"""
import csv
import json
import re
import sys
import zipfile
from collections import Counter
from datetime import date
from multiprocessing import Pool
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ZIP = RUN / "data" / "raw" / "allofplos.zip"
START, END = date(2019, 5, 1), date(2025, 12, 31)
ANS = r"(Yes|No|Partly|I Don't Know|I don't know|N/A|NA)"
QUESTIONS = {
    "q1": r"Is the manuscript technically sound, and do the data support the conclusions\?",
    "q2": r"Has the statistical analysis been performed appropriately and rigorously\?",
    "q3": r"Have the authors made all data underlying the findings in their manuscript fully available\?",
    "q4": r"Is the manuscript presented in an intelligible fashion and written in standard English\?",
}
_z = None


def _init():
    global _z
    _z = zipfile.ZipFile(ZIP)


def _date(seg, tag):
    m = re.search(tag + r'.*?(?:<day>(\d+)</day>\s*)?<month>(\d+)</month>\s*<year>(\d+)</year>', seg, re.S)
    if not m:
        return None
    try:
        return date(int(m.group(3)), int(m.group(2)), int(m.group(1) or 1))
    except ValueError:
        return None


def _text(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))


def answers(txt, key):
    """Reviewer answers to one question in one letter's text: {reviewer number: answer}."""
    m = re.search(QUESTIONS[key] + r"(.*?)(?:\*{5,}|$)", txt, re.S)
    if not m:
        return None
    out = {}
    for r, a in re.findall(r"Reviewer #\s*(\d+)\s*:\s*" + ANS + r"\b", m.group(1)):
        a = {"I don't know": "I Don't Know", "NA": "N/A"}.get(a, a)
        out.setdefault(int(r), a)
    return out


def letter_order(title):
    m = re.search(r"Decision Letter\s*(\d+)", title, re.I)
    if m:
        return int(m.group(1))
    if re.search(r"Acceptance letter", title, re.I):
        return 10_000
    return None


def parse(name):
    raw = _z.read(name)
    head = raw[:3000].decode("utf-8", "replace")
    if 'article-type="research-article"' not in head:
        return None
    x = raw.decode("utf-8", "replace")
    cut = x.find("<sub-article")
    main = x if cut < 0 else x[:cut]
    pub = _date(main, r'<pub-date pub-type="epub">')
    if pub is None or not (START <= pub <= END):
        return None
    doi = re.search(r'<article-id pub-id-type="doi">([^<]+)</article-id>', main)
    jr = re.search(r'<journal-id journal-id-type="pmc">([^<]+)</journal-id>', main)
    rec = dict(doi=doi.group(1).strip().lower() if doi else "", journal=jr.group(1).strip() if jr else "",
               pub_date=pub.isoformat(), received="", accepted="", n_authors=0, country="", subjects="",
               has_history=0, n_letters=0, n_rounds_q=0, final_round=-1, final_n_reviewers=0,
               final_q1="", final_q2="", final_q3="", first_q1="", first_q2="", any_round_objection=0,
               q1_text_unparsed=0, exposure="")
    for k, tag in (("received", r'<date date-type="received">'), ("accepted", r'<date date-type="accepted">')):
        d = _date(main, tag)
        rec[k] = d.isoformat() if d else ""
    rec["n_authors"] = len(re.findall(r'<contrib contrib-type="author"', main))
    cor = re.search(r'<contrib contrib-type="author"[^>]*corresp="yes"[^>]*>(.*?)</contrib>', main, re.S)
    first = re.search(r'<contrib contrib-type="author"[^>]*>(.*?)</contrib>', main, re.S)
    who = cor or first
    if who:
        aff = re.search(r'<xref ref-type="aff" rid="([^"]+)"', who.group(1))
        if aff:
            a = re.search(r'<aff id="' + re.escape(aff.group(1)) + r'"[^>]*>(.*?)</aff>', main, re.S)
            if a:
                line = _text(re.sub(r"<label>.*?</label>", "", a.group(1))).strip().rstrip(".")
                rec["country"] = line.rsplit(",", 1)[-1].strip()
    rec["subjects"] = "|".join(sorted(set(re.findall(
        r'<subj-group subj-group-type="Discipline-v3">\s*<subject>([^<]+)</subject>', main))))
    if cut < 0 or "aggregated-review-documents" not in x[cut:]:
        return rec
    rec["has_history"] = 1
    starts = [m.start() for m in re.finditer(r"<sub-article", x)] + [len(x)]
    letters = []
    for s, e in zip(starts, starts[1:]):
        seg = x[s:e]
        t = re.search(r'article-type="([^"]+)"', seg[:300])
        if not t or t.group(1) == "author-comment":
            continue
        title = re.search(r"<article-title>(.*?)</article-title>", seg, re.S)
        o = letter_order(_text(title.group(1)) if title else "")
        if o is None:
            continue
        txt = _text(seg)
        qa = {k: answers(txt, k) for k in QUESTIONS}
        if qa["q1"] is not None and not qa["q1"]:
            rec["q1_text_unparsed"] += 1
        letters.append((o, qa))
    letters.sort(key=lambda t: t[0])
    rec["n_letters"] = len(letters)
    withq = [(o, qa) for o, qa in letters if qa["q1"]]
    rec["n_rounds_q"] = len(withq)
    if not withq:
        return rec

    def objection(qa):
        return any(a in ("No", "Partly") for a in qa["q1"].values()) or \
            any(a == "No" for a in (qa["q2"] or {}).values())

    o, qa = withq[-1]
    rec["final_round"] = o
    rec["final_n_reviewers"] = len(qa["q1"])
    rec["final_q1"] = "|".join(f"{k}:{v}" for k, v in sorted(qa["q1"].items()))
    rec["final_q2"] = "|".join(f"{k}:{v}" for k, v in sorted((qa["q2"] or {}).items()))
    rec["final_q3"] = "|".join(f"{k}:{v}" for k, v in sorted((qa["q3"] or {}).items()))
    rec["first_q1"] = "|".join(f"{k}:{v}" for k, v in sorted(withq[0][1]["q1"].items()))
    rec["first_q2"] = "|".join(f"{k}:{v}" for k, v in sorted((withq[0][1]["q2"] or {}).items()))
    rec["any_round_objection"] = int(any(objection(q) for _, q in withq))
    rec["exposure"] = int(objection(qa))
    return rec


def main():
    names = [n for n in zipfile.ZipFile(ZIP).namelist() if n.startswith("journal.") and n.endswith(".xml")]
    with Pool(24, initializer=_init) as pool:
        recs = [r for r in pool.imap_unordered(parse, names, chunksize=500) if r]
    recs.sort(key=lambda r: r["doi"])
    with open(RUN / "data" / "cohort.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(recs[0]))
        w.writeheader()
        w.writerows(recs)
    hist = [r for r in recs if r["has_history"]]
    withq = [r for r in hist if r["final_round"] >= 0]
    summ = {
        "xml_files": len(names), "research_articles_in_window": len(recs),
        "with_review_history": len(hist), "with_parsed_q1": len(withq),
        "history_but_no_q1": len(hist) - len(withq),
        "letters_with_q1_text_but_no_answers": sum(r["q1_text_unparsed"] for r in recs),
        "by_journal_with_q1": dict(Counter(r["journal"] for r in withq).most_common()),
        "by_journal_history": dict(Counter(r["journal"] for r in hist).most_common()),
        "exposed": sum(r["exposure"] == 1 for r in withq),
        "exposure_prevalence": sum(r["exposure"] == 1 for r in withq) / max(1, len(withq)),
        "final_reviewers_distribution": dict(sorted(Counter(r["final_n_reviewers"] for r in withq).items())),
        "final_round_distribution": dict(sorted(Counter(r["final_round"] for r in withq).items())),
        "missing_country": sum(not r["country"] for r in withq),
        "by_year_with_q1": dict(sorted(Counter(r["pub_date"][:4] for r in withq).items())),
    }
    (RUN / "results" / "tables" / "cohort_summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps({k: v for k, v in summ.items() if not isinstance(v, dict)}, indent=1))


if __name__ == "__main__":
    main()
