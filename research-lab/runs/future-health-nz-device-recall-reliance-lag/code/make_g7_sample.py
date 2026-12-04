"""G7/G4 validation sample (plan.md sections 4-5): 400 primary candidate pairs in five strata of 80, seed 20261205.
Writes blind item files for two labellers (independently shuffled order and A/B sides) and a key file (not shown).

  venv/bin/python -I code/make_g7_sample.py   -> data/g7/items_A.json, items_B.json, items_C_all.json, key.json,
                                                  results/tables/g7_strata.json
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import match as M  # noqa: E402
from llm_adjudicate import nz_block, os_block  # noqa: E402

OUT = M.DATA / "g7"
OUT.mkdir(parents=True, exist_ok=True)
rows = [json.loads(line) for line in open(M.DATA / "primary" / "candidates.jsonl")]


def stratum(r):
    if r["link_kind"] == "rule":
        return "s1_rule_link"
    if r["link_kind"] == "llm":
        return "s2_llm_link"
    if r["decision"] == "band":
        return "s3_band_not_linked"
    if r["P"] >= 30:
        return "s4_below_band_P30"
    return "s5_other_blocked"


by = {}
for r in rows:
    by.setdefault(stratum(r), []).append(r)
rng = random.Random(20261205)
sample, sizes = [], {}
for s in sorted(by):
    pool = by[s]
    k = min(80, len(pool))
    sizes[s] = dict(population=len(pool), sampled=k)
    sample += [dict(r, stratum=s) for r in rng.sample(pool, k)]
rng.shuffle(sample)
nz = {a["id"]: a for a in M.load("nz")}
osd = {"tga": {a["id"]: a for a in M.load("tga")}, "fda": {a["id"]: a for a in M.load("fda")}}
key, blocks = {}, {}
for n, r in enumerate(sample, 1):
    pid = f"p{n:04d}"
    key[pid] = dict(nz=r["nz"], src=r["src"], os=r["os"], stratum=r["stratum"], link=r["link"])
    blocks[pid] = (nz_block(nz[r["nz"]]), os_block(osd[r["src"]][r["os"]], r["src"]))


def items(seed):
    g = random.Random(seed)
    ids = list(blocks)
    g.shuffle(ids)
    out = []
    for pid in ids:
        a, b = blocks[pid]
        if g.random() < 0.5:
            a, b = b, a
        out.append(dict(id=pid, record_a=a, record_b=b))
    return out


(OUT / "items_A.json").write_text(json.dumps(items(101), indent=1))
(OUT / "items_B.json").write_text(json.dumps(items(202), indent=1))
(OUT / "items_C_all.json").write_text(json.dumps(items(303), indent=1))
(OUT / "key.json").write_text(json.dumps(key, indent=1))
(M.RUN / "results" / "tables" / "g7_strata.json").write_text(json.dumps(sizes, indent=1))
print(json.dumps(sizes, indent=1), Counter(k["stratum"] for k in key.values()))
