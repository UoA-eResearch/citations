"""Reviewer: independent 2018/2023 SA2 harmonisation (5% overlap of either polygon, connected components),
compared with the lab's sa2_unit_concordance.csv. Also checks for code collisions between 2018 and 2023 sets.
Run: venv/bin/python -I review/reviewer_checks/concordance_check.py
"""
import json
from pathlib import Path
import geopandas as gpd, pandas as pd, numpy as np
import shapely
RUN = Path(__file__).resolve().parents[2]; RAW = RUN / "data/raw/sa2"; OUT = Path(__file__).resolve().parent
def load(stem, col):
    g = pd.concat([gpd.read_file(p) for p in sorted(RAW.glob(f"{stem}_off*.geojson"))], ignore_index=True)
    g = gpd.GeoDataFrame(g[[col, "geometry"]], geometry="geometry").set_crs(2193, allow_override=True)
    g["geometry"] = shapely.make_valid(g.geometry.values)
    g["code"] = g[col].astype(str); g["area"] = g.area
    return g
g23 = load("sa2_2023", "SA22023_V1_00"); g18 = load("sa2_2018", "SA22018_V1_00")
res = {"n23": len(g23), "n18": len(g18)}
both = set(g23.code) & set(g18.code)
res["codes_in_both"] = len(both)
# for codes in both, area overlap ratio
m = g23.set_index("code").loc[sorted(both)]; n = g18.set_index("code").loc[sorted(both)]
inter = shapely.area(shapely.intersection(m.geometry.values, n.geometry.values))
ratio = inter / np.maximum(m.area.values, n.area.values)
res["same_code_overlap_lt_0.95"] = int((ratio < 0.95).sum()); res["same_code_overlap_lt_0.5"] = int((ratio < 0.5).sum())
# pairwise intersections via spatial index
tree = shapely.STRtree(g18.geometry.values)
i23, i18 = tree.query(g23.geometry.values, predicate="intersects")
a = shapely.area(shapely.intersection(g23.geometry.values[i23], g18.geometry.values[i18]))
keep = (a >= 0.05 * g23.area.values[i23]) | (a >= 0.05 * g18.area.values[i18])
parent = {}
def f(x):
    parent.setdefault(x, x)
    while parent[x] != x:
        parent[x] = parent[parent[x]]; x = parent[x]
    return x
for c in g23.code: f("23:" + c)
for c in g18.code: f("18:" + c)
for p, q in zip(i23[keep], i18[keep]):
    ra, rb = f("23:" + g23.code.values[p]), f("18:" + g18.code.values[q])
    if ra != rb: parent[max(ra, rb)] = min(ra, rb)
comp = {}
for c in list(parent): comp.setdefault(f(c), []).append(c)
res["components"] = len(comp)
# collision check: a bare code mapped to two different components
mine = {}
coll = 0
for root, cs in comp.items():
    for c in cs:
        k = c[3:]
        if k in mine and mine[k] != root: coll += 1
        mine.setdefault(k, root)
res["bare_code_collisions"] = coll
lab = pd.read_csv(RUN / "results/tables/sa2_unit_concordance.csv", dtype=str)
lab_unit = dict(zip(lab.code, lab.unit))
# compare partitions: for each of my components, the set of lab units of its members
mism = 0
for root, cs in comp.items():
    us = {lab_unit.get(c[3:]) for c in cs}
    if len(us) != 1: mism += 1
res["my_components_split_across_lab_units"] = mism
labsize = lab.groupby("unit").size()
mysize = pd.Series({r: len(cs) for r, cs in comp.items()})
res["lab_units"] = int(lab.unit.nunique())
res["max_members_mine"] = int(mysize.max())
# components with >1 2023 member
res["my_multi_2023"] = int(sum(1 for cs in comp.values() if sum(c.startswith("23:") for c in cs) > 1))
json.dump(res, open(OUT / "concordance_check.json", "w"), indent=1)
print(json.dumps(res, indent=1))

# --- detail of collisions (appended)
det = []
seen = {}
for root, cs in comp.items():
    for c in cs:
        seen.setdefault(c[3:], []).append((c, root, sorted(cs)))
for k, v in seen.items():
    roots = {r for _, r, _ in v}
    if len(roots) > 1:
        det.append({"code": k, "nodes": [(c, len(cs), cs[:6]) for c, r, cs in v], "lab_unit": lab_unit.get(k)})
json.dump(det, open(OUT / "concordance_collisions.json", "w"), indent=1)
print(json.dumps(det[:16], indent=0)[:6000])
