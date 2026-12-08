"""Reviewer check 7: S1 spot checks (Wikidata, GeoNames, Overture) and GeoNames exactness by Gazette year.
Run: venv/bin/python -I review/reviewer_checks/s1_spot.py > review/reviewer_checks/s1_spot.txt"""
import csv, json, math, random, re, sys, unicodedata, zipfile
from collections import Counter, defaultdict
from pathlib import Path
import duckdb
sys.path.insert(0, str(Path(__file__).resolve().parent))
from recompute import cls
RUN = Path(__file__).resolve().parents[2]
def fold(s):
    d = "".join(c for c in unicodedata.normalize("NFD", s or "") if not unicodedata.combining(c)).casefold()
    return re.sub(r"[^0-9a-z]", "", re.sub(r"([aeiou])\1", r"\1", d))
def km(a, b, c, d):
    p = math.pi/180; x = math.sin((c-a)*p/2)**2 + math.cos(a*p)*math.cos(c*p)*math.sin((d-b)*p/2)**2
    return 12742*math.asin(math.sqrt(x))
gz = [r for r in csv.DictReader(open(RUN/"data/raw/gazetteer/gaz_20261206.csv", encoding="utf-8-sig"))
      if r["status"].startswith("Official") and "̄" in unicodedata.normalize("NFD", r["name"]) and r["crd_latitude"]]
print("official macronised with coordinates:", len(gz))
wd = defaultdict(list)
for x in json.loads((RUN/"data/wikidata_p5104.json").read_text()):
    wd[x["name_id"]].append(x)
gn = []
with zipfile.ZipFile(RUN/"data/raw/geonames/NZ.zip") as z:
    for line in z.read("NZ.txt").decode("utf-8").splitlines():
        f = line.split("\t"); gn.append((f[1], f[3], float(f[4]), float(f[5]), f[7]))
gi = defaultdict(list)
for k, g in enumerate(gn):
    for v in [g[0]] + [a for a in g[1].split(",") if a]:
        gi[fold(v)].append(k)
ov = defaultdict(list)
for f in ("places", "divisions", "divisions_points"):
    for nm, la, lo in duckdb.sql(f"SELECT name, lat, lon FROM '{RUN}/data/raw/overture/{f}.parquet' WHERE name IS NOT NULL").fetchall():
        ov[fold(nm)].append((nm, la, lo))
rng = random.Random(7)
for r in rng.sample(gz, 8):
    la, lo = float(r["crd_latitude"]), float(r["crd_longitude"])
    w = wd.get(r["name_id"], [])
    gc = sorted({k for k in gi.get(fold(r["name"]), [])}, key=lambda k: km(la, lo, gn[k][2], gn[k][3]))
    gc = [k for k in gc if km(la, lo, gn[k][2], gn[k][3]) <= 5]
    oc = sorted([q for q in ov.get(fold(r["name"]), []) if km(la, lo, q[1], q[2]) <= 5], key=lambda q: km(la, lo, q[1], q[2]))
    print(f"\n{r['name']} ({r['feat_type']}, ref {r['nzgb_ref']})")
    print("  wikidata:", [(x["qid"], x["label_en"], cls(x["label_en"], r["name"])) for x in w][:2] or "no item")
    print("  geonames:", (gn[gc[0]][0], gn[gc[0]][4], round(km(la, lo, gn[gc[0]][2], gn[gc[0]][3]), 2), cls(gn[gc[0]][0], r["name"])) if gc else "no match")
    print("  overture:", (oc[0][0], round(km(la, lo, oc[0][1], oc[0][2]), 2), cls(oc[0][0], r["name"])) if oc else "no match")
# GeoNames exact share by year of nzgb_ref (lag vs not)
by = defaultdict(Counter)
for r in gz:
    m = re.match(r"(\d{4})", r["nzgb_ref"] or "")
    yr = m.group(1) if m else "none"
    band = yr if yr >= "2017" else ("pre-2017" if yr != "none" else "no ref")
    la, lo = float(r["crd_latitude"]), float(r["crd_longitude"])
    gc = [k for k in gi.get(fold(r["name"]), []) if km(la, lo, gn[k][2], gn[k][3]) <= 5]
    if not gc:
        by[band]["no match"] += 1; continue
    k = min(gc, key=lambda k: km(la, lo, gn[k][2], gn[k][3]))
    by[band][cls(gn[k][0], r["name"])] += 1
res = {b: dict(c) for b, c in sorted(by.items())}
print("\nGeoNames main-name class by nzgb_ref year:", json.dumps(res, ensure_ascii=False))
(Path(__file__).parent/"s1_geonames_by_year.json").write_text(json.dumps(res, indent=1))
