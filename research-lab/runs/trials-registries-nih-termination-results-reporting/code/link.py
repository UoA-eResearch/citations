"""Link trials to terminated NIH grants and fix results due dates (design fields only; no outcome is read).

Exposure (intention-to-treat): a trial is exposed if any NIH grant in its secondary IDs appears in Grant Witness
with Detailed Status Terminated, Reinstated (confirmed) or Reinstated (unconfirmed) and Earliest Disruption between
2025-02-28 and 2025-08-15. Trials linked only to other disruptions (freezes, terminations outside the window) form
a separate group that is excluded from the comparison. Grant serial = 2-letter institute code + 6 digits.

Due date = actual primary completion date + 12 months (month-only dates -> last day of the month).

  link.py -> data/cohort.csv, results/tables/cohort_counts.json
"""
import calendar
import csv
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
DATA, T = RUN / "data", RUN / "results" / "tables"
GW = next(DATA.glob("gw/*/data/nih_disruptions.csv"))
SERIAL = re.compile(r"([A-Z]{2})\s*-?\s*(\d{6})")
TERM = {"Terminated", "Reinstated (confirmed)", "Reinstated (unconfirmed)"}
WIN = (date(2025, 2, 28), date(2025, 8, 15))
PRIMARY = (date(2025, 3, 1), date(2026, 10, 31))
PLACEBO = (date(2023, 1, 1), date(2024, 12, 31))


def parse_date(s, end_of_month=True):
    if not s:
        return None
    p = [int(x) for x in s.split("-")]
    if len(p) == 3:
        return date(*p)
    if len(p) == 2:
        return date(p[0], p[1], calendar.monthrange(p[0], p[1])[1] if end_of_month else 1)
    return None


def add_year(d):
    try:
        return d.replace(year=d.year + 1)
    except ValueError:                      # 29 February
        return d.replace(year=d.year + 1, day=28)


def main():
    grants = {}
    for r in csv.DictReader(open(GW, encoding="utf-8")):
        m = SERIAL.search(r["Award ID"])
        if not m:
            continue
        g = m.group(1) + m.group(2)
        d = parse_date(r["Earliest Disruption"])
        term = r["Detailed Status"] in TERM and d is not None and WIN[0] <= d <= WIN[1]
        grants.setdefault(g, []).append({"term": term, "status": r["Detailed Status"], "date": str(d), "ic": m.group(1),
                                         "reinstated": r["Detailed Status"].startswith("Reinstated")})
    rows, cnt = [], Counter()
    for line in open(DATA / "cohort_design.jsonl"):
        s = json.loads(line)["protocolSection"]
        nct = s["identificationModule"]["nctId"]
        sids = [x["id"] for x in s["identificationModule"].get("secondaryIdInfos", []) if x.get("type") == "NIH"]
        serials = sorted({m.group(1) + m.group(2) for x in sids for m in [SERIAL.search(x.upper())] if m})
        linked = [g for g in serials if g in grants]
        exposed = any(e["term"] for g in linked for e in grants[g])
        other = bool(linked) and not exposed
        group = "exposed" if exposed else "other_disruption" if other else "unexposed"
        st, de = s.get("statusModule", {}), s.get("designModule", {})
        pcd = st.get("primaryCompletionDateStruct", {})
        pc = parse_date(pcd.get("date")); actual = pcd.get("type") == "ACTUAL"
        due = add_year(pc) if pc else None
        enr = de.get("enrollmentInfo", {})
        phases = de.get("phases", [])
        ov = s.get("oversightModule", {})
        exp_grants = sorted({g for g in linked for e in grants[g] if e["term"]})
        rows.append({
            "nct": nct, "group": group, "n_nih_serials": len(serials), "exposed_grants": ";".join(exp_grants),
            "all_reinstated": exposed and all(e["reinstated"] for g in exp_grants for e in grants[g] if e["term"]),
            "ic": (exp_grants[0][:2] if exp_grants else (serials[0][:2] if serials else "")),
            "study_type": de.get("studyType", ""), "phase": "+".join(phases) if phases else "",
            "pc_date": str(pc) if pc else "", "pc_actual": actual, "due": str(due) if due else "",
            "enrollment": enr.get("count", ""), "enrollment_type": enr.get("type", ""),
            "fda_drug": ov.get("isFdaRegulatedDrug", ""), "fda_device": ov.get("isFdaRegulatedDevice", ""),
            "lead_class": s.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {}).get("class", ""),
        })
    eligible = lambda r: (r["study_type"] == "INTERVENTIONAL" and r["pc_actual"] and r["due"]
                          and not (r["enrollment_type"] == "ACTUAL" and r["enrollment"] == 0))
    for r in rows:
        if not eligible(r):
            continue
        d = date.fromisoformat(r["due"])
        win = "primary" if PRIMARY[0] <= d <= PRIMARY[1] else "placebo" if PLACEBO[0] <= d <= PLACEBO[1] else "other"
        cnt[(win, r["group"])] += 1
    with open(DATA / "cohort.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    out = {"studies": len(rows), "groups_all": dict(Counter(r["group"] for r in rows)),
           "eligible_by_window": {f"{k[0]}|{k[1]}": v for k, v in sorted(cnt.items())},
           "nih_grants_in_gw": len(grants), "terminated_in_window": sum(any(e["term"] for e in v) for v in grants.values())}
    T.mkdir(parents=True, exist_ok=True)
    (T / "cohort_counts.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
