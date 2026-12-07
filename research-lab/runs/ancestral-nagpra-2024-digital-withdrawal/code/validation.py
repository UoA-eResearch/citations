"""G7 validation of the object classes (plan section 2.4).

Usage:
  python -I code/validation.py sample      # draw the stratified sample from window T's t0 records; write packets
  python -I code/validation.py score       # read labeller and adjudicator files; write results/tables/validation.json

Sampling frame: in-scope t0 records of window T (DPLA 2023-10, MIA 2023-10-01) in strata with at least 10 A and
10 B in-scope records at t0. No outcome is computed here and no t1 table is read. 160 predicted A, 160 B, 80 C and
100 O (fewer if a class has fewer), seed 20261208.

Files (all in data/validation/, git-ignored):
  key.tsv               item, source, stratum, record id, predicted class   (never shown to labellers)
  packets_role1.jsonl   item, text fields; record order shuffled; class list A, B, C, O
  packets_role2.jsonl   same items, another shuffle; class list O, C, B, A (the order-swap probe)
  labels_role1.tsv, labels_role2.tsv   item <TAB> class <TAB> scope (Y/N)   (header line "item\tclass\tscope")
  adjudication_input.jsonl, adjudicated.tsv   items where the two disagree on class or scope; same three columns
Scope (D1 item 2): share of items judged to describe an object, by predicted class and source; reported, not a guard.
"""
import json
import os
import random
import sys

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract_dpla import first_of, join_list  # noqa: E402
from fetch_dpla import FULL  # noqa: E402
import mia_walk  # noqa: E402

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = os.path.join(RUN, "data", "validation")
SEED = 20261208
QUOTA = {"A": 160, "B": 160, "C": 80, "O": 100}


def sample():
    import duckdb
    os.makedirs(V, exist_ok=True)
    con = duckdb.connect()
    d0 = os.path.join(RUN, "data", "slim", "dpla_2023-10", "*.parquet")
    con.execute(f"CREATE VIEW s0 AS SELECT * FROM read_parquet('{d0}') WHERE objcue")  # D1 scope
    con.execute("""CREATE TABLE frame AS SELECT hub, dp FROM s0 GROUP BY hub, dp
                   HAVING sum((cls='A')::INT) >= 10 AND sum((cls='B')::INT) >= 10""")
    dpla = con.execute("""SELECT s0.id, s0.hub, s0.dp, s0.cls FROM s0 JOIN frame USING (hub, dp)
                          WHERE NOT (lower(s0.hub) LIKE '%smithsonian%')""").fetchall()
    mia = pq.read_table(os.path.join(RUN, "data", "slim", "mia", "mia_2023-10-01.parquet")).to_pylist()
    mia = [r for r in mia if r["present"] and r["in_scope"]]
    mia_ok = sum(r["cls"] == "A" for r in mia) >= 10 and sum(r["cls"] == "B" for r in mia) >= 10
    pool = {k: [] for k in QUOTA}
    for i, h, d, c in dpla:
        pool[c].append(("DPLA", f"{h}||{d}", i))
    if mia_ok:
        for r in mia:
            pool[r["cls"]].append(("MIA", "MIA", r["oid"]))
    json.dump({k: len(v) for k, v in pool.items()}, open(os.path.join(V, "frame_sizes.json"), "w"))
    rng = random.Random(SEED)
    picks = []
    for k, q in QUOTA.items():
        items = sorted(pool[k])
        rng.shuffle(items)
        picks += [(k,) + x for x in items[:q]]
    rng.shuffle(picks)
    key = []
    for n, (k, src, stratum, rid) in enumerate(picks):
        key.append({"item": f"V{n + 1:03d}", "source": src, "stratum": stratum, "rid": rid, "pred": k})
    texts = dpla_texts({r["rid"] for r in key if r["source"] == "DPLA"})
    texts.update(mia_texts({r["rid"] for r in key if r["source"] == "MIA"}))
    with open(os.path.join(V, "key.tsv"), "w") as f:
        f.write("item\tsource\tstratum\trid\tpred\n")
        for r in key:
            f.write("\t".join(str(r[c]).replace("\t", " ") for c in ("item", "source", "stratum", "rid", "pred")) + "\n")
    for role, order in (("role1", ["A", "B", "C", "O"]), ("role2", ["O", "C", "B", "A"])):
        items = key[:]
        random.Random(SEED + (1 if role == "role1" else 2)).shuffle(items)
        with open(os.path.join(V, f"packets_{role}.jsonl"), "w") as f:
            for r in items:
                t = texts[r["rid"]]
                f.write(json.dumps({"item": r["item"], "class_order": order, **t}, ensure_ascii=False) + "\n")
    print({k: sum(1 for r in key if r["pred"] == k) for k in QUOTA}, "items", len(key),
          "MIA in frame" if mia_ok else "MIA not in frame")


def dpla_texts(ids):
    out = {}
    md = os.path.join(RUN, "data", "dpla", "2023-10")
    want = pa.array(sorted(ids))
    for p in sorted(x for x in os.listdir(md) if x.endswith(".parquet")):
        pf = pq.ParquetFile(os.path.join(md, p))
        for rg in range(pf.metadata.num_row_groups):
            ids0 = pf.read_row_group(rg, columns=["doc.id"]).column("doc").combine_chunks().field("id")
            if not pc.any(pc.is_in(ids0, value_set=want)).as_py():
                continue
            # read exactly the leaf columns fetch_dpla.py downloaded (other leaves are holes in the sparse file)
            t = pf.read_row_group(rg, columns=[c for c in FULL if c.startswith("doc.id") or
                                               c.startswith("doc.sourceResource.") and "type" not in c
                                               and "identifier" not in c])
            doc = t.column("doc").combine_chunks()
            f = {doc.type.field(i).name: doc.field(i) for i in range(doc.type.num_fields)}
            mask = pc.is_in(f["id"], value_set=want)
            idx = pc.indices_nonzero(mask)
            sr = f["sourceResource"]
            srf = {sr.type.field(i).name: sr.field(i) for i in range(sr.type.num_fields)}
            take = lambda a: pc.take(a, idx).to_pylist()  # noqa: E731
            ii = take(f["id"])
            ti = take(join_list(srf["title"]))
            su = take(join_list(srf["subject"], "name"))
            pl = take(pc.binary_join_element_wise(join_list(srf["spatial"], "name"),
                                                  join_list(srf["spatial"], "country"), " | "))
            de = take(pc.utf8_slice_codeunits(join_list(srf["description"]), 0, 600))
            co = take(join_list(srf["collection"], "title"))
            for k in range(len(ii)):
                out[ii[k]] = {"title": ti[k], "culture": "", "subjects": su[k], "places": pl[k],
                              "department": "", "collection": co[k], "description": de[k]}
    missing = ids - set(out)
    if missing:
        raise SystemExit(f"{len(missing)} sampled DPLA ids not found in the 2023-10 files")
    return out


def mia_texts(oids):
    if not oids:
        return {}
    repo = os.path.join(RUN, "data", "mia", "collection.git")
    b = json.load(open(os.path.join(RUN, "data", "slim", "mia", "mia_boundaries.json")))["2023-10-01"]["commit"]
    tr = mia_walk.tree(repo, b)
    paths = {os.path.basename(p)[:-5]: s for p, s in tr.items()}
    blobs = mia_walk.read_blobs(repo, sorted({paths[o] for o in oids}))
    out = {}
    for o in oids:
        d = json.loads(blobs[paths[o]].decode("utf-8", "replace"))
        s = lambda k: ("" if d.get(k) is None else str(d.get(k))).strip()  # noqa: E731
        out[o] = {"title": s("title"), "culture": " | ".join(x for x in (s("culture"), s("nationality")) if x),
                  "subjects": s("classification"), "places": " | ".join(x for x in (s("country"), s("continent")) if x),
                  "department": s("department"), "collection": "", "description": s("description")[:600]}
    return out


def read_tsv(path, with_scope=False):
    rows = open(path, encoding="utf-8").read().splitlines()
    assert rows and rows[0].replace(" ", "").lower().startswith("item\tclass"), f"{path}: header 'item\\tclass' missing"
    out, sc = {}, {}
    for r in rows[1:]:
        if r.strip():
            f = r.split("\t")
            out[f[0].strip()] = f[1].strip().upper()
            if len(f) > 2:
                sc[f[0].strip()] = f[2].strip().upper()
    assert set(out.values()) <= {"A", "B", "C", "O"}, f"{path}: class outside A/B/C/O"
    assert set(sc.values()) <= {"Y", "N"}, f"{path}: scope outside Y/N"
    return (out, sc) if with_scope else out


def kappa(a, b, cats=("A", "B", "C", "O")):
    items = sorted(set(a) & set(b))
    n = len(items)
    po = sum(a[i] == b[i] for i in items) / n
    pe = sum((sum(a[i] == c for i in items) / n) * (sum(b[i] == c for i in items) / n) for c in cats)
    return (po - pe) / (1 - pe), n, po


def score():
    key = {}
    for r in open(os.path.join(V, "key.tsv")).read().splitlines()[1:]:
        it, src, st, rid, pred = r.split("\t")
        key[it] = {"source": src, "pred": pred}
    l1, s1 = read_tsv(os.path.join(V, "labels_role1.tsv"), True)
    l2, s2 = read_tsv(os.path.join(V, "labels_role2.tsv"), True)
    assert set(l1) == set(key) == set(l2) == set(s1) == set(s2), "labeller files do not cover the sample exactly"
    ap = os.path.join(V, "adjudicated.tsv")
    adj, adjs = read_tsv(ap, True) if os.path.exists(ap) else ({}, {})
    final, fscope = {}, {}
    for i in key:
        if l1[i] == l2[i]:
            final[i] = l1[i]
        else:
            assert i in adj, f"class disagreement {i} not adjudicated"
            final[i] = adj[i]
        if s1[i] == s2[i]:
            fscope[i] = s1[i]
        else:
            assert i in adjs, f"scope disagreement {i} not adjudicated"
            fscope[i] = adjs[i]
    k, n, po = kappa(l1, l2)
    cats = ("A", "B", "C", "O")
    conf = {p: {f: sum(1 for i in key if key[i]["pred"] == p and final[i] == f) for f in cats} for p in cats}
    prec = {p: (conf[p][p] / sum(conf[p].values())) if sum(conf[p].values()) else None for p in cats}
    # recall weighted to predicted-class sizes in the frame (sizes written by the pipeline at sampling time)
    sizes_path = os.path.join(V, "frame_sizes.json")
    rec = None
    if os.path.exists(sizes_path):
        sz = json.load(open(sizes_path))
        rec = {}
        for c in cats:
            num = sz[c] * (conf[c][c] / max(1, sum(conf[c].values())))
            den = sum(sz[p] * (conf[p][c] / max(1, sum(conf[p].values()))) for p in cats)
            rec[c] = num / den if den else None
    out = {"n": n, "kappa": k, "raw_agreement": po, "order_swap_agreement": po,
           "disagreements": sum(1 for i in key if l1[i] != l2[i]), "precision": prec, "recall_weighted": rec,
           "confusion_pred_by_final": conf,
           "by_source": {s: sum(1 for i in key if key[i]["source"] == s) for s in ("DPLA", "MIA")},
           "scope_kappa": kappa(s1, s2, ("Y", "N"))[0],
           "scope_object_share": {f"{src}:{p}": (sum(fscope[i] == "Y" for i in key if key[i]["source"] == src
                                                     and key[i]["pred"] == p),
                                                 sum(1 for i in key if key[i]["source"] == src and key[i]["pred"] == p))
                                  for src in ("DPLA", "MIA") for p in cats}}
    json.dump(out, open(os.path.join(RUN, "results", "tables", "validation.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"sample": sample, "score": score}[sys.argv[1]]()
