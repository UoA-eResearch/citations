"""Download the inputs for the rooftop-solar equity and cost-shift study and write a SHA-256 manifest.

  python3 -I code/fetch.py [all|census|sa2_2018|pvgis]      -> data/raw/..., data/raw/manifest.tsv

The EA solar-by-street file is refreshed monthly with no history, so it is saved as a dated snapshot
(data/raw/snapshots/<name>_<UTC stamp>.csv); the analysis uses the snapshot named in plan.md.
NZDep2023 comes from the Wayback Machine (otago.ac.nz refuses scripted clients); one request at a time.
Stats NZ layers come from the open ArcGIS FeatureServer (no key). Standard library only.
"""
import hashlib
import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
RAW = RUN / "data" / "raw"
UA = {"User-Agent": "research-lab (open-data study)"}
EA = "https://emidatasets.blob.core.windows.net/publicdata/Datasets/Retail"
OTAGO = "https://www.otago.ac.nz/__data/assets/excel_doc"
ARC = "https://services2.arcgis.com/vKb0s8tBIA3bdocZ/ArcGIS/rest/services"

FILES = {
    "nzdep/NZDep2023_WgtAvSA2.xlsx": f"https://web.archive.org/web/2024id_/{OTAGO}/0024/593142/NZDep2023_WgtAvSA2.xlsx",
    "nzdep/NZDep2023_SA1_withHigherGeo.xlsx": f"https://web.archive.org/web/2024id_/{OTAGO}/0028/593146/NZDep2023_SA1_withHigherGeo.xlsx",
    "comcom/EDB_ID_Full_2026-09-01.parquet": "https://www.comcom.govt.nz/assets/file/0035/366299/EDB_ID_Full_2026-09-01.parquet",
    "comcom/EDB_ID_zone_substations_geospatial_2026.09.1.gpkg": "https://www.comcom.govt.nz/assets/EDB_ID_zone_substations_geospatial_2026.09.1.gpkg",
    "ea/20260531_AveragePowerUseAndCosts.csv": f"{EA}/RegionalPowerPrices/20260531_AveragePowerUseAndCosts.csv",
}
# Stats NZ layers: (service, fields, with geometry)
LAYERS = {
    "sa2/sa2_2023": ("Statistical_Area_2_2023", "*", True),
    "sa2/ur2023": ("UR2023", "*", True),
    "sa2/sa2_2018": ("Statistical_Area_2_2018", "*", True),   # D4: the EA street file uses 2018 SA2 codes
    "census/tenure_sa2": ("2023_Census_home_ownership_by_SA2_MAPBUILD",
                          "SA22023_V1_00,VAR_1_17,VAR_1_18,VAR_1_19,VAR_1_20,VAR_1_21", False),
    "census/households_sa2": ("2023_Census_totals_by_topic_for_households_by_SA2", "SA22023_V1_00,VAR_4_3", False),
    "census/dwelling_type_sa2": ("2023_Census_totals_by_topic_for_dwellings_by_SA2",
                                 "SA22023_V1_00,VAR_3_80,VAR_3_81,VAR_3_82,VAR_3_83,VAR_3_84,VAR_3_85,VAR_3_89", False),
}


def get(url, dest, tries=3):
    dest.parent.mkdir(parents=True, exist_ok=True)
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                data = r.read()
            dest.write_bytes(data)
            return data
        except Exception as e:  # noqa: BLE001
            if k == tries - 1:
                raise SystemExit(f"FAILED {url}: {e}")
            time.sleep(5 * (k + 1))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def arcgis(service, fields, geom, stem):
    base = f"{ARC}/{service}/FeatureServer/0"
    meta = json.loads(get(f"{base}?f=json", RAW / f"{stem}_layer.json"))
    aliases = {f["name"]: f.get("alias", "") for f in meta["fields"]}
    (RAW / f"{stem}_aliases.json").write_text(json.dumps(aliases, indent=1))
    n = json.loads(get(f"{base}/query?where=1%3D1&returnCountOnly=true&f=json", RAW / f"{stem}_count.json"))["count"]
    parts, off = [], 0
    while off < n:
        q = dict(where="1=1", outFields=fields, returnGeometry=str(geom).lower(), resultOffset=off,
                 resultRecordCount=2000, f="geojson")
        if geom:
            q["outSR"] = "2193"
        p = RAW / f"{stem}_off{off}.geojson"
        d = json.loads(get(f"{base}/query?{urllib.parse.urlencode(q)}", p))
        parts.append(p)
        off += len(d["features"])
        if not d["features"]:
            raise SystemExit(f"FAILED {service}: empty page at offset {off}")
        time.sleep(1)
    got = sum(len(json.loads(p.read_text())["features"]) for p in parts)
    if got != n:
        raise SystemExit(f"FAILED {service}: {got} features against a count of {n}")
    return parts


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    rows = []
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    if what == "all":
        for rel, url in FILES.items():
            p = RAW / rel
            if not p.exists():
                get(url, p)
                time.sleep(3)
            rows.append((rel, p.stat().st_size, sha(p), url, stamp))
    if what in ("all", "census", "sa2_2018"):
        for stem, (service, fields, geom) in LAYERS.items():
            if what == "sa2_2018" and stem != "sa2/sa2_2018":
                continue
            for p in arcgis(service, fields, geom, stem):
                rows.append((str(p.relative_to(RAW)), p.stat().st_size, sha(p), f"{ARC}/{service}", stamp))
    for p in sorted((RAW / "snapshots").glob("*.csv")):
        rows.append((str(p.relative_to(RAW)), p.stat().st_size, sha(p), f"{EA}/SolarInstallations/", "snapshot"))
    man = RAW / "manifest.tsv"
    old = man.read_text().splitlines()[1:] if man.exists() else []
    keep = {ln.split("\t")[0]: ln for ln in old}
    for r in rows:
        keep[r[0]] = "\t".join(map(str, r))
    man.write_text("path\tbytes\tsha256\tsource\tfetched_utc\n" + "\n".join(keep[k] for k in sorted(keep)) + "\n")
    print(f"manifest: {len(keep)} files")


if __name__ == "__main__":
    main()
