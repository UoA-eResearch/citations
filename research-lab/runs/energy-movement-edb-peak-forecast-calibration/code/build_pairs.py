"""Network and zone-substation forecast/realised pairs (plan.md section 0, D1), coverage, fuzzy-match list and the
prospective freeze (S8).

  venv/bin/python -I code/build_pairs.py
    -> data/network_pairs.csv, data/substation_pairs.csv, results/tables/coverage_build.json,
       results/tables/fuzzy_matches.csv, results/tables/prospective_frozen.csv, results/tables/prospective_seal.json
"""
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from rapidfuzz import fuzz

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

con = duckdb.connect()
con.execute(f"CREATE VIEW d AS SELECT * FROM '{L.PARQUET}'")
cov = {}

# ---------------- network level ---------------------------------------------------------------------------------------
fc = con.execute("""SELECT edb, CAST(disc_yr AS INT) v, CAST(fcast_yr AS INT) y, value FROM d
  WHERE schedule ILIKE 'SCHEDULE 12c%' AND section ILIKE '12c(ii)%' AND category ILIKE 'Maximum coincident system demand%'
    AND description IN ('Maximum coincident system demand',            -- D5: Powerco stores its 2017, 2018 and 2024
                        'Maximum coincident system demand [MW]',        -- plans under these two variants
                        'Sch 12c Maximum coincident system demand [MW]')""").df()
assert not fc.duplicated(["edb", "v", "y"]).any()
fc["h"] = fc["y"] - fc["v"]
re9 = con.execute("""SELECT edb, CAST(disc_yr AS INT) y, network, value FROM d
  WHERE schedule ILIKE 'SCHEDULE 9e%' AND section ILIKE '9e(ii)%' AND category = 'Maximum coincident system demand'
    AND description = 'Maximum coincident system demand'""").df()
en = con.execute("""SELECT edb, CAST(disc_yr AS INT) y, network, value FROM d
  WHERE schedule ILIKE 'SCHEDULE 9e%' AND section ILIKE '9e(ii)%' AND description = 'Total energy delivered to ICPs'""").df()


def pick_all(df):
    """D1: use network == 'All'; if an EDB-year has no 'All' row but exactly one row, use that row."""
    out, why = {}, Counter()
    for (e, y), g in df.groupby(["edb", "y"]):
        a = g[g["network"] == "All"]
        if len(a) == 1:
            out[(e, y)] = a["value"].iloc[0]; why["network All"] += 1
        elif len(g) == 1:
            out[(e, y)] = g["value"].iloc[0]; why["single row"] += 1
        else:
            why["ambiguous (several rows, no All)"] += 1
    return out, why


A, whyA = pick_all(re9)
E, whyE = pick_all(en)
cov["9e realised max demand EDB-years"] = dict(attempted=int(re9.groupby(["edb", "y"]).ngroups), ok=len(A),
                                               drop_reasons={k: v for k, v in whyA.items() if "ambiguous" in k}, how=dict(whyA))


def boundary_flag(e, v, y):
    """D1: any year-on-year change > 25% in 9e total energy delivered within (v, y]."""
    for t in range(v + 1, y + 1):
        a, b = E.get((e, t - 1)), E.get((e, t))
        if a is None or b is None or not np.isfinite(a) or not np.isfinite(b) or a <= 0:
            continue
        if abs(b / a - 1) > 0.25:
            return True
    return False


rows = []
for r in fc.itertuples():
    a = A.get((r.edb, r.y))
    rows.append(dict(edb=r.edb, v=r.v, h=r.h, y=r.y, forecast=r.value, realised=a,
                     realised_disclosed=r.y <= 2026, boundary=boundary_flag(r.edb, r.v, min(r.y, 2026))))
NP = pd.DataFrame(rows)
ok = NP["realised_disclosed"] & NP["forecast"].notna() & NP["realised"].notna() & (NP["forecast"] > 0) & (NP["realised"] > 0)
NP["r"] = np.where(ok, np.log(NP["forecast"].where(ok, 1) / NP["realised"].where(ok, 1)), np.nan)
NP["entry_error"] = NP["r"].abs() > L.LN3
NP["status"] = "ok"
NP.loc[~NP["realised_disclosed"], "status"] = "target after 2026 (prospective)"
NP.loc[NP["realised_disclosed"] & ~ok, "status"] = "missing or non-positive value"
NP.loc[(NP["status"] == "ok") & NP["boundary"], "status"] = "boundary change (energy jump > 25%)"
NP.loc[(NP["status"] == "ok") & NP["entry_error"], "status"] = "entry error (|r| > ln 3)"
NP.to_csv(L.DATA / "network_pairs.csv", index=False)
prim = NP[(NP["h"] == 5) & NP["v"].between(2013, 2021)]
cov["H1 network pairs (h = 5, vintages 2013-2021)"] = dict(
    attempted=len(prim), ok=int((prim["status"] == "ok").sum()),
    drop_reasons={k: int(v) for k, v in prim.loc[prim["status"] != "ok", "status"].value_counts().items()})
allh = NP[NP["realised_disclosed"]]
cov["all realised network pairs (h = 0-5)"] = dict(
    attempted=len(allh), ok=int((allh["status"] == "ok").sum()),
    drop_reasons={k: int(v) for k, v in allh.loc[allh["status"] != "ok", "status"].value_counts().items()})

# ---------------- substation level ------------------------------------------------------------------------------------
sb = con.execute("""SELECT edb, CAST(disc_yr AS INT) AS v, sub_category AS name, description, value, text_input FROM d
  WHERE schedule ILIKE 'SCHEDULE 12b%' AND section ILIKE '12b(i)%' AND category = 'Existing Zone Substation'
    AND description IN ('Utilisation of Installed Firm Capacity +5 years %', 'Installed Firm Capacity +5 years (MVA)',
      'Installed Firm Capacity (MVA)', 'Installed Firm Capacity Constraint +5 years (cause)', 'Current Peak Load (MVA)',
      'Current peak load (MVA)')""").df()
dup = sb.duplicated(["edb", "v", "name", "description"])
cov["12b substation field rows (first kept if duplicated)"] = dict(attempted=len(sb), ok=int((~dup).sum()),
                                                                  drop_reasons={"duplicate (edb, vintage, name, field)": int(dup.sum())})
sb = sb[~dup]
num = sb.pivot_table(index=["edb", "v", "name"], columns="description", values="value", aggfunc="first")
txt = sb[sb["description"] == "Installed Firm Capacity Constraint +5 years (cause)"].set_index(["edb", "v", "name"])["text_input"]
num = num.join(txt.rename("cause"), how="left").reset_index()
num["peak_now"] = num.get("Current Peak Load (MVA)").combine_first(num.get("Current peak load (MVA)")) \
    if "Current peak load (MVA)" in num else num["Current Peak Load (MVA)"]
num["norm"] = num["name"].map(L.norm_name)


def cause_class(c):
    if c is None or (isinstance(c, float) and np.isnan(c)):
        return "unknown"
    s = str(c).strip().lower()
    if s in ("", "0", "[select one]"):
        return "unknown"
    if s.startswith("no constraint"):
        return "unconstrained"
    return "constrained"


num["constraint"] = num["cause"].map(cause_class)
pairs, fuzzy_rows, mcov = [], [], Counter()
new_unmatched = {}
for e in sorted(num["edb"].unique()):
    for v in range(2013, 2022):
        t = v + 5
        A0 = num[(num["edb"] == e) & (num["v"] == v)]
        T0 = num[(num["edb"] == e) & (num["v"] == t)]
        if A0.empty:
            continue
        mcov["vintage substations"] += len(A0)
        if T0.empty:
            mcov["no target vintage for EDB"] += len(A0)
            continue
        # names that collide after normalisation are ambiguous
        ca, ct = A0["norm"].value_counts(), T0["norm"].value_counts()
        amb_a = set(ca[ca > 1].index); amb_t = set(ct[ct > 1].index)
        mcov["ambiguous normalised name"] += int(A0["norm"].isin(amb_a).sum())
        a_left = {n: i for n, i in zip(A0["norm"], A0.index) if n not in amb_a}
        t_left = {n: i for n, i in zip(T0["norm"], T0.index) if n not in amb_t}
        matched = []
        for n in list(a_left):
            if n in t_left:
                matched.append((a_left.pop(n), t_left.pop(n), "exact", 100.0, False))
        cand = sorted(((fuzz.token_set_ratio(na, nt), na, nt) for na in a_left for nt in t_left), reverse=True)
        # D5 (flag only; matches unchanged): a fuzzy match is "tied" when its name had another candidate at the same score
        n_sa, n_st = Counter((sc, na) for sc, na, nt in cand), Counter((sc, nt) for sc, na, nt in cand)
        used_a, used_t = set(), set()
        for sc, na, nt in cand:
            if sc < 90:
                break
            if na in used_a or nt in used_t:
                continue
            used_a.add(na); used_t.add(nt)
            tied = n_sa[(sc, na)] > 1 or n_st[(sc, nt)] > 1
            matched.append((a_left[na], t_left[nt], "fuzzy", float(sc), tied))
            fuzzy_rows.append(dict(edb=e, vintage=v, name_vintage=num.at[a_left[na], "name"], name_target=num.at[t_left[nt], "name"], score=sc,
                                   tied=tied))
        mcov["matched exact"] += sum(m[2] == "exact" for m in matched)
        mcov["matched fuzzy"] += sum(m[2] == "fuzzy" for m in matched)
        mcov["unmatched"] += len(a_left) - len(used_a)
        new_unmatched[(e, v)] = len(t_left) - len(used_t)
        for ia, it, how, sc, tied in matched:
            ra, rt = num.loc[ia], num.loc[it]
            pairs.append(dict(edb=e, v=v, t=t, name_v=ra["name"], name_t=rt["name"], match=how, score=sc, fuzzy_tied=tied,
                              peak_v=ra["peak_now"],
                              util5=ra.get("Utilisation of Installed Firm Capacity +5 years %"),
                              cap5=ra.get("Installed Firm Capacity +5 years (MVA)"),
                              cap_now=ra.get("Installed Firm Capacity (MVA)"), constraint=ra["constraint"],
                              realised=rt["peak_now"]))
SP = pd.DataFrame(pairs)
SP["util_pct_converted"] = SP["util5"] > 3
SP["util5_p"] = np.where(SP["util_pct_converted"], SP["util5"] / 100.0, SP["util5"])
SP["forecast"] = SP["util5_p"] * SP["cap5"]
SP["new_sub_in_target"] = [new_unmatched.get((e, v), 0) > 0 for e, v in zip(SP["edb"], SP["v"])]
SP["status"] = "ok"
SP.loc[SP["cap5"].fillna(0) == 0, "status"] = "firm capacity +5 = 0 or missing"
bad = (SP["status"] == "ok") & ~((SP["forecast"] > 0) & (SP["realised"] > 0))
SP.loc[bad, "status"] = "missing or non-positive value"
okm = SP["status"] == "ok"
SP["r"] = np.nan
SP.loc[okm, "r"] = np.log(SP.loc[okm, "forecast"] / SP.loc[okm, "realised"])
SP["entry_error"] = SP["r"].abs() > L.LN3
SP.loc[okm & SP["entry_error"], "status"] = "entry error (|r| > ln 3)"
SP.to_csv(L.DATA / "substation_pairs.csv", index=False)
cov["12b substations, vintages 2013-2021 -> matched in v+5"] = dict(
    attempted=mcov["vintage substations"], ok=mcov["matched exact"] + mcov["matched fuzzy"],
    drop_reasons={"unmatched": mcov["unmatched"], "ambiguous normalised name": mcov["ambiguous normalised name"],
                  "no target vintage for EDB": mcov["no target vintage for EDB"]},
    exact=mcov["matched exact"], fuzzy=mcov["matched fuzzy"])
cov["H2 substation pairs (matched)"] = dict(
    attempted=len(SP), ok=int((SP["status"] == "ok").sum()),
    drop_reasons={k: int(v) for k, v in SP.loc[SP["status"] != "ok", "status"].value_counts().items()},
    utilisation_percent_converted=int(SP["util_pct_converted"].sum()))
pd.DataFrame(fuzzy_rows).to_csv(L.TAB / "fuzzy_matches.csv", index=False)

# ---------------- prospective freeze (S8) ----------------------------------------------------------------------------
fz = NP[NP["v"].between(2022, 2026)][["edb", "v", "h", "y", "forecast"]].assign(level="network 12c max coincident demand MW")
sbz = num[num["v"].between(2022, 2024)].copy()
sbz["util5_p"] = np.where(sbz["Utilisation of Installed Firm Capacity +5 years %"] > 3,
                          sbz["Utilisation of Installed Firm Capacity +5 years %"] / 100.0, sbz["Utilisation of Installed Firm Capacity +5 years %"])
sbz["forecast"] = sbz["util5_p"] * sbz["Installed Firm Capacity +5 years (MVA)"]
sbz = sbz.assign(h=5, y=sbz["v"] + 5, level="substation 12b implied +5 peak MVA")[["edb", "v", "h", "y", "forecast", "level", "name"]]
FZ = pd.concat([fz, sbz], ignore_index=True).sort_values(["level", "edb", "v", "h"]).reset_index(drop=True)
p = L.TAB / "prospective_frozen.csv"
FZ.to_csv(p, index=False)
(L.TAB / "prospective_seal.json").write_text(json.dumps(dict(file=p.name, sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
    rows=len(FZ), note="12c vintages 2022-2026 (all horizons) and 12b implied +5 peaks for vintages 2022-2024 (the 2025-26 TIDR fields have no utilisation +5; D1)"), indent=1))
(L.TAB / "coverage_build.json").write_text(json.dumps(cov, indent=1))
print(json.dumps(cov, indent=1))
