"""G3 hand traces: re-derive selected numbers by an independent path from the raw files.

  python -I code/hand_traces.py   -> results/tables/hand_traces.json

Only counts and sha256 prefixes of identifiers are written (plan section 8: no object identifiers, titles or images
of A, B or C records are committed).

T1  The one DPLA stratum with events in window T (UIUC Library): recount nA, yA, nB, yB with pyarrow, not DuckDB.
T2  Three of its withdrawn A records: id present in the raw 2023-10 export, absent from the raw 2024-04 export.
T3  Mantel-Haenszel RD per window and the DDD recomputed by hand from strata.tsv.
T4  MIA's one event in window T: the raw object JSON at the two boundary commits.
T5  Met: three A objects counted as public-domain flips, re-read from the raw CSVs.
T6  UIUC provider continuity (added 2026-12-08 after the results, to back a G3 statement): how many of the
    provider's records of every type kept their id, and whether any withdrawn A or B object record reappears in the
    same hub under a new id with the same normalised title (and the same identifier).
"""
import csv
import hashlib
import json
import os
import random
import re
import sys

import pyarrow.compute as pc
import pyarrow.dataset as ds
import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lexicon  # noqa: E402
import mia_walk  # noqa: E402

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLIM = os.path.join(RUN, "data", "slim")
H = lambda s: hashlib.sha256(str(s).encode()).hexdigest()[:12]  # noqa: E731
HUB, DP = "Illinois Digital Heritage Hub", "University of Illinois at Urbana-Champaign Library"
csv.field_size_limit(1 << 30)


def t1_t2():
    t0 = ds.dataset(os.path.join(SLIM, "dpla_2023-10")).to_table(
        columns=["id", "hub", "dp", "cls", "objcue", "has_obj"],
        filter=(pc.field("hub") == HUB) & (pc.field("dp") == DP)).to_pylist()
    # t1 is looked up by id across ALL strata, as analyse.py does: a first version looked only inside the same
    # stratum and counted 3 records whose dataProvider was renamed ("... at Urbana-Champaign" -> "... Urbana-Champaign")
    # as lost images; they kept their thumbnails
    want0 = __import__("pyarrow").array(sorted({r["id"] for r in t0}))
    ids1 = ds.dataset(os.path.join(SLIM, "dpla_2024-04")).to_table(
        columns=["id", "has_obj", "dp"], filter=pc.field("id").isin(want0)).to_pylist()
    obj1 = {r["id"]: r["has_obj"] for r in ids1}
    moved = sum(1 for r in ids1 if r["dp"] != DP)
    # ids that moved to another stratum still count as present: check against the full t1 id set for this stratum's ids
    want = {r["id"] for r in t0}
    present_anywhere = set()
    for p in sorted(os.listdir(os.path.join(SLIM, "dpla_2024-04"))):
        if p.endswith(".parquet"):
            col = pq.read_table(os.path.join(SLIM, "dpla_2024-04", p), columns=["id"]).column("id")
            present_anywhere |= set(pc.filter(col, pc.is_in(col, value_set=__import__("pyarrow").array(sorted(want)))).to_pylist())
    c = {"nA": 0, "yA": 0, "nB": 0, "yB": 0}
    gone_a = []
    for r in t0:
        if not r["objcue"] or r["cls"] not in ("A", "B"):
            continue
        gone = r["id"] not in present_anywhere
        lost = (not gone) and r["has_obj"] and not obj1.get(r["id"], False)
        c["n" + r["cls"]] += 1
        c["y" + r["cls"]] += int(gone or lost)
        if gone and r["cls"] == "A":
            gone_a.append(r["id"])
    stored = None
    for row in csv.DictReader(open(os.path.join(RUN, "results", "tables", "strata.tsv")), delimiter="\t"):
        if row["window"] == "T" and row["hub"] == HUB and row["dp"] == DP:
            stored = {k: int(row[k]) for k in ("nA", "yA", "nB", "yB")}
    rng = random.Random(20261208)
    pick = sorted(gone_a)
    rng.shuffle(pick)
    pick = pick[:3]
    raw = {}
    for month in ("2023-10", "2024-04"):
        found = set()
        md = os.path.join(RUN, "data", "dpla", month)
        for p in sorted(x for x in os.listdir(md) if x.endswith(".parquet")):
            pf = pq.ParquetFile(os.path.join(md, p))
            for rg in range(pf.metadata.num_row_groups):
                col = pf.read_row_group(rg, columns=["doc.id"]).column("doc").combine_chunks().field("id")
                found |= set(pc.filter(col, pc.is_in(col, value_set=__import__("pyarrow").array(pick))).to_pylist())
        raw[month] = found
    t2 = [{"id_sha12": H(i), "in_raw_2023_10": i in raw["2023-10"], "in_raw_2024_04": i in raw["2024-04"]} for i in pick]
    return {"recount": c, "stored": stored, "match": c == stored,
            "t0_records_present_at_t1_under_another_dataProvider": moved}, t2


def t6():
    import pyarrow as pa
    t0 = ds.dataset(os.path.join(SLIM, "dpla_2023-10")).to_table(
        columns=["id", "cls", "objcue", "ntitle", "ident"],
        filter=(pc.field("hub") == HUB) & (pc.field("dp") == DP)).to_pylist()
    ids0 = {r["id"] for r in t0}
    t1 = ds.dataset(os.path.join(SLIM, "dpla_2024-04")).to_table(
        columns=["id", "dp", "ntitle", "ident"], filter=pc.field("hub") == HUB).to_pylist()
    present = set()
    for p in sorted(os.listdir(os.path.join(SLIM, "dpla_2024-04"))):
        if p.endswith(".parquet"):
            col = pq.read_table(os.path.join(SLIM, "dpla_2024-04", p), columns=["id"]).column("id")
            present |= set(pc.filter(col, pc.is_in(col, value_set=pa.array(sorted(ids0)))).to_pylist())
    new1 = [r for r in t1 if r["id"] not in ids0]
    by_title = {}
    for r in new1:
        by_title.setdefault(r["ntitle"] or "", []).append(r)
    gone = [r for r in t0 if r["objcue"] and r["cls"] in ("A", "B") and r["id"] not in present]
    t_only = t_and_id = 0
    for r in gone:
        cands = by_title.get(r["ntitle"] or "\x00", [])
        if cands:
            t_only += 1
            if r["ident"] and any(c["ident"] == r["ident"] for c in cands):
                t_and_id += 1
    return {"t0_records_all_types": len(t0), "t0_records_with_id_present_at_t1": len(present),
            "withdrawn_A_B_object_records": len(gone),
            "of_which_new_id_in_hub_same_title": t_only, "of_which_same_title_and_identifier": t_and_id}


def t3():
    rows = [r for r in csv.DictReader(open(os.path.join(RUN, "results", "tables", "strata.tsv")), delimiter="\t")
            if r["window"] in ("T", "P1", "P2") and r["eligible"] == "True"]
    rd = {}
    for w in ("T", "P1", "P2"):
        num = den = 0.0
        for r in rows:
            if r["window"] != w:
                continue
            nA, yA, nB, yB = (float(r[k]) for k in ("nA", "yA", "nB", "yB"))
            wt = nA * nB / (nA + nB)
            num += wt * (yA / nA - yB / nB)
            den += wt
        rd[w] = num / den
    ddd = rd["T"] - (rd["P1"] + rd["P2"]) / 2
    a = json.load(open(os.path.join(RUN, "results", "tables", "analysis.json")))["H1"]
    return {"RD_by_hand": rd, "DDD_by_hand": ddd, "RD_stored": a["RD"], "DDD_stored": a["DDD"],
            "match": abs(ddd - a["DDD"]) < 1e-12 and all(abs(rd[w] - a["RD"][w]) < 1e-12 for w in rd)}


def t4():
    a = {r["oid"]: r for r in pq.read_table(os.path.join(SLIM, "mia", "mia_2023-10-01.parquet")).to_pylist()}
    b = {r["oid"]: r for r in pq.read_table(os.path.join(SLIM, "mia", "mia_2024-04-01.parquet")).to_pylist()}
    ev = []
    for oid, r in a.items():
        if not (r["present"] and r["in_scope"] and r["cls"] in ("A", "B")):
            continue
        r1 = b.get(oid)
        gone = not (r1 and r1["present"])
        lost = (not gone) and ((r["image_valid"] and not r1["image_valid"]) or (not r["restricted"] and r1["restricted"]))
        if gone or lost:
            ev.append((oid, r["cls"], "W" if gone else "L"))
    bnd = json.load(open(os.path.join(SLIM, "mia", "mia_boundaries.json")))
    repo = os.path.join(RUN, "data", "mia", "collection.git")
    out = []
    for oid, cls, kind in ev:
        fields = {}
        for d in ("2023-10-01", "2024-04-01"):
            tr = mia_walk.tree(repo, bnd[d]["commit"])
            path = {os.path.basename(p)[:-5]: s for p, s in tr.items()}.get(oid)
            if path is None:
                fields[d] = None
                continue
            raw = mia_walk.read_blobs(repo, [path])[path]
            try:
                j = json.loads(raw.decode("utf-8", "replace"))
            except json.JSONDecodeError:
                fields[d] = {"file_present": True, "bytes": len(raw), "parses_as_json": False}
                continue
            fields[d] = {"file_present": True, "bytes": len(raw), "parses_as_json": True,"image": j.get("image"), "rights_type": j.get("rights_type"),
                         "restricted": j.get("restricted"), "image_copyright_present": bool(j.get("image_copyright"))}
        out.append({"oid_sha12": H(oid), "cls": cls, "kind": kind, "raw_fields": fields})
    return {"events": out, "n_events": len(ev)}


def t5():
    v = json.load(open(os.path.join(RUN, "data", "met", "met_versions.json")))["versions"]["test"]
    f0, f1 = (os.path.join(RUN, "data", "met", f"MetObjects_{x[0]}.csv") for x in v)

    def read(p):
        out = {}
        with open(p, encoding="utf-8-sig", newline="", errors="replace") as fh:
            for r in csv.DictReader(fh):
                out[r["Object ID"]] = r
        return out
    a, b = read(f0), read(f1)
    flips = []
    for oid, r in a.items():
        g = lambda k: (r.get(k) or "").strip()  # noqa: E731
        if g("Is Public Domain").lower() != "true" or oid not in b or (b[oid].get("Is Public Domain") or "").strip().lower() != "false":
            continue
        dept = g("Department")
        if re.match(r"^(photographs|drawings and prints)$", dept, re.I):
            continue
        # same fields as met.py (plan section 2.3), assembled here independently
        culture = " | ".join(x for x in (g("Culture"), g("Artist Display Name"), g("Artist Nationality")) if x)
        place = " | ".join(x for x in (g("Country"), g("Region"), g("Subregion"), g("State"), g("County"), g("City")) if x)
        text = " | ".join(x for x in (g("Title"), g("Object Name"), g("Classification"), g("Period")) if x)
        c, _ = lexicon.classify(culture, "", place, text, dept)
        if c == "A":
            flips.append(oid)
    rng = random.Random(20261208)
    pick = sorted(flips)
    rng.shuffle(pick)
    stored = json.load(open(os.path.join(RUN, "results", "tables", "met_s3.json")))["counts"]["T"]["A"]["pd_flip"]
    return {"A_pd_flips_independent_read": len(flips), "stored": stored,
            "sample": [{"oid_sha12": H(o), "pd_t0": a[o]["Is Public Domain"], "pd_t1": b[o]["Is Public Domain"],
                        "gallery_t0_present": bool(a[o].get("Gallery Number")),
                        "gallery_t1_present": bool(b[o].get("Gallery Number"))} for o in pick[:3]]}


def main():
    r1, r2 = t1_t2()
    res = {"T1_uiuc_recount": r1, "T2_raw_presence": r2, "T3_mh_by_hand": t3(), "T4_mia_event": t4(), "T5_met": t5(),
           "T6_uiuc_continuity": t6()}
    json.dump(res, open(os.path.join(RUN, "results", "tables", "hand_traces.json"), "w"), indent=1, default=str)
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
