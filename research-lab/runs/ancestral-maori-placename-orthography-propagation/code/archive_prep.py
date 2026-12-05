"""Prepare the irreplaceable inputs for the LFS archive (research-lab/tools/lfs_archive.py, label inputs_20261206).

  venv/bin/python -I code/archive_prep.py   -> data/archive/

OSM histories are copied with mapper identities removed: `user` and `uid` become a per-run index (u1, u2, ...) and
`changeset` a per-run index (c1, c2, ...), so S6's counts can be reproduced without identifying anyone. The Gazetteer
extract, Wikidata labels, GeoNames dump, Overture extract and OSM candidate subset are copied as downloaded (none
carries personal data).
"""
import json
import shutil
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
D = RUN / "data"
OUT = D / "archive"


def main():
    OUT.mkdir(exist_ok=True)
    users, cs = {}, {}
    with open(OUT / "histories_pseudonymised.jsonl", "w", encoding="utf-8") as fh:
        for f in sorted((D / "raw" / "history").glob("*.json")):
            d = json.loads(f.read_text())
            for v in d["elements"]:
                who = str(v.pop("uid", "")) + "|" + str(v.pop("user", ""))
                v["mapper"] = users.setdefault(who, f"u{len(users) + 1}")
                if "changeset" in v:
                    v["changeset"] = cs.setdefault(v["changeset"], f"c{len(cs) + 1}")
            fh.write(json.dumps({"file": f.name, "elements": d["elements"]}, ensure_ascii=False) + "\n")
    for src in ("raw/gazetteer/gaz_20261206.csv", "wikidata_p5104.json", "raw/geonames/NZ.zip", "osm_candidates.jsonl",
                "raw/overture/places.parquet", "raw/overture/divisions.parquet", "raw/overture/divisions_points.parquet"):
        p = D / src
        dst = OUT / src.replace("/", "__")
        shutil.copy2(p, dst)
    print(f"archive prep: {len(list((D / 'raw' / 'history').glob('*.json')))} histories, {len(users)} mappers, "
          f"{len(cs)} changesets pseudonymised -> {OUT}")


if __name__ == "__main__":
    main()
