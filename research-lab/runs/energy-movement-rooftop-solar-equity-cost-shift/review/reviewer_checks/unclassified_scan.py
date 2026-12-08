"""Reviewer: list DY2025 residential plain distribution/transmission component rows that the lab's D2 rule
(unit text after the first '|'; 'discount' anywhere -> unclassified, blank/0 -> unclassified) leaves out of the
energy share, with their revenue. Re-implements the rule from the D2/D5 text, not by import.
Run: venv/bin/python -I review/reviewer_checks/unclassified_scan.py
"""
import re
from pathlib import Path
import pandas as pd
RUN = Path(__file__).resolve().parents[2]
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 120); pd.set_option("display.max_rows", 300)
df = pd.read_parquet(RUN / "data/raw/comcom/EDB_ID_Full_2026-09-01.parquet",
                     columns=["edb", "network", "disc_yr", "obs_yr", "section", "sub_category", "description", "value", "version"])
df = df[(df.disc_yr == 2025) & df.section.astype(str).str.startswith("8(ii)") & (df.network == "All")]
df = df[df.version == df.groupby("edb").version.transform("max")]
df["description"] = df.description.astype(str)
def resid(edb, lab):
    if not isinstance(lab, str) or lab == "Consumer totals": return False
    t = lab.split(" - ")[0].strip()
    if edb == "Electra": return t == "All"
    return bool(re.match(r"^(residential|domestic)", t, re.I) or re.search(r"low user", t, re.I))
df = df[[resid(e, s) for e, s in zip(df.edb, df.sub_category)]]
df = df.drop_duplicates(["edb", "sub_category", "section", "description", "value"])
pre = df.description.str.split("|", n=1, regex=False).str[0]
df = df[pre.isin(["Distribution line charge revenue", "Transmission line charge revenue"])].copy()
u = df.description.str.split("|", n=1, regex=False).str[1].fillna("")
EX = re.compile(r"export|inject|generat|credit|rebate", re.I)
def kind(desc, unit):
    ul = unit.strip().lower()
    if EX.search(ul) or EX.search(desc.split("|", 1)[0]): return "excluded"
    if "kwh" in ul or "mwh" in ul: return "energy"
    if ul in ("", "na", "n/a", "$", "$000") or "discount" in ul: return "unclassified"
    return "fixed"
df["kind"] = [kind(d, x) for d, x in zip(df.description, u)]
tot = df.groupby(["edb", "kind"]).value.sum().unstack(fill_value=0)
tot["unclass_share_of_plain"] = tot.get("unclassified", 0) / tot.drop(columns=[], errors="ignore")[[c for c in ("energy", "fixed", "unclassified", "excluded") if c in tot]].abs().sum(axis=1)
print(tot.round(3).sort_values("unclass_share_of_plain", ascending=False).head(12).to_string())
x = df[(df.kind == "unclassified") & (df.value.abs() > 0)]
print(x.groupby(["edb", "description"]).value.sum().round(2).to_string())
