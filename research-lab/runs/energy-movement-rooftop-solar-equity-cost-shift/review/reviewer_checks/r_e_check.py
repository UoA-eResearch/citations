"""Reviewer: independent r_e (D5a reading) from the ComCom parquet for selected EDBs, plus per-component rates
(revenue / billed quantity) to see how the all-kWh average compares with daytime/uncontrolled components.
Run: venv/bin/python -I review/reviewer_checks/r_e_check.py
"""
import re, json, sys
from pathlib import Path
import pandas as pd, numpy as np
RUN = Path(__file__).resolve().parents[2]; OUT = Path(__file__).resolve().parent
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 90); pd.set_option("display.max_rows", 500)
df = pd.read_parquet(RUN / "data/raw/comcom/EDB_ID_Full_2026-09-01.parquet",
                     columns=["edb", "network", "disc_yr", "obs_yr", "section", "sub_category", "description", "value", "version"])
df = df[(df.disc_yr == 2025) & df.section.astype(str).str.startswith("8(") & (df.network == "All")]
df = df[df.version == df.groupby("edb").version.transform("max")]
df = df[df.obs_yr.isna() | (df.obs_yr == 2025)]
df["description"] = df.description.astype(str)
EX = re.compile(r"export|inject|generat|credit|rebate", re.I)
def resid(edb, lab):
    if not isinstance(lab, str) or lab == "Consumer totals": return False
    t = lab.split(" - ")[0].strip()
    if edb == "Electra": return t == "All"
    return bool(re.match(r"^(residential|domestic)", t, re.I) or re.search(r"low user", t, re.I))
edbcsv = pd.read_csv(RUN / "results/tables/edb.csv")
EDBS = sys.argv[1:] or sorted(df.edb.unique())
out = []
for e in EDBS:
    d = df[df.edb == e]
    d = d[[resid(e, x) for x in d.sub_category]]
    d = d.drop_duplicates(["sub_category", "section", "description", "value"])
    tot = d[d.description == "Total line charge revenue in disclosure year"].value.sum() * 1000
    mwh = d[d.description == "Energy delivered to ICPs in disclosure year (MWh)"].value.sum()
    icp = d[d.description == "Average no. of ICPs in disclosure year"].value.sum()
    pre = d.description.str.split("|", n=1).str[0]; comp = d.description.str.split("|", n=1).str[1].fillna("")
    plain = d[pre.isin(["Distribution line charge revenue", "Transmission line charge revenue"])].copy()
    pc = plain.description.str.split("|", n=1, regex=False).str[1].fillna("")
    plain["comp"] = pc
    is_ex = pc.str.contains(EX)
    is_e = pc.str.contains(r"kwh|mwh", case=False) & ~is_ex
    blank = pc.str.strip().isin(["", "0", "0 | 0", "NA"]) | pc.str.contains("discount", case=False)
    is_f = ~is_e & ~is_ex & ~blank
    share = plain.value[is_e].sum() / (plain.value[is_e].sum() + plain.value[is_f].sum())
    r = share * tot / (mwh * 1000)
    # per-component rate: plain dist+trans revenue / distribution billed quantity, per component name
    qty = d[pre == "Distribution billed quantity"].copy(); qty["comp"] = comp[qty.index]
    rev = plain[is_e].groupby("comp").value.sum(); q = qty.groupby("comp").value.sum()
    comp_rates = (rev / q.reindex(rev.index)).dropna()
    lab = edbcsv.set_index("edb").loc[e]
    out.append(dict(edb=e, groups=len(d.sub_category.unique()), N=icp, energy_share=share, r_reviewer=r, r_lab=lab.r,
                    N_lab=lab.N, energy_share_lab=lab.get("energy_share", np.nan),
                    plain_over_total=(plain.value[is_e | is_f | blank].sum()) / (tot / 1000) if tot else np.nan,
                    qty_scale_note="rev in group units; qty in kWh"))
    if len(EDBS) <= 8:
        print(f"== {e}: groups {sorted(d.sub_category.unique())}")
        print(f"   tot ${tot:,.0f}  MWh {mwh:,.0f}  N {icp:,.0f}  energy share {share:.4f}  r {r:.4f} (lab {lab.r:.4f}, N lab {lab.N:,.0f})")
        print("   kWh components: revenue (group units) / billed qty -> implied rate (scale depends on $ or $000):")
        for c in rev.index:
            print(f"     {c[:70]:70s} rev {rev[c]:>14,.1f}  qty {q.get(c, np.nan):>16,.0f}  rate {comp_rates.get(c, np.nan):.5g}")
o = pd.DataFrame(out)
o["diff"] = o.r_reviewer - o.r_lab
print(o[["edb", "groups", "N", "N_lab", "energy_share", "r_reviewer", "r_lab", "diff", "plain_over_total"]].round(4).to_string())
o.to_csv(OUT / ("r_e_check_all.csv" if len(EDBS) > 8 else "r_e_check_selected.csv"), index=False)
