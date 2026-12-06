"""Country-month cable panel, 2022-02 to 2026-11 (plan section 2.1). Reads only data/tg/.

  python3 -I code/panel.py   -> results/tables/cable_panel.csv, results/tables/cables_by_country.json

International cable for a country: at least one landing in the country and one in another country (landing points'
"country" field). is_planned cables excluded. In service from the first day of the RFS month when `rfs` names a month,
else 1 January of rfs_year + 1. Status on the first day of each month: single (1), multi (>= 2), none (0).
"One station": multi-cable month whose international cables all land at a single landing point in the country.
Derived from TeleGeography's Submarine Cable Map (CC BY-NC-SA 4.0); this table carries the same licence.
"""
import csv
import json
import re
from datetime import date
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
TG, TAB = RUN / "data" / "tg", RUN / "results" / "tables"
MONTHS = {m: i for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august",
                                      "september", "october", "november", "december"], 1)}
ISO = {"AS": "American Samoa", "CK": "Cook Islands", "FM": "Micronesia", "FJ": "Fiji", "PF": "French Polynesia",
       "GU": "Guam", "KI": "Kiribati", "MH": "Marshall Islands", "NR": "Nauru", "NC": "New Caledonia", "NU": "Niue",
       "MP": "Northern Mariana Islands", "PW": "Palau", "PG": "Papua New Guinea", "PN": "Pitcairn Islands",
       "WS": "Samoa", "SB": "Solomon Islands", "TK": "Tokelau", "TO": "Tonga", "TV": "Tuvalu", "VU": "Vanuatu",
       "WF": "Wallis and Futuna"}


def in_service(c):
    m = re.match(r"\s*(\d{4})\s+([A-Za-z]+)", c.get("rfs") or "")
    if m and m.group(2).lower() in MONTHS:
        return date(int(m.group(1)), MONTHS[m.group(2).lower()], 1), "rfs month"
    if c.get("rfs_year"):
        return date(int(c["rfs_year"]) + 1, 1, 1), "rfs_year + 1"
    return None, "no rfs"


def months():
    y, m = 2022, 2
    while (y, m) <= (2026, 11):
        yield date(y, m, 1)
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def main():
    status = json.loads((TG / "status.json").read_text())
    rows, info = [], {}
    for iso, name in ISO.items():
        slug = status.get(iso, "")
        cabs = []
        f = TG / f"country_{slug}.json"
        if f.exists():
            rec = json.loads(f.read_text())
            name = rec["name"]
            for c in rec.get("cables", []):
                cj = json.loads((TG / f"cable_{c['id']}.json").read_text())
                if cj.get("is_planned"):
                    continue
                lps = cj.get("landing_points", [])
                here = [lp["id"] for lp in lps if lp.get("country") == name]
                there = [lp for lp in lps if lp.get("country") and lp.get("country") != name]
                if not here or not there:
                    continue
                start, how = in_service(cj)
                if start is None:
                    continue
                cabs.append({"id": cj["id"], "name": cj["name"], "rfs": cj.get("rfs"), "in_service_from": start.isoformat(),
                             "rule": how, "landings_here": here})
        info[iso] = {"name": name, "tg_record": f.exists(), "international_cables": cabs}
        for d in months():
            live = [c for c in cabs if date.fromisoformat(c["in_service_from"]) <= d]
            n = len(live)
            st = "none" if n == 0 else ("single" if n == 1 else "multi")
            one_station = st == "multi" and len({lp for c in live for lp in c["landings_here"]}) == 1
            rows.append([iso, d.strftime("%Y-%m"), n, st, int(one_station), ";".join(c["id"] for c in live)])
    TAB.mkdir(parents=True, exist_ok=True)
    with open(TAB / "cable_panel.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["iso", "month", "n_international", "status", "one_station", "cables"])
        w.writerows(rows)
    (TAB / "cables_by_country.json").write_text(json.dumps(info, indent=1))
    summ = {}
    for iso in ISO:
        r = [x for x in rows if x[0] == iso]
        summ[iso] = f"{r[0][3]}({r[0][2]})->{r[-1][3]}({r[-1][2]})"
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
