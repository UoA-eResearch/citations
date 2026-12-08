"""Confirmation: S7 parser caveat after the D8 fix. DY2025 residential variable rate by the D2 rule (combined
'Total line charge revenue (distribution and transmission)...' rows, unclassified shared pro rata), with the post-D8
classifier, on the same 25 EDBs as s7_parser_and_s_band.txt; compared with D5a (edb.csv) and DY2022 (edb.csv).
Run: venv/bin/python -I review/reviewer_checks/s7_parser_postfix.py
"""
import re
from pathlib import Path
import pandas as pd
RUN = Path(__file__).resolve().parents[2]; OUT = Path(__file__).resolve().parent
EX = re.compile(r"export|inject|generat|credit|rebate", re.I)
def kind(desc):
    u = desc.split("|", 1)[1].strip() if "|" in desc else ""
    if " | " in u and not u.split(" | ", 1)[0].strip().lower().startswith("other charge"):
        u = u.split(" | ", 1)[0]
    u = u.strip().lower(); name = desc.split("|", 1)[0]
    if EX.search(u) or EX.search(name): return "excluded"
    if "kwh" in u or "mwh" in u: return "energy"
    if u in ("", "na", "n/a", "$", "$000") or "discount" in u: return "unclassified"
    return "fixed"
def resid(edb, lab):
    if not isinstance(lab, str) or lab == "Consumer totals": return False
    t = lab.split(" - ")[0].strip()
    if edb == "Electra" and t == "All": return True
    return bool(re.match(r"^(residential|domestic)", t, re.I) or re.search(r"low user", t, re.I))
df = pd.read_parquet(RUN / "data/raw/comcom/EDB_ID_Full_2026-09-01.parquet",
                     columns=["edb", "network", "disc_yr", "obs_yr", "section", "category", "sub_category", "description", "units", "value", "version"])
df = df[(df.disc_yr == 2025) & df.section.astype(str).str.startswith("8(") & (df.network == "All")]
df = df[df.obs_yr.isna() | (df.obs_yr == 2025)]
df = df[df.version == df.groupby("edb").version.transform("max")]
df = df.drop_duplicates(["edb", "section", "category", "sub_category", "description", "units", "value"])
df["description"] = df.description.astype(str)
df = df[[resid(e, s) for e, s in zip(df.edb, df.sub_category)]]
f = pd.read_csv(RUN / "results/tables/edb.csv").set_index("edb")
ok = [e for e in f.index if e not in ("Marlborough Lines", "The Lines Company", "Nelson Electricity", "Network Tasman")]
r2 = {}
for e in ok:
    d = df[df.edb == e]
    kwh = d[d.description == "Energy delivered to ICPs in disclosure year (MWh)"].value.sum() * 1000
    t = d[d.section.str.startswith("8(ii)") & d.description.str.startswith("Total line charge revenue (distribution and transmission)") & d.description.str.contains("|", regex=False)]
    k = t.description.map(kind)
    en, fx, un = t.value[k == "energy"].sum(), t.value[k == "fixed"].sum(), t.value[k == "unclassified"].sum()
    r2[e] = (en + (un * en / (en + fx) if en + fx else 0)) * 1000 / kwh
r2 = pd.Series(r2)
ar = lambda r: (r * f.loc[ok, "K"] * f.loc[ok, "Y"]).sum()
out = dict(d2_over_d5a_2025=round(ar(r2) / ar(f.loc[ok, "r"]), 3), dy2022_over_d2_2025=round(ar(f.loc[ok, "r_2022"]) / ar(r2), 3),
           dy2022_over_d5a_2025=round(ar(f.loc[ok, "r_2022"]) / ar(f.loc[ok, "r"]), 3), waitaki_d2_rate=round(float(r2["Network Waitaki"]), 4))
print(out)
open(OUT / "s7_parser_postfix.txt", "w").write(str(out) + "\n")
