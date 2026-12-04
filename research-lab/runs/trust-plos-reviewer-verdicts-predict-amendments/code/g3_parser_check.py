"""G3 for the exposure parser: an independent re-derivation of the final-round Q1/Q2 answers for 50 random cohort
articles (seed 20261205), splitting letters on their '**********' separators instead of question regexes, plus
three printed hand traces. Standard library only.

  python3 -I code/g3_parser_check.py   -> results/g3_parser_check.txt
"""
import csv
import random
import re
import zipfile
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
z = zipfile.ZipFile(RUN / "data" / "raw" / "allofplos.zip")
rows = [r for r in csv.DictReader(open(RUN / "data" / "cohort.csv")) if int(r["final_round"]) >= 0]
rng = random.Random(20261205)
sample = rng.sample(rows, 50)


def plain(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))


def letters(x):
    """(order, text) per letter: titles 'Decision Letter k' or 'Acceptance letter'."""
    out = []
    parts = x.split("<sub-article")[1:]
    for p in parts:
        t = re.search(r"<article-title>(.*?)</article-title>", p, re.S)
        title = plain(t.group(1)) if t else ""
        if "Author response" in title:
            continue
        m = re.search(r"Decision Letter\s*(\d+)", title)
        o = int(m.group(1)) if m else (10_000 if "Acceptance" in title else None)
        if o is not None:
            out.append((o, plain(p)))
    return sorted(out)


def block_answers(txt, needle):
    for blk in txt.split("**********"):
        if needle in blk:
            tail = blk.split(needle, 1)[1]
            return {k: v for k, v in re.findall(r"Reviewer #(\d+): (Yes|No|Partly|I Don't Know|N/A)", tail)}
    return None


lines, mism = [], 0
for i, r in enumerate(sample):
    x = z.read(r["doi"].replace("10.1371/", "") + ".xml").decode("utf-8", "replace")
    L = [(o, t) for o, t in letters(x) if block_answers(t, "technically sound")]
    o, t = L[-1]
    a1 = block_answers(t, "technically sound") or {}
    a2 = block_answers(t, "statistical analysis been performed") or {}
    own = "|".join(f"{k}:{v}" for k, v in sorted(a1.items(), key=lambda kv: int(kv[0])))
    exp_own = int(any(v in ("No", "Partly") for v in a1.values()) or any(v == "No" for v in a2.values()))
    ok = (own == r["final_q1"] and o == int(r["final_round"]) and exp_own == int(r["exposure"]))
    mism += not ok
    if i < 3 or not ok:
        lines.append(f"{'TRACE' if i < 3 else 'MISMATCH'} {r['doi']}: final letter {o} (parser {r['final_round']}); "
                     f"Q1 own {own} vs parser {r['final_q1']}; Q2 own {a2} vs parser {r['final_q2']}; "
                     f"exposure own {exp_own} vs parser {r['exposure']}")
lines.insert(0, f"{50 - mism} of 50 articles match on final round, Q1 answers and exposure")
(RUN / "results" / "g3_parser_check.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
