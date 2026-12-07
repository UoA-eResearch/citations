"""G2 coverage and G3 hand traces and invariants. The hand traces re-read the raw parquet with pyarrow (not DuckDB) and
recompute pairs by hand.

  venv/bin/python -I code/gates.py   -> results/tables/coverage.json, results/tables/hand_traces.json
"""
import functools
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib as L  # noqa: E402

sys.path.insert(0, str(L.RUN.parents[1] / "tools"))
from coverage import Coverage  # noqa: E402

cp = L.TAB / "coverage.json"
if cp.exists():
    cp.unlink()
for stage, c in json.loads((L.TAB / "coverage_build.json").read_text()).items():
    cv = Coverage(stage, cp)
    cv.add_counts(ok=c["ok"], drops={k: v for k, v in c["drop_reasons"].items() if v})
    cv.save()
H = pd.read_csv(L.DATA / "hdd.csv")
cv = Coverage("S5 EDBs with a weather centroid", cp)
cv.add_counts(ok=H["edb"].nunique(), drops={"EDB name not in the 2026 geospatial layer": 29 - H["edb"].nunique()})
cv.save()

t = pq.read_table(L.PARQUET, columns=["edb", "disc_yr", "schedule", "section", "category", "sub_category", "description",
                                      "fcast_yr", "value", "network"])
NP = pd.read_csv(L.DATA / "network_pairs.csv", keep_default_na=False, na_values=[""])
SP = pd.read_csv(L.DATA / "substation_pairs.csv", keep_default_na=False, na_values=[""])
rnd = random.Random(L.SEED)


def AND(*ms):
    return functools.reduce(pc.and_kleene, ms)


traces = []
ok_np = NP[(NP["h"] == 5) & NP["v"].between(2013, 2021) & (NP["status"] == "ok")]
for i in rnd.sample(list(ok_np.index), 3):
    r = ok_np.loc[i]
    m_f = AND(pc.equal(t["edb"], r["edb"]), pc.equal(t["disc_yr"], float(r["v"])), pc.equal(t["fcast_yr"], float(r["y"])),
              pc.is_in(t["description"], value_set=pa.array(["Maximum coincident system demand", "Maximum coincident system demand [MW]", "Sch 12c Maximum coincident system demand [MW]"])), pc.starts_with(t["schedule"], "SCHEDULE 12c"))
    m_a = AND(pc.equal(t["edb"], r["edb"]), pc.equal(t["disc_yr"], float(r["y"])), pc.equal(t["network"], "All"),
              pc.equal(t["description"], "Maximum coincident system demand"), pc.starts_with(t["schedule"], "SCHEDULE 9e"))
    f = t.filter(m_f)["value"].to_pylist(); a = t.filter(m_a)["value"].to_pylist()
    traces.append(dict(level="network", edb=r["edb"], vintage=int(r["v"]), target=int(r["y"]), raw_forecast=f, raw_realised=a,
                       pipeline_r=float(r["r"]), hand_r=math.log(f[0] / a[0]), match=len(f) == 1 and len(a) == 1 and abs(math.log(f[0] / a[0]) - r["r"]) < 1e-12))
ok_sp = SP[SP["status"] == "ok"]
for i in rnd.sample(list(ok_sp.index), 3):
    r = ok_sp.loc[i]
    def get(v, name, desc):
        m = AND(pc.equal(t["edb"], r["edb"]), pc.equal(t["disc_yr"], float(v)), pc.equal(t["sub_category"], name),
                pc.equal(t["description"], desc), pc.starts_with(t["schedule"], "SCHEDULE 12b"))
        return t.filter(m)["value"].to_pylist()
    u = get(r["v"], r["name_v"], "Utilisation of Installed Firm Capacity +5 years %")
    c5 = get(r["v"], r["name_v"], "Installed Firm Capacity +5 years (MVA)")
    pk = get(r["t"], r["name_t"], "Current Peak Load (MVA)") or get(r["t"], r["name_t"], "Current peak load (MVA)")
    uu = u[0] / 100 if u[0] > 3 else u[0]
    hr = math.log(uu * c5[0] / pk[0])
    traces.append(dict(level="substation", edb=r["edb"], vintage=int(r["v"]), name_v=r["name_v"], name_t=r["name_t"],
                       raw_util5=u, raw_cap5=c5, raw_peak_target=pk, pipeline_r=float(r["r"]), hand_r=hr,
                       match=abs(hr - r["r"]) < 1e-12))
inv = dict(
    network_targets_le_2026=bool((NP.loc[NP["status"] == "ok", "y"] <= 2026).all()),
    network_pairs_unique=not NP.duplicated(["edb", "v", "h"]).any(),
    substation_pairs_one_to_one=bool(not SP.duplicated(["edb", "v", "name_v"]).any() and not SP.duplicated(["edb", "v", "name_t"]).any()),
    r_recomputed_network=bool(np.allclose(np.log(ok_np["forecast"] / ok_np["realised"]), ok_np["r"])),
    r_recomputed_substation=bool(np.allclose(np.log(ok_sp["util5_p"] * ok_sp["cap5"] / ok_sp["realised"]), ok_sp["r"])),
    h0_median_abs=float(NP[(NP["h"] == 0) & (NP["status"] == "ok")]["r"].abs().median()),
    realised_9e_range_mw=[float(NP.loc[NP["status"] == "ok", "realised"].min()), float(NP.loc[NP["status"] == "ok", "realised"].max())],
    substation_peak_range_mva=[float(ok_sp["realised"].min()), float(ok_sp["realised"].max())],
    substation_peak_p1_p99=[float(ok_sp["realised"].quantile(0.01)), float(ok_sp["realised"].quantile(0.99))])
out = dict(hand_traces=traces, invariants=inv)
(L.TAB / "hand_traces.json").write_text(json.dumps(out, indent=1, default=float))
print(json.dumps(out, indent=1, default=float))
