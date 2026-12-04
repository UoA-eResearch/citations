"""Daily energy inflow (GWh/day) for the nine controlled lakes and the NZ / SI / NI totals (plan.md section 0).

  venv/bin/python -I code/build_series.py   -> data/energy_daily.csv, data/quality_daily.csv,
                                               results/tables/specific_energy.csv, results/tables/coverage.json
Prints counts only (no flow or energy values).
"""
import csv
import sys
from datetime import date, timedelta
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN.parents[1] / "tools"))
from coverage import Coverage  # noqa: E402

RAW = RUN / "data" / "raw"
FLOWS = RAW / "2_Flows_20251231"
SE_FILE = RAW / "1_InfrastructureAndHydroConstraintAttributes" / "DerivedSeriesForStorageCapacityAndSpecificEnergy" / \
    "20251231_EnergyStorageCapacity(DerivedForScheme).csv"
# lake code -> (flow file prefix, specific-energy SiteCode, island)
LAKES = {"TPO": ("NI_TPO_Natural_LakeTaupo_Inflow", "TPO", "NI"),
         "WKA": ("NI_WKA_Natural_LakeWaikaremoana_Inflow", "WKA", "NI"),
         "TEK": ("SI_TEK_Natural_LakeTekapo_Inflow", "TKA", "SI"),
         "PKI": ("SI_PKI_Natural_LakePukaki_Inflow", "PKI", "SI"),
         "OHU": ("SI_OHU_Natural_LakeOhau_Inflow", "OHA", "SI"),
         "HWE": ("SI_HWE_Natural_LakeHawea_Inflow", "HWE", "SI"),
         "WAN": ("SI_WAN_Natural_LakeWanaka_Outflow", "WAN", "SI"),
         "TAU": ("SI_TAU_Natural_LakeTeAnau_Inflow", "TAU", "SI"),
         "MAN": ("SI_MAN_Natural_LakeManapouri(NoMararoaSpill)_Inflow", "MAN", "SI")}
START, END = date(1931, 7, 1), date(2025, 12, 31)
M3S_TO_MM3_PER_DAY = 0.0864


def specific_energy():
    """GWh per Mm3 for each SiteCode at its latest dated row (today's configuration)."""
    best = {}
    for r in csv.DictReader(open(SE_FILE, newline="", encoding="utf-8-sig")):
        try:
            mm = float(r["ActiveStorageCapacityScheme_MillionCubicMeters"])
            gwh = float(r["ActiveStorageCapacityScheme_GigaWattHours"])
        except (TypeError, ValueError):
            continue
        if mm > 0 and (r["SiteCode"] not in best or r["Date"] >= best[r["SiteCode"]][0]):
            best[r["SiteCode"]] = (r["Date"], gwh / mm)
    return best


def main():
    se = specific_energy()
    days = [START + timedelta(n) for n in range((END - START).days + 1)]
    flows, qual = {}, {}
    cov_path = RUN / "results" / "tables" / "coverage.json"
    if cov_path.exists():
        cov_path.unlink()
    cov = Coverage("lake-days (9 lakes x 1931-07-01..2025-12-31)", cov_path, allowed=())
    for k, (prefix, site, _) in LAKES.items():
        files = sorted(FLOWS.glob(prefix + "_*.csv"))
        assert len(files) == 1, (k, files)
        d, q = {}, {}
        for r in csv.DictReader(open(files[0], newline="", encoding="utf-8-sig")):
            day = date.fromisoformat(r["Date"])
            assert day not in d, f"duplicate day {k} {day}"
            v = r["Flow (m³/s)"].strip()
            d[day] = float(v) if v not in ("", "NA", "NaN") else None
            q[day] = r["QualityCode"].strip()
        for day in days:
            u = f"{k} {day}"
            cov.attempt(u)
            v = d.get(day)
            if v is None or q.get(day) == "100":
                cov.drop(u, "missing")
            elif v < 0:
                cov.drop(u, "negative flow")
            else:
                cov.ok(u)
        flows[k], qual[k] = d, q
        assert site in se, f"no specific energy for {site}"
    cov.save()

    with open(RUN / "results" / "tables" / "specific_energy.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["lake", "site_code", "island", "as_of", "gwh_per_mm3"])
        for k, (_, site, isl) in LAKES.items():
            w.writerow([k, site, isl, se[site][0], f"{se[site][1]:.6f}"])

    n_missing = 0
    with open(RUN / "data" / "energy_daily.csv", "w", newline="") as f, \
            open(RUN / "data" / "quality_daily.csv", "w", newline="") as g:
        w, wq = csv.writer(f), csv.writer(g)
        w.writerow(["date"] + list(LAKES) + ["NZ", "SI", "NI"])
        wq.writerow(["date"] + list(LAKES))
        for day in days:
            e = {}
            for k, (_, site, _) in LAKES.items():
                v = flows[k].get(day)
                e[k] = None if (v is None or v < 0 or qual[k].get(day) == "100") else v * M3S_TO_MM3_PER_DAY * se[site][1]
            tot = {reg: (None if any(e[k] is None for k in LAKES if reg == "NZ" or LAKES[k][2] == reg)
                         else sum(e[k] for k in LAKES if reg == "NZ" or LAKES[k][2] == reg)) for reg in ("NZ", "SI", "NI")}
            n_missing += tot["NZ"] is None
            w.writerow([day.isoformat()] + ["" if e[k] is None else f"{e[k]:.6f}" for k in LAKES] +
                       ["" if tot[r] is None else f"{tot[r]:.6f}" for r in ("NZ", "SI", "NI")])
            wq.writerow([day.isoformat()] + [qual[k].get(day, "") for k in LAKES])
    codes = {k: sorted(set(qual[k].values())) for k in LAKES}
    print(f"{len(days)} days x {len(LAKES)} lakes; NZ days with a missing lake: {n_missing}; quality codes: {codes}")


if __name__ == "__main__":
    main()
