"""G3 hand traces (plausibility gate): three PLOS articles followed end to end, re-implemented independently.

  venv/bin/python -I code/hand_trace.py   -> data/hand_traces/trace_<n>.txt (identifying; stays in data/)
                                             results/tables/hand_trace_summary.json (match flags only, no DOI)

Units (seed 20261207): one exposed article with a qualifying event, one exposed article without an event, one
unexposed article with a qualifying event. Independent parts: containment from plain 5-word string shingles (no
hashing) against every cleaned report in all three corpora (full scan, not the candidate index); follow-up time and
qualification recomputed from events.csv and the raw Retraction Watch reasons. Shared with the pipeline: the cleaning
function (clean.clean), so the trace checks detection and linkage, not cleaning.
"""
import csv
import gzip
import json
import random
import sys
from datetime import date
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clean as C  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
DATA, TAB = RUN / "data", RUN / "results" / "tables"
OUT = DATA / "hand_traces"
CUTOFF = date(2026, 12, 5)
B = None


def init():
    global B
    B = C.load_boiler()


def sh(words):
    return {" ".join(words[i:i + 5]) for i in range(len(words) - 4)}


def prep(line):
    r = json.loads(line)
    w = C.clean(r["text"], B)[0].split()
    return (r["report_id"], r["article_id"], len(w), sh(w)) if len(w) >= 100 else None


def main():
    exp = {r["article_id"]: r for r in csv.DictReader(open(DATA / "exposure.tsv"), delimiter="\t")}
    out = {r["article_id"]: r for r in csv.DictReader(open(DATA / "outcomes.tsv"), delimiter="\t")}
    arts = {r["article_id"]: r for r in csv.DictReader(open(DATA / "articles_plos.tsv"), delimiter="\t")}
    rng = random.Random(20261207)
    pick = {
        "exposed, qualifying event": rng.choice(sorted(a for a, o in out.items() if o["e_primary"] == "1" and exp.get(a, {}).get("exp050") == "1")),
        "exposed, no event": rng.choice(sorted(a for a, o in out.items() if o["e_S3"] == "0" and exp.get(a, {}).get("exp050") == "1")),
        "unexposed, qualifying event": rng.choice(sorted(a for a, o in out.items() if o["e_primary"] == "1" and exp.get(a, {}).get("exp050") == "0")),
    }
    lines = []
    for c in ("plos", "f1000", "elife"):
        lines += list(gzip.open(DATA / f"reports_{c}.jsonl.gz", "rt"))
    with Pool(16, initializer=init) as p:
        reps = [x for x in p.imap(prep, lines, chunksize=500) if x]
    meta = list(csv.DictReader(open(DATA / "clean_meta.tsv"), delimiter="\t"))
    ridx = {m["report_id"]: i for i, m in enumerate(meta)}
    pairs = {}
    for q in csv.DictReader(open(DATA / "pairs.tsv"), delimiter="\t"):
        pairs[(int(q["a"]), int(q["b"]))] = q
    # RW reasons (retractions only), events
    rw = {}
    csv.field_size_limit(10 ** 8)
    for r in csv.DictReader(open(DATA / "outcomes" / "retraction_watch.csv", encoding="utf-8", errors="replace")):
        if "Retraction" in r["RetractionNature"]:
            rw.setdefault(r["OriginalPaperDOI"].strip().lower(), []).append(r["Reason"])
    evs = {}
    for r in csv.DictReader(open(DATA / "outcomes" / "events.csv")):
        if r["kind"] == "retraction" and date.fromisoformat(r["date"]) <= CUTOFF:
            evs.setdefault(r["doi"], []).append(r["date"])
    OUT.mkdir(parents=True, exist_ok=True)
    summary = {}
    for n, (label, a) in enumerate(pick.items(), 1):
        mine = [x for x in reps if x[1] == a]
        txt = [f"unit {n}: {label}", f"article {a} ({arts[a]['venue']}, e-published {arts[a]['pub_date']})",
               f"reports >= 100 words after cleaning: {len(mine)} (pipeline n_reports {exp.get(a, {}).get('n_reports')})"]
        best_ok = 0.0
        for rid, _, nw, S in mine:
            scores = sorted(((len(S & T) / len(S), r2, a2) for r2, a2, _, T in reps if a2 != a and S & T), reverse=True)[:3]
            for cval, r2, a2 in scores:
                ia, ib = ridx[rid], ridx[r2]
                q = pairs.get((ia, ib)) or pairs.get((ib, ia))
                pipe = None if q is None else (float(q["c_a_in_b"]) if int(q["a"]) == ia else float(q["c_b_in_a"]))
                shared_author = None if q is None else q["share_author"]
                txt.append(f"  report {rid} ({nw} words) vs {r2} on {a2}: containment {cval:.4f}; pipeline "
                           f"{'not in pairs (< 0.30)' if pipe is None else f'{pipe:.4f}'}; share_author {shared_author}")
                if shared_author == "0" or (shared_author is None and cval < 0.30):
                    if shared_author == "0":
                        best_ok = max(best_ok, cval)
        exp_re = int(best_ok >= 0.5)
        dates = sorted(evs.get(a, []))
        pub = date.fromisoformat(arts[a]["pub_date"])
        if dates:
            t = (date.fromisoformat(dates[0]) - pub).days
            reasons = rw.get(a.lower())
            q_ok = (not any("Peer Review" in x for x in reasons)) if reasons else None
            e_re = int(bool(q_ok)) if q_ok is not None else None
        else:
            t, e_re, reasons = (CUTOFF - pub).days, 0, None
        txt += [f"exposure at 0.50: recomputed {exp_re}, pipeline {exp.get(a, {}).get('exp050')}",
                f"first retraction {dates[0] if dates else '-'}; RW reasons {'; '.join(reasons) if reasons else '-'}",
                f"follow-up days: recomputed {t}, pipeline {out[a]['t_primary']}; qualifying event: recomputed {e_re}, pipeline {out[a]['e_primary']}"]
        (OUT / f"trace_{n}.txt").write_text("\n".join(txt) + "\n")
        summary[label] = {"exposure_matches": str(exp_re) == exp.get(a, {}).get("exp050"),
                          "time_matches": str(t) == out[a]["t_primary"],
                          "event_matches": (e_re is None) or str(e_re) == out[a]["e_primary"],
                          "event_decided_by": "Retraction Watch" if reasons else ("notice text" if dates else "no retraction")}
    (TAB / "hand_trace_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
