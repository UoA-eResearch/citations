"""Build the district x month x indicator panel from the dashboard snapshot (plan.md section 0) and the G2 coverage file.

  python3 -I code/build_panel.py   -> data/panel.csv (git-ignored), data/missingness_surv.csv (presence only, for the
                                      synthetic check), results/tables/coverage.json, results/tables/cohorts.csv

Prints counts only (no outcome values), so it can run before the analysis is unblinded.
Outcome y = 100 * numerator / denominator; a cell is missing if either is masked ("<5") or the denominator is 0.
"""
import csv
import sys
from datetime import datetime, timezone
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN.parents[1] / "tools"))
from coverage import Coverage  # noqa: E402

DATA = RUN / "data"
TABLES = RUN / "results" / "tables"
TABLES.mkdir(parents=True, exist_ok=True)

# National Bowel Screening Programme go-live dates by DHB (info.health.nz programme page, checked 2026-12-05)
GO_LIVE = {
    "Hutt Valley": "2017-07-17", "Wairarapa": "2017-07-17", "Waitemata": "2018-01-01", "Southern": "2018-04-24",
    "Counties Manukau": "2018-07-10", "Nelson Marlborough": "2018-08-14", "Hawke's Bay": "2018-10-09",
    "Lakes": "2019-02-19", "Whanganui": "2019-10-22", "MidCentral": "2019-11-12", "Tairawhiti": "2020-08-31",
    "South Canterbury": "2020-10-20", "Canterbury": "2020-10-29", "Auckland": "2020-11-30", "Waikato": "2021-03-02",
    "Capital and Coast": "2021-04-13", "West Coast": "2021-05-31", "Taranaki": "2021-08-03", "Northland": "2021-11-02",
    "Bay of Plenty": "2022-05-03",
}
EXCLUDED = {"Waitemata"}            # Bowel Screening Pilot 2012-2017: screened throughout
# age-58 wave (H3): early = Northern region and South Island (from October 2025)
EARLY58 = {"Northland", "Waitemata", "Auckland", "Counties Manukau", "Canterbury", "Nelson Marlborough",
           "South Canterbury", "Southern", "West Coast"}
# age-56 wave (H4, prospective): from late September 2026
EARLY56 = {"Waitemata", "Auckland", "Counties Manukau", "Waikato", "Tairawhiti", "Wairarapa", "West Coast",
           "South Canterbury"}
MOD = {"Surveillance Colonoscopy": "surv", "Urgent Colonoscopy": "urg", "Non-urgent Colonoscopy": "nonurg",
       "CT": "ct", "MRI": "mri", "Angiography": "angio"}
WEIGHT_WINDOW = ("2015-01", "2017-06")   # before the first go-live


def month(ms):
    return datetime.fromtimestamp(int(ms) / 1000, tz=timezone.utc).strftime("%Y-%m")


def period(m):                          # 1 = 2015-01
    y, mo = map(int, m.split("-"))
    return (y - 2015) * 12 + mo


def num(v):
    v = (v or "").strip()
    if v in ("", "<5"):
        return None
    return float(v)


def main():
    rows = list(csv.DictReader(open(DATA / "diagnostic_extract.csv", newline="")))
    wl = {(r["District"], month(r["MONTH_YEAR"]), MOD[r["Modality"]]): r["Masked_Waitlist"]
          for r in csv.DictReader(open(DATA / "waitlist.csv", newline=""))}
    districts = sorted(GO_LIVE)
    ids = {d: i + 1 for i, d in enumerate(districts)}
    assert {r["District"] for r in rows} == set(districts), "district names differ from the go-live list"

    cells, status = {}, {}
    for r in rows:
        k = (r["District"], month(r["MONTH_YEAR"]), MOD[r["Modality"]])
        assert k not in cells, f"duplicate cell {k}"
        n_, d_ = num(r["Masked_Numerator"]), num(r["Masked_Denominator"])
        if r["Masked_Numerator"] == "<5" or r["Masked_Denominator"] == "<5":
            y, st = None, "missing: masked"
        elif d_ == 0:
            y, st = None, "missing: zero denominator"
        else:
            assert n_ is not None and d_ is not None and 0 <= n_ <= d_, f"numerator/denominator check failed at {k}"
            y, st = 100.0 * n_ / d_, "ok"
        cells[k] = (n_, d_, y)
        status[k] = st

    months = sorted({k[1] for k in cells})
    # fixed weights: mean denominator of the same indicator over the pre-go-live window
    w = {}
    for d in districts:
        for m_ in MOD.values():
            dens = [cells[(d, mo, m_)][1] for mo in months if WEIGHT_WINDOW[0] <= mo <= WEIGHT_WINDOW[1]
                    and (d, mo, m_) in cells and cells[(d, mo, m_)][1] is not None]
            w[(d, m_)] = sum(dens) / len(dens) if dens else None

    with open(DATA / "panel.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["district", "id", "month", "t", "indicator", "num", "den", "y", "status", "g_month", "g",
                      "excluded", "w", "early58", "early56", "waitlist"])
        for (d, mo, m_), (n_, d_, y) in sorted(cells.items()):
            gm = GO_LIVE[d][:7]
            wv = wl.get((d, mo, m_), "")
            out.writerow([d, ids[d], mo, period(mo), m_, "" if n_ is None else n_, "" if d_ is None else d_,
                          "" if y is None else f"{y:.6f}", status[(d, mo, m_)], gm, period(gm),
                          int(d in EXCLUDED), "" if w[(d, m_)] is None else f"{w[(d, m_)]:.4f}",
                          int(d in EARLY58), int(d in EARLY56), "" if wv in ("", "<5") else wv])

    # presence-only missingness pattern of the primary indicator, for the synthetic check
    with open(DATA / "missingness_surv.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["district", "t", "present"])
        for d in districts:
            for mo in months:
                out.writerow([d, period(mo), int(status.get((d, mo, "surv")) == "ok")])

    with open(TABLES / "cohorts.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["district", "go_live", "cohort_month", "g", "excluded", "early58", "early56"])
        for d in sorted(districts, key=lambda x: GO_LIVE[x]):
            out.writerow([d, GO_LIVE[d], GO_LIVE[d][:7], period(GO_LIVE[d][:7]), int(d in EXCLUDED),
                          int(d in EARLY58), int(d in EARLY56)])

    # G2: one stage per indicator; a cell is ok, or dropped as masked / zero (no fallback values exist)
    cov_path = TABLES / "coverage.json"
    if cov_path.exists():
        cov_path.unlink()
    for m_ in ("surv", "urg", "nonurg", "ct", "mri"):
        cov = Coverage(f"cells {m_} (all 20 districts, {months[0]} to {months[-1]})", cov_path, allowed=())
        for d in districts:
            for mo in months:
                u = (d, mo)
                cov.attempt(u)
                st = status.get((d, mo, m_), "missing: no row")
                cov.ok(u) if st == "ok" else cov.drop(u, st)
        cov.save()
    n_w = sum(1 for d in districts if w[(d, "surv")] is not None)
    print(f"panel: {len(cells)} cells, {len(districts)} districts, {len(months)} months ({months[0]} to {months[-1]});"
          f" surveillance weights available for {n_w} of {len(districts)} districts")


if __name__ == "__main__":
    main()
