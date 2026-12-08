"""Confirmation: apply the pre-D8 and post-D8 kind() rules (re-implemented from the diff in 6af80238) to every
Schedule 8(ii) component row of every EDB in DY2021, 2022, 2024, 2025, 2026 (network All, latest version), and list
rows whose class changes, with revenue. Template per EDB-year detected as in build.py (new if any
'Total line charge revenue (distribution and transmission)' row or any 'billed quantity|' row).
Run: venv/bin/python -I review/reviewer_checks/d8_classifier_diff.py
"""
import re
from pathlib import Path
import pandas as pd
RUN = Path(__file__).resolve().parents[2]
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 110); pd.set_option("display.max_rows", 200)
EX = re.compile(r"export|inject|generat|credit|rebate", re.I)
def unit_text(desc, new):
    if "|" not in desc: return ""
    return desc.split("|", 1)[1] if new else desc.rsplit("|", 1)[1]
def classify(u, name):
    if EX.search(u) or EX.search(name): return "excluded"
    if "kwh" in u or "mwh" in u: return "energy"
    if re.fullmatch(r"[-+0-9.eE]+", u):
        if re.search(r"reactive", name, re.I): return "excluded"
        if re.search(r"supply|daily|fixed|transformer|demand|capacity|streetlight|contract|connection|kva|lamp", name, re.I): return "fixed"
        return "energy"
    if u in ("", "na", "n/a", "$", "$000") or "discount" in u: return "unclassified"
    return "fixed"
def old(desc, new):
    return classify(unit_text(desc, new).strip().lower(), desc.split("|", 1)[0])
def new_rule(desc, new):
    u = unit_text(desc, new).strip()
    if new and " | " in u and not u.split(" | ", 1)[0].strip().lower().startswith("other charge"):
        u = u.split(" | ", 1)[0]
    return classify(u.strip().lower(), desc.split("|", 1)[0])
df = pd.read_parquet(RUN / "data/raw/comcom/EDB_ID_Full_2026-09-01.parquet",
                     columns=["edb", "network", "disc_yr", "obs_yr", "section", "sub_category", "description", "value", "version"])
df = df[df.section.astype(str).str.startswith("8(") & df.disc_yr.isin([2021, 2022, 2024, 2025, 2026]) & (df.network == "All")]
df = df[df.obs_yr.isna() | (df.obs_yr == df.disc_yr)]
df = df[df.version == df.groupby(["edb", "disc_yr"]).version.transform("max")]
df["description"] = df.description.astype(str)
tmpl = df.groupby(["edb", "disc_yr"]).description.apply(
    lambda s: bool(s.str.startswith("Total line charge revenue (distribution and transmission)").any()
                   or s.str.contains(r"billed quantity\|", regex=True).any()))
x = df[df.section.str.startswith("8(ii)") & df.description.str.contains("|", regex=False)].copy()
x["new"] = [tmpl[(e, y)] for e, y in zip(x.edb, x.disc_yr)]
x["k_old"] = [old(d, n) for d, n in zip(x.description, x.new)]
x["k_new"] = [new_rule(d, n) for d, n in zip(x.description, x.new)]
ch = x[x.k_old != x.k_new]
print("rows checked:", len(x), "; template counts:", x.groupby(["disc_yr", "new"]).size().to_dict())
print("rows whose class changes:", len(ch), "; with nonzero value:", int((ch.value != 0).sum()))
print(ch[ch.value != 0].groupby(["disc_yr", "edb", "sub_category", "k_old", "k_new"]).value.sum().round(3).to_string())
print("\nall changed rows (incl. zero), by year/edb:")
print(ch.groupby(["disc_yr", "edb", "k_old", "k_new"]).size().to_string())

# --- rows that feed the D5a energy share (new template, plain prefixes, residential groups incl. strict subset)
def resid(edb, lab, yr):
    if not isinstance(lab, str) or lab == "Consumer totals": return False
    t = lab.split(" - ")[0].strip()
    if edb == "Electra" and t == "All": return True
    return bool(re.match(r"^(residential|domestic)", t, re.I) or re.search(r"low user", t, re.I))
pre = ch.description.str.split("|", n=1, regex=False).str[0]
feed = ch[ch.new & pre.isin(["Distribution line charge revenue", "Transmission line charge revenue"])
          & pd.Series([resid(e, s, y) for e, s, y in zip(ch.edb, ch.sub_category, ch.disc_yr)], index=ch.index)]
print("\nchanged rows that feed the residential D5a share (any year):", len(feed), "nonzero:", int((feed.value != 0).sum()))
print(feed[feed.value != 0].groupby(["disc_yr", "edb", "k_old", "k_new"]).value.sum().round(3).to_string())
print("\nchanged nonzero rows by prefix, DY2025 residential groups:")
r25 = ch[(ch.disc_yr == 2025) & pd.Series([resid(e, s, y) for e, s, y in zip(ch.edb, ch.sub_category, ch.disc_yr)], index=ch.index) & (ch.value != 0)]
print(r25.assign(prefix=r25.description.str.split("|", n=1, regex=False).str[0]).groupby(["edb", "prefix", "k_old", "k_new"]).value.sum().round(3).to_string())
