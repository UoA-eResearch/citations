"""OSM candidates for matching (plan.md section 5 item 2).

  venv/bin/python -I code/osm_extract.py   -> data/osm_candidates.jsonl (one line per element)

Keeps every element whose name, name:mi, official_name, alt_name or old_name folds to the key of a target name
(cohorts R and P, the pilot set, every official macronised name), or that carries ref:linz:place_id. Geometry is
kept as a point list (nodes: the node; ways: their nodes; relations: their member ways' nodes, second pass) so that the
5 km rule can use the nearest point.
"""
import csv
import json
import sys
from pathlib import Path

import osmium

sys.path.insert(0, str(Path(__file__).resolve().parent))
from names import fold, has_macron  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
PBF = RUN / "data" / "raw" / "osm" / "new-zealand-261204.osm.pbf"
OUT = RUN / "data" / "osm_candidates.jsonl"
NAME_KEYS = ("name", "name:mi", "official_name", "alt_name", "old_name")
KEEP_TAGS = NAME_KEYS + ("ref:linz:place_id", "wikidata", "place", "natural", "waterway", "water", "historic",
                         "heritage", "leisure", "boundary", "landuse", "harbour", "mountain_pass", "type")


def targets():
    keys = set()
    for f in ("cohort.csv", "pilot_names.csv"):
        for r in csv.DictReader(open(RUN / "results" / "tables" / f, encoding="utf-8")):
            keys.add(fold(r["name"]))
    for r in csv.DictReader(open(RUN / "data" / "raw" / "gazetteer" / "gaz_20261206.csv", encoding="utf-8-sig")):
        if r["status"].startswith("Official") and has_macron(r["name"]):
            keys.add(fold(r["name"]))
            if " / " in r["name"]:          # dual names: each part may be mapped alone
                keys.update(fold(p) for p in r["name"].split(" / "))
    keys.discard("")
    return keys


def wanted(tags, keys):
    if "ref:linz:place_id" in tags:
        return True
    for k in NAME_KEYS:
        v = tags.get(k)
        if v:
            for part in v.split(";"):
                if fold(part) in keys:
                    return True
    return False


def main():
    keys = targets()
    print(f"{len(keys)} target keys", flush=True)
    found, rel_ways = {}, {}
    for obj in osmium.FileProcessor(str(PBF)).with_locations():
        tags = dict(obj.tags)
        if not tags or not wanted(tags, keys):
            continue
        t = {k: v for k, v in tags.items() if k in KEEP_TAGS}
        if obj.is_node():
            found[("n", obj.id)] = dict(type="node", id=obj.id, tags=t, pts=[[obj.location.lat, obj.location.lon]],
                                        version=obj.version, timestamp=obj.timestamp.isoformat())
        elif obj.is_way():
            pts = [[n.location.lat, n.location.lon] for n in obj.nodes if n.location.valid()]
            found[("w", obj.id)] = dict(type="way", id=obj.id, tags=t, pts=pts[:: max(1, len(pts) // 200)],
                                        version=obj.version, timestamp=obj.timestamp.isoformat())
        elif obj.is_relation():
            ways = [m.ref for m in obj.members if m.type == "w"]
            nodes = [m.ref for m in obj.members if m.type == "n"]
            found[("r", obj.id)] = dict(type="relation", id=obj.id, tags=t, pts=[], version=obj.version,
                                        timestamp=obj.timestamp.isoformat(), member_ways=len(ways))
            for w in ways:
                rel_ways.setdefault(w, []).append(obj.id)
            for n in nodes:
                rel_ways.setdefault(-n, []).append(obj.id)   # negative key = node member
    print(f"pass 1: {len(found)} elements, {len(rel_ways)} relation members", flush=True)
    if rel_ways:
        for obj in osmium.FileProcessor(str(PBF)).with_locations():
            if obj.is_way() and obj.id in rel_ways:
                pts = [[n.location.lat, n.location.lon] for n in obj.nodes if n.location.valid()]
                for rid in rel_ways[obj.id]:
                    found[("r", rid)]["pts"].extend(pts[:: max(1, len(pts) // 50)])
            elif obj.is_node() and -obj.id in rel_ways:
                for rid in rel_ways[-obj.id]:
                    found[("r", rid)]["pts"].append([obj.location.lat, obj.location.lon])
    with open(OUT, "w", encoding="utf-8") as fh:
        for v in found.values():
            fh.write(json.dumps(v, ensure_ascii=False) + "\n")
    print(f"wrote {len(found)} candidates to {OUT}", flush=True)


if __name__ == "__main__":
    main()
