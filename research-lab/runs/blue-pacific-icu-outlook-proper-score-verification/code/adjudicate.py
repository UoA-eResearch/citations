"""Compare transcription passes and apply adjudications (plan section 2).

  python3 -I code/adjudicate.py compare  -> data/adjudication_todo.csv (every disagreement), results/tables/
                                            transcription_agreement.json
  python3 -I code/adjudicate.py merge    -> data/transcription_final.csv (image issues) and data/parsed_corrections.csv
                                            (cross-check corrections to text parses), after the agent has written a
                                            decision for every todo row in data/transcription_adjudication.csv

Image issues (role "transcribe"): pass A (data/transcription_A.csv) against pass B (data/transcription_B_*.csv).
Text issues (role "crosscheck"): pass A against the text parse (data/outlooks_parsed.csv).
Rows are matched on canonical group (geometry.ALIASES). A disagreement is: a group present in one source only, or any
probability that differs. Agreeing rows are taken as they are. Each disagreement is settled by the agent viewing the
page image; the decision row gives the group and the three numbers read from the image (or "absent").
"""
import csv
import glob
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import ALIASES, key  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
DATA = RUN / "data"
TAB = RUN / "results" / "tables"


def canon(name):
    return ALIASES.get(key(name or ""))


def load_rows(rows):
    """{issue: {group: row}} plus a list of names that do not map, per issue."""
    out, bad = {}, Counter()
    for r in rows:
        if r.get("row") == "0" or r.get("group_raw") in ("", "NO_TABLE"):
            out.setdefault(r["issue"], {})
            continue
        g = canon(r["group_raw"])
        if g is None:
            bad[(r["issue"], r["group_raw"])] += 1
            g = "?" + r["group_raw"]
        out.setdefault(r["issue"], {}).setdefault(g, r)
    return out, bad


def triple(r):
    return (r["b"].strip(), r["n"].strip(), r["a"].strip()) if r else None


def queue():
    return list(csv.DictReader(open(DATA / "image_tables.csv")))


def sources():
    A, badA = load_rows(csv.DictReader(open(DATA / "transcription_A.csv")))
    brows = []
    for f in sorted(glob.glob(str(DATA / "transcription_B_*.csv"))):
        brows += list(csv.DictReader(open(f)))
    B, badB = load_rows(brows)
    P, badP = load_rows(csv.DictReader(open(DATA / "outlooks_parsed.csv")))
    return A, B, P, badA + badB + badP


def compare():
    A, B, P, bad = sources()
    todo, stats = [], Counter()
    for q in queue():
        iss, role = q["issue"], q["role"]
        other = B if role == "transcribe" else P
        oname = "B" if role == "transcribe" else "parse"
        a, o = A.get(iss), other.get(iss)
        if a is None or o is None:
            todo.append(dict(issue=iss, role=role, group="*", A="missing" if a is None else "", other=oname,
                             other_value="missing" if o is None else "", reason="source missing for issue"))
            stats[f"{role}_issue_missing"] += 1
            continue
        for g in sorted(set(a) | set(o)):
            ta, to = triple(a.get(g)), triple(o.get(g))
            if ta == to:
                stats[f"{role}_agree"] += 1
                continue
            stats[f"{role}_disagree"] += 1
            todo.append(dict(issue=iss, role=role, group=g, A=":".join(ta) if ta else "absent", other=oname,
                             other_value=":".join(to) if to else "absent",
                             reason="group in one source only" if (ta is None or to is None) else "numbers differ"))
    with (DATA / "adjudication_todo.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["issue", "role", "group", "A", "other", "other_value", "reason"])
        w.writeheader()
        w.writerows(todo)
    res = dict(stats, todo=len(todo), unmapped_names=[f"{i}: {n}" for (i, n) in sorted(bad)])
    for role in ("transcribe", "crosscheck"):
        n = stats[f"{role}_agree"] + stats[f"{role}_disagree"]
        res[f"{role}_row_agreement"] = round(stats[f"{role}_agree"] / n, 4) if n else None
    TAB.mkdir(parents=True, exist_ok=True)
    (TAB / "transcription_agreement.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


def merge():
    A, B, P, _ = sources()
    todo = list(csv.DictReader(open(DATA / "adjudication_todo.csv")))
    dec = {(r["issue"], r["group"]): r for r in csv.DictReader(open(DATA / "transcription_adjudication.csv"))}
    missing = [(t["issue"], t["group"]) for t in todo if (t["issue"], t["group"]) not in dec]
    if missing:
        sys.exit(f"{len(missing)} todo rows have no decision, e.g. {missing[:5]}")
    final, corr, done = [], [], set()
    for q in queue():
        iss, role = q["issue"], q["role"]
        other = B if role == "transcribe" else P
        a, o = A.get(iss, {}), other.get(iss, {})
        for g in sorted(set(a) | set(o)):
            done.add((iss, g))
            d = dec.get((iss, g))
            if d is None:  # agreed
                r = a[g]
                vals, raw, label, conf, src = triple(r), r["group_raw"], r.get("label", ""), r.get("conf", ""), "agree"
            elif d["decision"] == "absent":
                if role == "crosscheck" and g in o:
                    corr.append(dict(issue=iss, group=g, action="drop", b="", n="", a="", note=d.get("note", "")))
                continue
            else:
                vals = (d["b"], d["n"], d["a"])
                base = a.get(g) or o.get(g)
                raw, label, conf = base["group_raw"], base.get("label", ""), base.get("conf", "")
                src = "adjudicated"
                if role == "crosscheck":
                    if g not in o or triple(o[g]) != vals:
                        corr.append(dict(issue=iss, group=g, action="set", b=vals[0], n=vals[1], a=vals[2],
                                         note=d.get("note", "")))
                    continue
            if role == "transcribe":
                final.append(dict(issue=iss, group_raw=raw, group=g, b=vals[0], n=vals[1], a=vals[2], label=label,
                                  conf=conf, source=src))
    # Additions: rows printed on the page that neither reading has (decision "add", code/adjudication_decisions.py).
    roles = {q["issue"]: q["role"] for q in queue()}
    for (iss, g), d in dec.items():
        if d["decision"] != "add":
            continue
        if (iss, g) in done:
            sys.exit(f"addition {iss} {g} is already in a source")
        if roles.get(iss) == "crosscheck":
            corr.append(dict(issue=iss, group=g, action="set", b=d["b"], n=d["n"], a=d["a"], note=d.get("note", "")))
        else:
            final.append(dict(issue=iss, group_raw=g, group=g, b=d["b"], n=d["n"], a=d["a"], label="", conf="",
                              source="adjudicated_added"))
    with (DATA / "transcription_final.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["issue", "group_raw", "group", "b", "n", "a", "label", "conf", "source"])
        w.writeheader()
        w.writerows(final)
    with (DATA / "parsed_corrections.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["issue", "group", "action", "b", "n", "a", "note"])
        w.writeheader()
        w.writerows(corr)
    print("image rows", len(final), "corrections to text parses", len(corr))


if __name__ == "__main__":
    {"compare": compare, "merge": merge}[sys.argv[1]]()
