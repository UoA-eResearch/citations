"""Match Gazetteer names to OSM elements (plan.md section 0, rules 1-4; Appendix A).

  venv/bin/python -I code/match.py pilot    -> results/tables/pilot_matches.csv
  venv/bin/python -I code/match.py cohort   -> results/tables/cohort_matches.csv (G2 stage "osm_match")

The fidelity of a match is not computed here (history.py and analyse.py do that).
"""
import csv
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from names import fold  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
TAB = RUN / "results" / "tables"
CAND = RUN / "data" / "osm_candidates.jsonl"
WD = RUN / "data" / "wikidata_p5104.json"
sys.path.insert(0, str(RUN.parents[1] / "tools"))
from coverage import Coverage  # noqa: E402

NAME_KEYS = ("name", "name:mi", "official_name", "alt_name", "old_name")
MAX_KM = 5.0
MAX_ID_KM = 50.0   # D4
GROUPS = [  # (group, Gazetteer feat_type words, OSM test)
    ("water-flow", ("stream", "river", "creek", "canal", "drain", "waterfall", "rapid"),
     lambda t: "waterway" in t or (t.get("natural") == "water" and t.get("water") in ("river", "stream"))),
    ("water-body", ("lake", "lagoon", "pond", "tarn", "reservoir", "swamp", "wetland"),
     lambda t: t.get("natural") in ("water", "wetland") or "water" in t or t.get("landuse") == "reservoir"),
    ("coast-water", ("bay", "cove", "harbour", "inlet", "estuary", "channel", "passage", "sound", "bight", "gulf"),
     lambda t: t.get("natural") in ("bay", "strait", "water") or t.get("place") == "sea" or "harbour" in t or "water" in t),
    ("coast-land", ("point", "cape", "headland", "beach", "spit", "reef", "rock", "island", "islet", "peninsula", "bank"),
     lambda t: t.get("natural") in ("cape", "peninsula", "beach", "reef", "rock", "bare_rock", "shoal")
     or t.get("place") in ("island", "islet")),
    ("relief", ("hill", "peak", "mountain", "range", "ridge", "saddle", "spur", "valley", "gully", "plateau", "flat",
                "basin", "cliff", "pass"),
     lambda t: t.get("natural") in ("peak", "hill", "ridge", "saddle", "valley", "cliff", "plateau") or t.get("mountain_pass") == "yes"),
    ("populated", ("locality", "suburb", "town", "city", "village", "settlement", "place"),
     lambda t: "place" in t),
    ("historic", ("historic", "pā"),
     lambda t: "historic" in t or "heritage" in t or t.get("place") == "locality"),
    ("protected", ("reserve", "conservation", "forest", "park", "sanctuary", "wilderness"),
     lambda t: t.get("leisure") in ("nature_reserve", "park") or t.get("boundary") == "protected_area" or t.get("landuse") == "forest"),
]


def group_of(feat_type):
    f = feat_type.lower()
    for g, words, test in GROUPS:
        if any(w in f for w in words):
            return g, test
    return "other", (lambda t: True)


def km(lat1, lon1, lat2, lon2):
    p = math.pi / 180
    a = (math.sin((lat2 - lat1) * p / 2) ** 2
         + math.cos(lat1 * p) * math.cos(lat2 * p) * math.sin((lon2 - lon1) * p / 2) ** 2)
    return 12742 * math.asin(math.sqrt(a))


def load_candidates():
    els, by_key, by_ref, by_qid = [], {}, {}, {}
    for line in open(CAND, encoding="utf-8"):
        e = json.loads(line)
        k = len(els)
        els.append(e)
        keys = set()
        for nk in NAME_KEYS:
            for part in (e["tags"].get(nk) or "").split(";"):
                if part.strip():
                    keys.add(fold(part))
        for kk in keys:
            by_key.setdefault(kk, []).append(k)
        ref = e["tags"].get("ref:linz:place_id")
        if ref:
            by_ref.setdefault(ref.strip(), []).append(k)
        q = e["tags"].get("wikidata")
        if q:
            by_qid.setdefault(q.strip(), []).append(k)
    return els, by_key, by_ref, by_qid


def run(names, out_csv, stage):
    els, by_key, by_ref, by_qid = load_candidates()
    qid_of = {}
    if WD.exists():
        for row in json.loads(WD.read_text()):
            qid_of.setdefault(row["name_id"], set()).add(row["qid"])
    claims = {}   # element index -> list of (distance, name_id, route)
    rejected = []
    for r in names:
        lat, lon = float(r["lat"]), float(r["lon"])
        grp, test = group_of(r["feat_type"])
        hits = {}
        for k in by_ref.get(r["name_id"], []):   # D3: the OSM tag carries the Gazetteer name_id, never feat_id
            hits[k] = "ref:linz:place_id"
        for q in qid_of.get(r["name_id"], ()):
            for k in by_qid.get(q, []):
                hits.setdefault(k, "wikidata")
        for k in by_key.get(fold(r["name"]), []):
            if k in hits:
                continue
            e = els[k]
            if not e["pts"]:
                continue
            d = min(km(lat, lon, p[0], p[1]) for p in e["pts"])
            ok_class = test(e["tags"])
            if d <= MAX_KM and ok_class:
                hits[k] = "name+place"
            elif d <= 4 * MAX_KM:   # near misses, kept for the G7 audit of non-matches
                rejected.append(dict(name_id=r["name_id"], osm_type=e["type"], osm_id=e["id"], distance_km=round(d, 3),
                                     reason="class" if d <= MAX_KM else "distance", osm_name=e["tags"].get("name", "")))
        for k, route in hits.items():
            e = els[k]
            d = min((km(lat, lon, p[0], p[1]) for p in e["pts"]), default=float("nan"))
            if route != "name+place" and d == d and d > MAX_ID_KM:   # D4: an identifier that far is a tagging error
                rejected.append(dict(name_id=r["name_id"], osm_type=e["type"], osm_id=e["id"], distance_km=round(d, 3),
                                     reason="identifier beyond 50 km", osm_name=e["tags"].get("name", "")))
                continue
            claims.setdefault(k, []).append((d if d == d else 1e9, r["name_id"], route))
    owner = {k: min(v)[1] for k, v in claims.items()}   # rule 3: an element claimed twice goes to the nearest name
    rows = []
    for k, v in claims.items():
        for d, nid, route in v:
            if owner[k] == nid:
                e = els[k]
                rows.append(dict(name_id=nid, osm_type=e["type"], osm_id=e["id"], route=route,
                                 distance_km=round(d, 3) if d < 1e8 else "", osm_name=e["tags"].get("name", ""),
                                 osm_class=";".join(f"{a}={e['tags'][a]}" for a in ("place", "natural", "waterway",
                                                    "water", "historic", "leisure", "boundary") if a in e["tags"])))
    matched = {x["name_id"] for x in rows}
    cov = Coverage(stage, TAB / "coverage.json")
    for r in names:
        cov.attempt(r["name_id"])
        if r["name_id"] in matched:
            cov.ok(r["name_id"])
        else:
            cov.drop(r["name_id"], "no OSM element matched")
    cov.save()
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["name_id", "osm_type", "osm_id", "route", "distance_km", "osm_name", "osm_class"])
        w.writeheader()
        w.writerows(sorted(rows, key=lambda x: (int(x["name_id"]), x["osm_type"], x["osm_id"])))
    with open(str(out_csv).replace("_matches.csv", "_rejected.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["name_id", "osm_type", "osm_id", "distance_km", "reason", "osm_name"])
        w.writeheader()
        w.writerows(rejected)
    print(f"{len(names)} names, {len(matched)} matched, {len(rows)} element matches, {len(rejected)} near misses "
          f"-> {out_csv.name}")


def main():
    which = sys.argv[1]
    if which == "pilot":
        names = list(csv.DictReader(open(TAB / "pilot_names.csv", encoding="utf-8")))
        run(names, TAB / "pilot_matches.csv", "osm_match_pilot")
    elif which == "cohort":
        names = list(csv.DictReader(open(TAB / "cohort.csv", encoding="utf-8")))
        run(names, TAB / "cohort_matches.csv", "osm_match")


if __name__ == "__main__":
    main()
