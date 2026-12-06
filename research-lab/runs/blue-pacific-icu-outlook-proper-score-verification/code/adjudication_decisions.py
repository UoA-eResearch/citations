"""Record adjudication decisions made by viewing page crops (code/table_crop.py; plan section 2).

  python3 -I code/adjudication_decisions.py   -> data/transcription_adjudication.csv

Each decision names the issue, the canonical group, which reading the printed page supports ("A", "other" = the
text parse or pass B, "absent", or explicit values "b:n:a"), and what was seen. Values are then filled from the
todo list, so a decision of "A" or "other" can never carry a typed-in number.
"""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

# (issue, group or "*" for every todo row of that issue, decision, note)
DECISIONS = [
    ("28", "Wallis & Futuna", "other", "page shows 20:45:35; pass A copied the Samoa row"),
    ("53", "*", "A", "parse dropped the last five rows; page shows A's values"),
    ("56", "Vanuatu", "A", "parse dropped the row (label misspelt 'averae'); page shows 20:40:40"),
    ("111", "*", "other", "pass A hit the token limit; all 20 parsed rows match the page"),
    ("115", "Kiribati (Eastern)", "other", "page shows 15:30:55; pass A read 15:35:55"),
    ("115", "Society Islands", "other", "row present on page (25:40:35); pass A skipped it"),
    ("136", "Fiji", "other", "page shows 15:35:50"),
    ("136", "New Caledonia", "other", "page shows 15:35:50"),
    ("139", "*", "other", "pass A hit the token limit; all 20 parsed rows match the page"),
    ("166", "*", "other", "pass A hit the token limit; all 21 parsed rows match the page"),
    ("181", "Federated States of Micronesia", "A", "page shows FSM 45:35:20; parse missed it (FSM also in the SST table)"),
    ("182", "Federated States of Micronesia", "A", "page shows FSM 55:30:15"),
    ("183", "*", "other", "pass A hit the token limit; all 21 parsed rows match the page (FSM added below)"),
    ("184", "*", "A", "page shows FSM 60:30:10, Tokelau 20:35:45, Wallis & Futuna 50:30:20 (tall rows the parse missed)"),
    ("185", "*", "A", "page shows FSM 60:30:10, Tuamotu 25:40:35"),
    ("186", "Federated States of Micronesia", "A", "page shows FSM 60:30:10"),
    ("187", "*", "A", "page shows Kiribati (Eastern) 25:35:40, Vanuatu (North) 50:30:20 (tall rows)"),
]

# Rows printed on the page that neither reading has: (issue, group, "b:n:a", note). Applied by adjudicate.py merge.
ADDITIONS = [
    ("183", "Federated States of Micronesia", "60:30:10", "22nd row on the page (FSM, no confidence printed); "
     "missed by the parse, and pass A hit the token limit"),
]


def main():
    todo = list(csv.DictReader(open(DATA / "adjudication_todo.csv")))
    out, used = [], set()
    for t in todo:
        hit = [d for d in DECISIONS if d[0] == t["issue"] and d[1] in (t["group"], "*")]
        if not hit:
            continue
        _, g, dec, note = hit[0]
        used.add((hit[0][0], g))
        if dec == "absent":
            b = n = a = ""
        else:
            src = t["A"] if dec == "A" else t["other_value"] if dec == "other" else dec
            if src in ("", "absent"):
                raise SystemExit(f"decision {dec} for {t['issue']} {t['group']} points at an absent value")
            b, n, a = src.split(":")
        out.append(dict(issue=t["issue"], group=t["group"], decision="absent" if dec == "absent" else "value",
                        b=b, n=n, a=a, note=note))
    for iss, g, v, note in ADDITIONS:
        if any(t["issue"] == iss and t["group"] == g for t in todo):
            raise SystemExit(f"addition {iss} {g} is a todo row; decide it in DECISIONS instead")
        b, n, a = v.split(":")
        out.append(dict(issue=iss, group=g, decision="add", b=b, n=n, a=a, note=note))
    unused = [d for d in DECISIONS if (d[0], d[1]) not in used]
    if unused:
        raise SystemExit(f"decisions matching no todo row: {unused}")
    with (DATA / "transcription_adjudication.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["issue", "group", "decision", "b", "n", "a", "note"])
        w.writeheader()
        w.writerows(out)
    open_rows = [(t["issue"], t["group"], t["reason"]) for t in todo
                 if not any(d[0] == t["issue"] and d[1] in (t["group"], "*") for d in DECISIONS)]
    print("decisions", len(out), "todo rows without a decision", len(open_rows))
    for r in open_rows[:12]:
        print("  open:", *r)


if __name__ == "__main__":
    main()
