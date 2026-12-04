"""Matcher precision and recall from the G7 labels (plan.md sections 4-5), weighted by inverse sampling probability.

  venv/bin/python -I code/g7_metrics.py   -> results/tables/g7_metrics.json, data/g7/error_audit.json
"""
import json
import sys
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
G7 = RUN / "data" / "g7"
TAB = RUN / "results" / "tables"
LINKED = ("s1_rule_link", "s2_llm_link")


def metrics(key, labels, pop):
    strata = sorted(pop)
    p = {}
    for s in strata:
        ids = [i for i, k in key.items() if k["stratum"] == s and i in labels]
        p[s] = (np.mean([labels[i] == "SAME" for i in ids]) if ids else 0.0, len(ids))
    tp = sum(pop[s] * p[s][0] for s in strata if s in LINKED)
    nl = sum(pop[s] for s in strata if s in LINKED)
    allsame = sum(pop[s] * p[s][0] for s in strata)
    return dict(precision=tp / nl if nl else float("nan"), recall=tp / allsame if allsame else float("nan"),
                same_rate_by_stratum={s: dict(rate=float(p[s][0]), n=p[s][1], population=pop[s]) for s in strata})


def boot(key, labels, pop, b=2000, seed=20261205):
    rng = np.random.default_rng(seed)
    by = {s: [i for i, k in key.items() if k["stratum"] == s and i in labels] for s in pop}
    pr, rc = [], []
    for _ in range(b):
        res = {}
        for s, ids in by.items():
            pick = [ids[j] for j in rng.integers(0, len(ids), len(ids))] if ids else []
            res.update({f"{x}#{n}": labels[x] for n, x in enumerate(pick)})
        k2 = {i: key[i.split("#")[0]] for i in res}  # key rows for the resampled ids
        m = metrics(k2, res, pop)
        pr.append(m["precision"])
        rc.append(m["recall"])
    return tuple(map(float, np.percentile(pr, [2.5, 97.5]))), tuple(map(float, np.percentile(rc, [2.5, 97.5])))


def load_labels(p):
    return {r["id"]: r["label"] for r in json.loads(Path(p).read_text())}


def main():
    key = json.loads((G7 / "key.json").read_text())
    pop = {s: v["population"] for s, v in json.loads((TAB / "g7_strata.json").read_text()).items()}
    final = load_labels(G7 / "final_labels.json")
    m = metrics(key, final, pop)
    pci, rci = boot(key, final, pop)
    out = dict(precision_adjudicated=m["precision"], precision_ci=pci, recall_adjusted=m["recall"], recall_ci=rci,
               recall_scope="blocked pairs only (true matches missed by blocking are not counted)",
               same_rate_by_stratum=m["same_rate_by_stratum"], n_labelled=len(final))
    for lab in ("A", "B"):
        f = G7 / f"labels_{lab}.json"
        if f.exists():
            mm = metrics(key, load_labels(f), pop)
            out[f"labeller_{lab}"] = dict(precision=mm["precision"], recall=mm["recall"])
    fl = [dict(id=i, **key[i]) for i in key if key[i]["link"] == 1 and final.get(i) == "DIFFERENT"]
    ms = [dict(id=i, **key[i]) for i in key if key[i]["link"] == 0 and final.get(i) == "SAME"]
    (G7 / "error_audit.json").write_text(json.dumps(dict(false_links=fl, misses=ms), indent=1))
    out["false_links_in_sample"], out["misses_in_sample"] = len(fl), len(ms)
    (TAB / "g7_metrics.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "same_rate_by_stratum"}, indent=1))


if __name__ == "__main__":
    main()
