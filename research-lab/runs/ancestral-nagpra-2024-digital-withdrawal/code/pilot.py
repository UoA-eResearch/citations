"""Pilot (plan section 2.3): class counts and reading samples from the DPLA 2022-01 pilot part. No outcomes.

Usage: python -I code/pilot.py SLIMDIR PARTDIR OUTDIR [n_per_class]
"""
import json, os, random, sys
import duckdb
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract_dpla import join_list  # noqa: E402

slim, partdir, out = sys.argv[1:4]
n = int(sys.argv[4]) if len(sys.argv) > 4 else 100
os.makedirs(out, exist_ok=True)
con = duckdb.connect()
con.execute(f"CREATE VIEW s AS SELECT * FROM read_parquet('{slim}/*.parquet')")
print("physical by class", con.execute("SELECT cls, count(*) FROM s WHERE (physical OR objcue) GROUP BY cls ORDER BY cls").fetchall())
print("all by class", con.execute("SELECT cls, count(*) FROM s GROUP BY cls ORDER BY cls").fetchall())
st = con.execute("""SELECT hub, dp, sum((cls='A')::INT) a, sum((cls='B')::INT) b, sum((cls='C')::INT) c, count(*) n
    FROM s WHERE (physical OR objcue) GROUP BY hub, dp HAVING a >= 10 AND b >= 10 ORDER BY a DESC""").fetchall()
print("strata with >=10 A and >=10 B (physical):", len(st))
for r in st[:40]:
    print("  ", r)
print("signals A", con.execute("SELECT sig, count(*) FROM s WHERE (physical OR objcue) AND cls='A' GROUP BY sig ORDER BY 2 DESC LIMIT 12").fetchall())
print("signals B", con.execute("SELECT sig, count(*) FROM s WHERE (physical OR objcue) AND cls='B' GROUP BY sig ORDER BY 2 DESC LIMIT 12").fetchall())
rng = random.Random(1)
want = {}
for k in "ABCO":
    ids = [r[0] for r in con.execute(f"SELECT id FROM s WHERE (physical OR objcue) AND cls='{k}'" + (" AND sig<>''" if k == "O" else "")).fetchall()]
    rng.shuffle(ids)
    for i in ids[:n]:
        want[i] = k
va = pa.array(sorted(want))
rows = []
for p in sorted(x for x in os.listdir(partdir) if x.endswith(".parquet")):
    pf = pq.ParquetFile(os.path.join(partdir, p))
    for rg in range(pf.metadata.num_row_groups):
        t = pf.read_row_group(rg, columns=["doc.id", "doc.provider.name", "doc.dataProvider", "doc.sourceResource.subject.list.element.name",
              "doc.sourceResource.spatial.list.element.name", "doc.sourceResource.title", "doc.sourceResource.description"])
        doc = t.column("doc").combine_chunks()
        f = {doc.type.field(i).name: doc.field(i) for i in range(doc.type.num_fields)}
        m = pc.is_in(f["id"], value_set=va)
        if not pc.any(m).as_py():
            continue
        idx = pc.indices_nonzero(m)
        sr = f["sourceResource"]; srf = {sr.type.field(i).name: sr.field(i) for i in range(sr.type.num_fields)}
        tk = lambda a: pc.take(a, idx).to_pylist()
        for i, dp, ti, su, sp, de in zip(tk(f["id"]), tk(join_list(f["dataProvider"], "name")), tk(join_list(srf["title"])),
                                          tk(join_list(srf["subject"], "name")), tk(join_list(srf["spatial"], "name")),
                                          tk(pc.utf8_slice_codeunits(join_list(srf["description"]), 0, 300))):
            rows.append((want[i], dp, ti, su, sp, de))
sig = dict(con.execute("SELECT id, sig FROM s WHERE id IN (SELECT unnest(?))", [sorted(want)]).fetchall())
for k in "ABCO":
    with open(os.path.join(out, f"sample_{k}.tsv"), "w") as fh:
        for r in rows:
            if r[0] == k:
                fh.write("\t".join(str(x).replace("\t", " ").replace("\n", " ")[:300] for x in r) + "\n")
print("samples written", {k: sum(1 for r in rows if r[0] == k) for k in "ABCO"})
