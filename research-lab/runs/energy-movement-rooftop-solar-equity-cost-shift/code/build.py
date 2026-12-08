"""Build the SA2 and EDB tables for the rooftop-solar equity and cost-shift study (plan.md section 0, D1).

  venv/bin/python -I code/build.py pilot   -> parser pilot on DY2021 (all EDBs) and DY2024 (The Lines Company)
  venv/bin/python -I code/build.py full    -> results/tables/{sa2_covariates.csv, solar_sa2.csv, edb_*.csv,
                                              build_summary.json}, G2 stages in coverage.json

The SA2 covariates and the solar counts are written to separate files; analyse.py joins them.
"""
import csv
import json
import re
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import openpyxl
import pandas as pd

RUN = Path(__file__).resolve().parent.parent
RAW = RUN / "data" / "raw"
TAB = RUN / "results" / "tables"
sys.path.insert(0, str(RUN.parent.parent / "tools"))
from coverage import Coverage  # noqa: E402

STREET = RAW / "snapshots" / "SolarInstallationsByStreet_20261205T1841Z.csv"
REGION = RAW / "snapshots" / "SolarInstallationsByRegion_20261205T1841Z.csv"
PARQUET = RAW / "comcom" / "EDB_ID_Full_2026-09-01.parquet"
GPKG = RAW / "comcom" / "EDB_ID_zone_substations_geospatial_2026.09.1.gpkg"
COV = TAB / "coverage.json"

# plan.md section 5 item 4
REGION_EDB = {
    "Auckland (Vector)": "Vector Lines", "Waitemata (Vector)": "Vector Lines",
    "Dunedin (Aurora Energy)": "Aurora Energy", "Central Otago (Aurora Energy)": "Aurora Energy",
    "Queenstown (Aurora Energy)": "Aurora Energy",
    "Otago (OtagoNet)": "OtagoNet", "Frankton (Lakelands)": "OtagoNet",
    "Hawke's Bay (Unison Networks)": "Unison Networks", "Rotorua (Unison Networks)": "Unison Networks",
    "Taupō (Unison Networks)": "Unison Networks",
    "Manawatū (Powerco)": "Powerco", "Taranaki (Powerco)": "Powerco", "Tauranga (Powerco)": "Powerco",
    "Thames Valley (Powerco)": "Powerco", "Wairarapa (Powerco)": "Powerco", "Whanganui (Powerco)": "Powerco",
    "Tairāwhiti and Wairoa (Firstlight Network)": "Firstlight Network",
    "Ashburton (Electricity Ashburton)": "EA Networks", "Counties (Counties Power)": "Counties Energy",
    "Eastern Bay of Plenty (Horizon Energy)": "Horizon Networks",
    "Bay of Islands (Top Energy)": "Top Energy", "Buller (Buller Electricity)": "Buller Electricity",
    "Central Canterbury (Orion New Zealand)": "Orion NZ", "Central Hawke's Bay (Centralines)": "Centralines",
    "Invercargill (Electricity Invercargill)": "Electricity Invercargill",
    "King Country (The Lines Company)": "The Lines Company", "Kāpiti and Horowhenua (Electra)": "Electra",
    "Marlborough (Marlborough Lines)": "Marlborough Lines", "Nelson (Nelson Electricity)": "Nelson Electricity",
    "North Canterbury (MainPower NZ)": "MainPower NZ", "South Canterbury (Alpine Energy)": "Alpine Energy",
    "Southern Hawke's Bay (Scanpower)": "Scanpower", "Southland (The Power Company)": "The Power Company",
    "Tasman (Network Tasman)": "Network Tasman", "Waikato (WEL Networks)": "WEL Networks",
    "Waipa (Waipa Networks)": "Waipa Networks", "Waitaki (Network Waitaki)": "Network Waitaki",
    "Wellington (Wellington Electricity)": "Wellington Electricity", "West Coast (Westpower)": "Westpower",
    "Whangārei and Kaipara (Northpower)": "Northpower",
}
TA_EDB_OVERRIDE = {"Nelson City": "Nelson Electricity", "Tararua District": "Scanpower"}
EXCL = re.compile(r"export|inject|generat|credit|rebate", re.I)
NEW_REV = "Total line charge revenue (distribution and transmission)"
NEW_DIST = "Distribution line charge revenue"
NEW_QTY = "Distribution billed quantity|"


# ----------------------------------------------------------------------------------------------- classifier
def group_type(label):
    return label.split(" - ")[0].strip() if " - " in label else label.strip()


def is_residential(edb, label, strict=False):
    if not isinstance(label, str) or label.strip() == "" or label == "Consumer totals":
        return False
    t = group_type(label)
    if edb == "Electra" and t == "All":
        return True
    if strict:
        return t.lower() in ("residential", "domestic", "low user")
    return bool(re.match(r"^(residential|domestic)", t, re.I) or re.search(r"low user", t, re.I))


# ----------------------------------------------------------------------------------------------- Schedule 8
def load_s8(years):
    cols = ["edb", "network", "disc_yr", "obs_yr", "section", "category", "sub_category", "description", "units",
            "value", "version", "sch_ref"]
    df = pd.read_parquet(PARQUET, columns=cols)
    df = df[df.section.astype(str).str.startswith("8(") & df.disc_yr.isin(years)]
    # D2: five EDBs also report each sub-network (Aurora, OtagoNet, Powerco, Unison, Vector); keep the "All" rows
    df = df[df.network == "All"]
    df = df[df.obs_yr.isna() | (df.obs_yr == df.disc_yr)]
    vmax = df.groupby(["edb", "disc_yr"]).version.transform("max")  # latest version per EDB and year
    df = df[df.version == vmax]
    # D2: the parquet repeats some rows exactly (e.g. Vector DY2021 ICP counts); drop exact repeats
    # (Vector repeats whole groups under a second table reference, so sch_ref is not part of the key)
    df = df.drop_duplicates(["edb", "disc_yr", "section", "category", "sub_category", "description", "units",
                             "value"]).copy()
    return df


def pick(df, mask):
    """Boolean row selection that also works when the frame is empty."""
    return df[np.asarray(list(mask), dtype=bool)] if len(df) else df


def code_of(label):
    """Price-category code after the first ' - ', without a trailing parenthesis such as '(RES)' (D2)."""
    if not (isinstance(label, str) and " - " in label):
        return None
    return re.sub(r"\s*\([^)]*\)\s*$", "", label.split(" - ", 1)[1]).strip()


_RES_CODES = {}


def residential_codes_2025():
    """D2: price-category codes of the DY2025 residential groups, per EDB (labels only, used for older years)."""
    if not _RES_CODES:
        d = pd.read_parquet(PARQUET, columns=["edb", "network", "disc_yr", "section", "sub_category"])
        d = d[d.section.astype(str).str.startswith("8(") & (d.disc_yr == 2025) & (d.network == "All")]
        for e, g in d.groupby("edb"):
            _RES_CODES[e] = {code_of(x) for x in g.sub_category.dropna().unique() if is_residential(e, x)}
    return _RES_CODES


def is_residential_any_year(edb, label, yr, strict=False):
    if yr == 2025 or yr == 2026:
        return is_residential(edb, label, strict)
    if not isinstance(label, str) or label == "Consumer totals":
        return False
    if edb == "Electra":  # D2: old Electra labels are all "All - <name>"
        return label.startswith("All - ") and not re.search(r"industrial|light", label, re.I)
    return code_of(label) in residential_codes_2025().get(edb, set()) or bool(re.search(r"resid|domes|low user", label, re.I))


def unit_text(desc, new):
    if "|" not in desc:
        return ""
    return desc.split("|", 1)[1] if new else desc.rsplit("|", 1)[1]


def kind(desc, new):
    """energy / fixed / unclassified for a component-level revenue row (D2)."""
    u = unit_text(desc, new).strip()
    # D8 (after the results, from the review): new-template unit text is "<component label> | <EDB-defined text>".
    # Classify by the component label; read the EDB-defined text only when the label is "Other charge ...". (Network
    # Waitaki's daily fixed charge carries "... revenue after discount" as its EDB text and was left unclassified.)
    if new and " | " in u and not u.split(" | ", 1)[0].strip().lower().startswith("other charge"):
        u = u.split(" | ", 1)[0]
    u = u.strip().lower()
    name = desc.split("|", 1)[0]
    if EXCL.search(u) or EXCL.search(name):
        return "excluded"
    if "kwh" in u or "mwh" in u:
        return "energy"
    if re.fullmatch(r"[-+0-9.eE]+", u):  # D2: some old filings put the price where the unit belongs
        if re.search(r"reactive", name, re.I):
            return "excluded"
        if re.search(r"supply|daily|fixed|transformer|demand|capacity|streetlight|contract|connection|kva|lamp", name, re.I):
            return "fixed"
        return "energy"
    if u in ("", "na", "n/a", "$", "$000") or "discount" in u:
        return "unclassified"
    return "fixed"


def edb_year(df, edb, yr, strict=False):
    """Residential variable line-charge rate ($/kWh) = variable component revenue / energy delivered (D2)."""
    d = df[(df.edb == edb) & (df.disc_yr == yr)]
    res = pick(d, (is_residential_any_year(edb, g, yr, strict) for g in d.sub_category))
    groups = sorted(res.sub_category.unique())
    desc = res.description.astype(str)
    sec_i = res.section.str.startswith("8(i)")
    sec_ii = res.section.str.startswith("8(ii)")
    out = dict(edb=edb, year=int(yr), n_groups=len(groups), groups=" ; ".join(groups))
    icp = res[sec_i & (desc == "Average no. of ICPs in disclosure year")].value.sum()
    mwh = res[sec_i & (desc == "Energy delivered to ICPs in disclosure year (MWh)")].value.sum()
    tot = res[sec_ii & (desc == "Total line charge revenue in disclosure year")].value.sum() * 1000
    dist_tot = res[sec_ii & (desc == "Total distribution line charge revenue")].value.sum() * 1000
    out.update(n_icp=float(icp), energy_kwh=float(mwh) * 1000, rev_total_groups=float(tot), rev_dist_groups=float(dist_tot))
    has_new_rev = d.description.astype(str).str.startswith(NEW_REV).any()
    has_new_lbl = d.description.astype(str).str.contains(r"billed quantity\|", regex=True).any()
    new = bool(has_new_rev or has_new_lbl)
    out["template"] = "new" if new else "old"

    def split(rows):
        k = pd.Series([kind(x, new) for x in rows.description], index=rows.index, dtype=object)
        v = rows.value * 1000
        e, f, u = v[k == "energy"].sum(), v[k == "fixed"].sum(), v[k == "unclassified"].sum()
        var = e + (u * e / (e + f) if (e + f) else 0.0)
        return var, float(v[k != "excluded"].sum()), float(u)

    comp_rows = res[sec_ii & desc.str.contains(r"\|", regex=True)]
    if new and has_new_rev:
        tot_rows = pick(comp_rows, (x.startswith(NEW_REV) for x in comp_rows.description))
        dist_rows = pick(comp_rows, (x.startswith(NEW_DIST) for x in comp_rows.description))
    elif new:  # labels of the new kind but no combined rows: distribution plus transmission
        tot_rows = pick(comp_rows, (x.startswith(NEW_DIST) or x.startswith("Transmission line charge revenue")
                                    for x in comp_rows.description))
        dist_rows = pick(comp_rows, (x.startswith(NEW_DIST) for x in comp_rows.description))
    else:
        tot_rows = comp_rows[comp_rows.section.str.endswith("2")]
        dist_rows = None
    var, comp_all, unc = split(tot_rows)
    vard = split(dist_rows)[0] if dist_rows is not None else (var * dist_tot / tot if tot else np.nan)
    out["share_rule"] = "D2"
    if new:
        # D5: in DY2025 the combined "(distribution and transmission)" rows are in $ for some EDBs and $000 for others,
        # and "[Discounts]" rows are netted into the group total by some EDBs and memo items for others. The energy
        # share comes from the plain distribution and transmission component rows (prefix exactly as below; every
        # discount or other variant prefix is left out, i.e. shared pro rata) and is applied to the group totals.
        pre = comp_rows.description.str.split("|", n=1).str[0]
        dt = comp_rows[pre.isin(["Distribution line charge revenue", "Transmission line charge revenue"])]
        dd = comp_rows[pre == "Distribution line charge revenue"]

        def shares(rows):
            k = pd.Series([kind(x, new) for x in rows.description], index=rows.index, dtype=object)
            e, f = rows.value[k == "energy"].sum(), rows.value[k == "fixed"].sum()
            return (e / (e + f) if (e + f) > 0 else np.nan), float(rows.value[k != "excluded"].sum())
        sh, raw = shares(dt)
        shd, _ = shares(dd)
        if sh == sh:
            var = sh * tot
            vard = shd * dist_tot if shd == shd else np.nan
            comp_all = raw * 1000
            out["share_rule"] = "D5"
            out["energy_share"] = float(sh)
    out.update(var_rev_total=float(var), var_rev_dist=float(vard), comp_rev_all=comp_all, unclassified_rev=unc)
    out["r_total"] = var / out["energy_kwh"] if out["energy_kwh"] > 0 else np.nan
    out["r_dist"] = vard / out["energy_kwh"] if out["energy_kwh"] > 0 else np.nan
    out["comp_to_group_revenue"] = comp_all / tot if tot else np.nan
    return out


def pilot():
    df = load_s8([2021, 2024])
    rows = [edb_year(df, e, 2021) for e in sorted(df.edb.unique())]
    rows.append(edb_year(df, "The Lines Company", 2024))
    p = pd.DataFrame(rows)
    pd.set_option("display.width", 220)
    print(p[["edb", "year", "template", "n_groups", "n_icp", "r_total", "r_dist", "comp_to_group_revenue"]].round(4).to_string())
    a = p[p.year == 2021]
    ok_groups = (a.n_groups > 0).all()
    ok_rate = a.r_total.between(0.01, 0.30).all() and p[p.year == 2024].r_total.between(0.01, 0.30).all()
    nat = a.n_icp.sum()
    recon = a.comp_to_group_revenue.between(0.95, 1.05).sum()
    tlc = p[p.year == 2024].comp_to_group_revenue.between(0.95, 1.05).all()
    checks = dict(groups_in_all_29=bool(ok_groups), rates_in_range=bool(ok_rate), national_res_icps=float(nat),
                  national_in_range=bool(1.6e6 <= nat <= 2.1e6), recon_within_5pct_edbs=int(recon),
                  recon_ok=bool(recon >= 25), tlc_2024_recon_ok=bool(tlc))
    print(json.dumps(checks, indent=1))
    p.to_csv(TAB / "pilot_s8_dy2021_dy2024.csv", index=False)
    (TAB / "pilot_checks.json").write_text(json.dumps(checks, indent=1))


# ----------------------------------------------------------------------------------------------- SA2 side
def read_xlsx(path, sheet=0):
    ws = openpyxl.load_workbook(path, read_only=True).worksheets[sheet]
    it = ws.iter_rows(values_only=True)
    head = next(it)
    return pd.DataFrame([r for r in it if r and r[0] is not None], columns=head)


def geo(stem):
    parts = [gpd.read_file(p) for p in sorted(RAW.glob(f"{stem}_off*.geojson"))]
    return pd.concat(parts, ignore_index=True)


def attrs(stem):
    g = geo(stem)
    return pd.DataFrame(g.drop(columns="geometry", errors="ignore"))


def num(s):
    v = pd.to_numeric(s, errors="coerce")
    return v.where(v >= 0)


def largest_overlap(left, right, key_l, key_r):
    inter = gpd.overlay(left[[key_l, "geometry"]], right[[key_r, "geometry"]], how="intersection", keep_geom_type=True)
    inter["a"] = inter.area
    best = inter.sort_values("a", ascending=False).drop_duplicates(key_l)
    return best.set_index(key_l)[key_r]


def sa2_covariates(cov_geo):
    dep = read_xlsx(RAW / "nzdep" / "NZDep2023_WgtAvSA2.xlsx")
    dep = pd.DataFrame({"sa2": dep["SA22023_code"].astype(int).astype(str),
                        "decile": pd.to_numeric(dep["SA2_average_NZDep2023"], errors="coerce"),
                        "dep_score": pd.to_numeric(dep["SA2_average_NZDep2023_score"], errors="coerce")})
    sa1 = read_xlsx(RAW / "nzdep" / "NZDep2023_SA1_withHigherGeo.xlsx")
    sa1 = pd.DataFrame({"sa2": sa1["SA22023_code"].astype(int).astype(str),
                        "pop": pd.to_numeric(sa1["URPopnSA1_2023"], errors="coerce").fillna(0),
                        "ta": sa1["TA2023_name"].astype(str)})
    pop = sa1.groupby("sa2")["pop"].sum()
    ta = (sa1.assign(w=sa1["pop"] + 1e-9).groupby(["sa2", "ta"]).w.sum().reset_index()
          .sort_values("w", ascending=False).drop_duplicates("sa2").set_index("sa2").ta)
    ten = attrs("census/tenure_sa2")
    hh = attrs("census/households_sa2")
    dw = attrs("census/dwelling_type_sa2")
    cen = pd.DataFrame({"sa2": ten["SA22023_V1_00"].astype(str), "owned": num(ten["VAR_1_17"]),
                        "tenure_stated": num(ten["VAR_1_21"])}).set_index("sa2")
    cen = cen.join(pd.DataFrame({"sa2": hh["SA22023_V1_00"].astype(str), "households": num(hh["VAR_4_3"])}).set_index("sa2"),
                   how="outer")
    cen = cen.join(pd.DataFrame({"sa2": dw["SA22023_V1_00"].astype(str), "private_dw": num(dw["VAR_3_80"]),
                                 "separate_house": num(dw["VAR_3_82"])}).set_index("sa2"), how="outer")
    sa2g = geo("sa2/sa2_2023").set_crs(2193, allow_override=True)
    sa2g["sa2"] = sa2g["SA22023_V1_00"].astype(str)
    sa2g["geometry"] = sa2g.geometry.make_valid()
    ur = geo("sa2/ur2023").set_crs(2193, allow_override=True)
    ur["geometry"] = ur.geometry.make_valid()
    ur = ur[~ur["IUR2023_V1_00_NAME"].str.contains("water|inlet|oceanic", case=False, na=False)]
    urmap = {"major urban area": "major urban", "large urban area": "large urban", "medium urban area": "medium urban",
             "small urban area": "small urban", "rural settlement": "rural settlement", "rural other": "rural other"}
    ur["ur_class"] = ur["IUR2023_V1_00_NAME"].str.lower().map(urmap)
    ur_of = largest_overlap(sa2g, ur, "sa2", "ur_class")
    pol = gpd.read_file(GPKG, layer="substation_polygon").set_crs(2193, allow_override=True)
    pol["geometry"] = pol.geometry.make_valid()
    pol = pol[pol.geometry.geom_type.isin(["Polygon", "MultiPolygon", "GeometryCollection"])]
    edb_of = largest_overlap(sa2g, pol, "sa2", "edb")
    yf = RAW / "pvgis" / "yields.csv"
    if yf.exists():
        pts = pd.read_csv(yf, dtype={"sa2": str}, keep_default_na=False)
        pts["e_y"] = pd.to_numeric(pts["e_y"], errors="coerce")
    else:  # covariates mode before the PVGIS fetch ends (the synthetic check needs no yields)
        pts = pd.DataFrame({"sa2": pd.Series(dtype=str), "e_y": [], "lat": [], "lon": []})
    t = pd.DataFrame({"sa2": sa2g.sa2, "name": sa2g["SA22023_V1_00_NAME_ASCII"]}).set_index("sa2")
    t = t.join(dep.set_index("sa2")).join(pop.rename("pop")).join(ta.rename("ta")).join(cen)
    t["ur_class"] = ur_of
    t["edb_polygon"] = edb_of
    t["edb"] = [TA_EDB_OVERRIDE.get(a, b) for a, b in zip(t.ta, t.edb_polygon)]
    t = t.join(pts.set_index("sa2")[["e_y", "lat", "lon"]])
    t["quintile"] = np.ceil(t.decile / 2)
    t["owned_share"] = t.owned / t.tenure_stated
    t["sep_house_share"] = t.separate_house / t.private_dw
    cov = Coverage("sa2_covariates", COV)
    for s, r in t.iterrows():
        cov.attempt(s)
        if pd.isna(r.decile):
            cov.drop(s, "no NZDep2023 decile")
        elif not (r.households >= 1):
            cov.drop(s, "no households")
        elif pd.isna(r.ta) or pd.isna(r.ur_class):
            cov.drop(s, "no TA or urban-rural class")
        else:
            cov.ok(s)
    cov.save()
    cg = Coverage("sa2_to_edb_and_yield", COV, allowed=("TA rule (Nelson City or Tararua)",))
    for s, r in t.iterrows():
        cg.attempt(s)
        if pd.isna(r.edb):
            cg.drop(s, "no EDB polygon overlap")
        elif pd.isna(r.e_y):
            cg.drop(s, "no PVGIS yield")
        elif r.ta in TA_EDB_OVERRIDE:
            cg.fallback(s, "TA rule (Nelson City or Tararua)")
        else:
            cg.ok(s)
    cg.save()
    t.reset_index().to_csv(TAB / "sa2_covariates.csv", index=False)
    return t


def solar_sa2(unit_of):
    """Residential street rows summed to harmonised units (D4). unit_of maps a 2018 or 2023 SA2 code to a unit."""
    reg = list(csv.DictReader(open(REGION, encoding="utf-8-sig")))
    nz_res = float(next(r["ICPs"] for r in reg if r["RegionType"] == "NZ" and r["MarketSegment"] == "Res"))
    rows = list(csv.DictReader(open(STREET, encoding="utf-8-sig")))
    cov = Coverage("street_rows_res", COV)
    keep = []
    for k, r in enumerate(rows):
        if r["MarketSegment"] != "Res":
            continue
        cov.attempt(k)
        code = (r["StatisticalArea2Code"] or "").strip()
        if not code:
            cov.drop(k, "no SA2 code")
            continue
        if code not in unit_of:
            cov.drop(k, "SA2 code in neither the 2018 nor the 2023 boundaries")
            continue
        code = unit_of[code]
        v = r["ICPs"].strip()
        try:
            kw = float(r["GenerationCapacityKilowattsAvg"])
        except ValueError:
            kw = np.nan
        if v == "3 or less":
            keep.append((code, None, kw))
        else:
            try:
                keep.append((code, float(v), kw))
            except ValueError:
                cov.drop(k, f"unreadable ICPs value")
                continue
        cov.ok(k)
    cov.save()
    df = pd.DataFrame(keep, columns=["sa2", "known", "kw"])
    sup = df.known.isna()
    known_total = df.known.sum()
    # rows dropped above still hold installations; the calibration uses every Res row nationally
    all_known = sum(float(r["ICPs"]) for r in rows if r["MarketSegment"] == "Res" and r["ICPs"].strip() not in ("3 or less", ""))
    all_sup = sum(1 for r in rows if r["MarketSegment"] == "Res" and r["ICPs"].strip() == "3 or less")
    m = (nz_res - all_known) / all_sup
    calib_ok = 1 <= m <= 3
    out = {}
    for name, val in (("lower", 1.0), ("mid", 2.0), ("upper", 3.0), ("calib", m)):
        c = df.known.where(~sup, val)
        out[name] = c.groupby(df.sa2).sum()
        if name == "mid":
            out["kw_mid"] = (c * df.kw).groupby(df.sa2).sum() / c.where(df.kw.notna()).groupby(df.sa2).sum()
    s = pd.DataFrame(out)
    s["n_rows"] = df.groupby("sa2").size()
    s["n_suppressed"] = sup.groupby(df.sa2).sum()
    summary = dict(nz_res_total=nz_res, street_known_total_all=all_known, street_suppressed_rows_all=all_sup,
                   lower_sum_all=all_known + all_sup, upper_sum_all=all_known + 3 * all_sup,
                   nz_total_within_bounds=bool(all_known + all_sup <= nz_res <= all_known + 3 * all_sup),
                   calibrated_m=m, calibrated_used=bool(calib_ok), known_total_kept=float(known_total),
                   suppressed_rows_kept=int(sup.sum()))
    if not calib_ok:
        s = s.drop(columns="calib")
    s.reset_index().rename(columns={"index": "sa2"}).to_csv(TAB / "solar_sa2.csv", index=False)
    return summary


# ----------------------------------------------------------------------------------------------- D4 units
def harmonise(t):
    """Harmonised SA2 units (D4): connected components of 2018 and 2023 SA2s whose polygons overlap by at least 5%
    of either polygon's area. Returns (unit table with the covariate columns, code -> unit map)."""
    g23 = geo("sa2/sa2_2023").set_crs(2193, allow_override=True)
    g23["code"] = "23:" + g23["SA22023_V1_00"].astype(str)
    g18 = geo("sa2/sa2_2018").set_crs(2193, allow_override=True)
    g18["code"] = "18:" + g18["SA22018_V1_00"].astype(str)
    for g in (g23, g18):
        g["geometry"] = g.geometry.make_valid()
        g["area"] = g.area
    inter = gpd.overlay(g23[["code", "area", "geometry"]], g18[["code", "area", "geometry"]], how="intersection",
                        keep_geom_type=True)
    inter["a"] = inter.area
    edges = inter[(inter.a >= 0.05 * inter.area_1) | (inter.a >= 0.05 * inter.area_2)][["code_1", "code_2"]]
    parent = {c: c for c in list(g23.code) + list(g18.code)}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a_, b_ in edges.itertuples(index=False):
        ra, rb = find(a_), find(b_)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)
    comp = {}
    for c in parent:
        comp.setdefault(find(c), []).append(c)
    unit_of, members = {}, {}
    for root, cs in comp.items():
        m23 = sorted(c[3:] for c in cs if c.startswith("23:"))
        uid = "U" + (m23[0] if m23 else sorted(c[3:] for c in cs)[0])
        members[uid] = m23
        for c in cs:
            unit_of[c[3:]] = uid
    # unit covariates from the 2023 members
    cuts = t.dropna(subset=["decile", "dep_score"]).groupby("decile").dep_score.min().sort_index()
    rows = []
    for uid, m23 in members.items():
        sub = t.loc[[c for c in m23 if c in t.index]]
        if sub.empty:
            continue
        r = dict(sa2=uid, n_members=len(sub), members=";".join(sub.index), name=" + ".join(sub.name.astype(str))[:200])
        for c in ("pop", "households", "owned", "tenure_stated", "private_dw", "separate_house"):
            r[c] = sub[c].sum(min_count=1)
        d = sub.dropna(subset=["dep_score"])
        if len(sub) == 1:
            r["decile"], r["dep_score"] = sub.decile.iloc[0], sub.dep_score.iloc[0]
        elif len(d):
            w = d["pop"].fillna(0) + 1e-9
            r["dep_score"] = float(np.average(d.dep_score, weights=w))
            r["decile"] = float(cuts[cuts <= r["dep_score"]].index.max()) if (cuts <= r["dep_score"]).any() else 1.0
        else:
            r["decile"], r["dep_score"] = np.nan, np.nan
        tw = sub.assign(w=sub["pop"].fillna(0) + 1e-9).groupby("ta").w.sum()
        r["ta"] = tw.idxmax() if len(tw) else np.nan
        hh = sub.households.fillna(0)
        r["ur_class"] = sub.ur_class.loc[hh.idxmax()] if hh.notna().any() else np.nan
        r["edb"] = sub.edb.loc[hh.idxmax()] if hh.notna().any() else np.nan
        e = sub.dropna(subset=["e_y"])
        r["e_y"] = float(np.average(e.e_y, weights=e.households.fillna(0) + 1e-9)) if len(e) else np.nan
        rows.append(r)
    u = pd.DataFrame(rows).set_index("sa2")
    u["quintile"] = np.ceil(u.decile / 2)
    u["owned_share"] = u.owned / u.tenure_stated
    u["sep_house_share"] = u.separate_house / u.private_dw
    cov = Coverage("harmonised_units", COV)
    for uid, r in u.iterrows():
        cov.attempt(uid)
        if pd.isna(r.decile):
            cov.drop(uid, "no NZDep2023 decile")
        elif not (r.households >= 1):
            cov.drop(uid, "no households")
        elif pd.isna(r.ta) or pd.isna(r.ur_class):
            cov.drop(uid, "no TA or urban-rural class")
        else:
            cov.ok(uid)
    cov.save()
    u.reset_index().to_csv(TAB / "sa2_covariates_units.csv", index=False)
    pd.DataFrame(sorted(unit_of.items()), columns=["code", "unit"]).to_csv(TAB / "sa2_unit_concordance.csv", index=False)
    print(f"harmonised units: {len(u)} (from {len(g23)} SA2 2023 and {len(g18)} SA2 2018); "
          f"multi-member units {int((u.n_members > 1).sum())}", flush=True)
    return u, unit_of


# ----------------------------------------------------------------------------------------------- EDB side
def edb_tables(t):
    reg = list(csv.DictReader(open(REGION, encoding="utf-8-sig")))
    nwk = [r for r in reg if r["RegionType"] == "NWK_REPORTING_REGION" and r["MarketSegment"] == "Res"]
    cov = Coverage("network_regions", COV)
    agg = {}
    for r in nwk:
        cov.attempt(r["Region"])
        e = REGION_EDB.get(r["Region"])
        if e is None:
            cov.drop(r["Region"], "region not in map")
            continue
        a = agg.setdefault(e, dict(S=0.0, K=0.0))
        a["S"] += float(r["ICPs"])
        a["K"] += float(r["GenerationCapacityKilowattsSum"])
        cov.ok(r["Region"])
    cov.save()
    nz = next(r for r in reg if r["RegionType"] == "NZ" and r["MarketSegment"] == "Res")
    region_check = dict(sum_regions_icps=sum(a["S"] for a in agg.values()), nz_icps=float(nz["ICPs"]),
                        sum_regions_kw=sum(a["K"] for a in agg.values()), nz_kw=float(nz["GenerationCapacityKilowattsSum"]))
    tt = t.dropna(subset=["edb", "e_y", "households"])
    y = tt.groupby("edb").apply(lambda g: np.average(g.e_y, weights=g.households), include_groups=False)
    df = load_s8([2022, 2025, 2026])
    ce = Coverage("edb_rates", COV, allowed=("energy-delivered fallback", "Tasman region split by residential ICPs"))
    rows = []
    for e in sorted(df.edb.unique()):
        ce.attempt(e)
        base = dict(edb=e, S=agg.get(e, {}).get("S", np.nan), K=agg.get(e, {}).get("K", np.nan), Y=y.get(e, np.nan))
        r25 = edb_year(df, e, 2025)
        r25s = edb_year(df, e, 2025, strict=True)
        r22 = edb_year(df, e, 2022)
        r26 = edb_year(df, e, 2026)
        fb = False
        if not (r25["comp_rev_all"] > 0) and r25["energy_kwh"] > 0:
            fb = True  # no component revenue: fall back to all residential revenue less nothing (flagged)
            r25["r_total"] = np.nan
        rate26 = (r26["rev_total_groups"] / r26["energy_kwh"]) / (r25["rev_total_groups"] / r25["energy_kwh"])
        rows.append(dict(base, N=r25["n_icp"], r=r25["r_total"], r_dist=r25["r_dist"], r_strict=r25s["r_total"],
                         N_strict=r25s["n_icp"], r_2022=r22["r_total"], N_2022=r22["n_icp"], r_2026_scaled=r25["r_total"] * rate26,
                         template_2025=r25["template"], template_2022=r22["template"], n_groups=r25["n_groups"],
                         comp_to_group_revenue_2025=r25["comp_to_group_revenue"], share_rule_2025=r25["share_rule"],
                         groups_2025=r25["groups"], fallback=fb, region_split=False))
    # D5: the EA's "Tasman (Network Tasman)" region holds all of Nelson and Tasman (its residential count equals the
    # two councils' sum); "Nelson (Nelson Electricity)" has no residential row. Split S and K by residential ICPs.
    by = {r["edb"]: r for r in rows}
    ne, nt = by.get("Nelson Electricity"), by.get("Network Tasman")
    if ne and nt and pd.isna(ne["S"]) and not pd.isna(nt["S"]) and ne["N"] > 0 and nt["N"] > 0:
        w = ne["N"] / (ne["N"] + nt["N"])
        nt["S_unsplit"], nt["K_unsplit"] = nt["S"], nt["K"]
        ne["S"], ne["K"] = nt["S"] * w, nt["K"] * w
        nt["S"], nt["K"] = nt["S"] * (1 - w), nt["K"] * (1 - w)
        ne["region_split"] = nt["region_split"] = True
    for r in rows:
        e = r["edb"]
        if any(pd.isna(r[k]) for k in ("S", "K", "Y", "N", "r")):
            ce.drop(e, "missing S, K, Y, N or r")
        elif r["fallback"]:
            ce.fallback(e, "energy-delivered fallback")
        elif r["region_split"]:
            ce.fallback(e, "Tasman region split by residential ICPs")
        else:
            ce.ok(e)
    ce.save()
    pd.DataFrame(rows).to_csv(TAB / "edb.csv", index=False)
    return region_check


def full():
    TAB.mkdir(parents=True, exist_ok=True)
    t = sa2_covariates(None)
    u, unit_of = harmonise(t)
    summ = solar_sa2(unit_of)
    summ["harmonised_units"] = int(len(u))
    summ["network_regions"] = edb_tables(t)
    (TAB / "build_summary.json").write_text(json.dumps(summ, indent=1, default=float))
    print(json.dumps(summ, indent=1, default=float))


def covariates():
    """SA2 covariates only (no solar counts): input for the synthetic check."""
    TAB.mkdir(parents=True, exist_ok=True)
    t = sa2_covariates(None)
    u, _ = harmonise(t)
    print(u.describe(include="all").T.to_string())


if __name__ == "__main__":
    {"pilot": pilot, "full": full, "covariates": covariates}[sys.argv[1]]()
