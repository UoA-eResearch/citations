"""Download inputs (plan.md section 5). One stream, short pauses, retries; every file hashed into a manifest.

  python3 -I code/fetch.py stations      # 37 station files, polygons, RONI          -> data/raw/stations/, data/raw/meta/
  python3 -I code/fetch.py pilot         # outlook files, IC 2011 (pilot, part of the secondary sample)
  python3 -I code/fetch.py secondary     # outlook files, IC 2011 .. 2019-04-21       -> data/raw/outlook/<year>/
  python3 -I code/fetch.py primary       # outlook files, IC 2019-04-28 .. last listed
  python3 -I code/fetch.py prospective   # outlook files, IC 2026-12-06 .. 2027-02-28 (run in 2027)

Manifests: data/raw/manifest_<what>.tsv (path, bytes, sha256, server Last-Modified, fetched UTC).
"""
import hashlib
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
RAW = RUN / "data" / "raw"
UA = {"User-Agent": "research-lab (open-data study)"}
OUT_BASE = "https://www.star.nesdis.noaa.gov/pub/socd/mecb/crw/data/outlook/v5/nc/v1/outlook"
VS_BASE = "https://coralreefwatch.noaa.gov/product/vs/data"
STATIONS = {
    "melanesia": ["chesterfield_islands", "eastern_new_caledonia", "fiji", "papua_new_guinea", "solomon_islands",
                  "vanuatu", "west_papua", "western_new_caledonia"],
    "micronesia": ["eastern_fsm", "gilbert_islands", "guam", "marshall_islands", "nauru", "northern_cnmi", "palau",
                   "phoenix_islands", "western_fsm"],
    "polynesia": ["austral_islands", "easter_island", "marquesas_islands", "northern_cook_islands",
                  "northern_line_islands", "northern_tonga", "pitcairn", "samoas", "society_archipelago",
                  "southern_cook_islands", "southern_line_islands", "southern_tonga", "tuamotu_archipelago", "tuvalu",
                  "wallis_futuna"],
    "us_pacific_remote_islands": ["howland_baker", "johnston_atoll", "wake_atoll"],
    "hawaii_stratum": ["hawaii", "nwhi"],
}
PAT = re.compile(r"(cfsv2_outlook-(\d{3})perc_4mon-and-wkly_v5_icwk(\d{8})_for_\d{8}to\d{8}\.nc)\s+"
                 r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2})")


def get(url, tries=4, timeout=180):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
                lm = r.headers.get("Last-Modified", "")
                cl = r.headers.get("Content-Length")
            if cl is not None and int(cl) != len(data):
                raise IOError(f"short read {len(data)} of {cl}")
            return data, lm
        except Exception as e:  # noqa: BLE001
            if k == tries - 1:
                raise
            print(f"  retry {k + 1} {url}: {e}", flush=True)
            time.sleep(10 * (k + 1))


def save(path, data, lm, man):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    man.write(f"{path.relative_to(RUN)}\t{len(data)}\t{hashlib.sha256(data).hexdigest()}\t{lm}\t"
              f"{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ}\n")
    man.flush()


def listing(year):
    html, _ = get(f"{OUT_BASE}/{year}/")
    text = re.sub(r"<[^>]*>", " ", html.decode("utf-8", "replace"))
    rows = [(m.group(1), m.group(2), m.group(3), m.group(4)) for m in PAT.finditer(text)]
    out = RAW / "listings" / f"{year}.tsv"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("file\tperc\ticwk\tserver_modified\n" + "".join("\t".join(r) + "\n" for r in rows))
    return rows


def fetch_outlook(what):
    lo, hi = {"pilot": ("20110101", "20111231"), "secondary": ("20110101", "20190421"),
              "primary": ("20190428", "20991231"),
              "prospective": ("20261206", "20270228")}[what]
    years = range(int(lo[:4]), min(int(hi[:4]), datetime.now().year) + 1)
    suffix = ""
    if len(sys.argv) > 3:                       # optional year range, for parallel streams: primary 2019 2020
        y0, y1 = int(sys.argv[2]), int(sys.argv[3])
        years = [y for y in years if y0 <= y <= y1]
        suffix = f"_{y0}"
    n_new = n_have = 0
    with open(RAW / f"manifest_{what}{suffix}.tsv", "a") as man:
        for y in years:
            rows = [r for r in listing(y) if lo <= r[2] <= hi]
            time.sleep(1)
            print(f"{y}: {len(rows)} files listed in range", flush=True)
            for fn, perc, ic, lm_list in rows:
                p = RAW / "outlook" / str(y) / fn
                if p.exists() and p.stat().st_size > 100_000:
                    n_have += 1
                    continue
                data, lm = get(f"{OUT_BASE}/{y}/{fn}")
                if data[:4] != b"\x89HDF":
                    raise IOError(f"not an HDF5/NetCDF4 file: {fn}")
                save(p, data, lm, man)
                n_new += 1
                time.sleep(0.25)
    print(f"{what}: {n_new} downloaded, {n_have} already present", flush=True)


def fetch_stations():
    with open(RAW / "manifest_stations.tsv", "a") as man:
        for grp, names in STATIONS.items():
            for s in names:
                data, lm = get(f"{VS_BASE}/{s}.txt")
                if not data.startswith(b"Name:"):
                    raise IOError(f"unexpected station file {s}")
                save(RAW / "stations" / f"{s}.txt", data, lm, man)
                print(f"{grp}/{s}: {len(data)} bytes", flush=True)
                time.sleep(2)
        for name, url in [("vs_polygons.json", "https://coralreefwatch.noaa.gov/product/vs_v3/vs_polygons.json"),
                          ("RONI.ascii.txt", "https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt")]:
            data, lm = get(url, timeout=300)
            save(RAW / "meta" / name, data, lm, man)
            time.sleep(2)


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "stations":
        fetch_stations()
    else:
        fetch_outlook(what)
