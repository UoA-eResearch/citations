"""S10 (plan section 3): misclassification-corrected difference-in-differences.

  python3 -I code/s10.py   -> results/tables/s10.json

Implemented after H1 was known (D6): analyse.py deferred S10 to the validation step and nothing computed it.
The rule is the plan's: each group's observed approval share in each period is corrected with that group's
sensitivity (Se) and specificity (Sp) from the adjudicated validation sample,
    corrected = (observed - (1 - Sp)) / (Se + Sp - 1),
and S10 = (PLOS post - PLOS pre) - (comparator post - comparator pre), on the analysis panel's eligible
(indigenous_focus) articles. No regression adjustment (the corrected quantity is a share, not an article label).
Se and Sp are the stratum-weighted values used by validation.py score (articles where the classifier or the truth
says indigenous_focus; yes = focus and approval yes). They are assumed equal across periods.
Interval: percentile bootstrap (B = 2000, seed 20261207) that resamples (a) validation articles within each
(stratum, group) cell and recomputes Se and Sp, and (b) eligible articles within each group x period cell.
Resamples where Se + Sp - 1 <= 0.05 for either group are counted and dropped.
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validation as V  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
TAB = RUN / "results" / "tables"
POST = {"2022", "2023", "2024", "2025"}
PRE = {"2018", "2019", "2020"}


def sesp(samp, A, ADJ, lab, pop, sn, grp):
    tp = fp = fn = tn = 0.0
    for p, s, g in samp:
        if g != grp:
            continue
        w = pop[f"{s}|{g}"] / sn[f"{s}|{g}"]
        t = ADJ.get(p, A[p])
        c = lab[p]
        tf, pf = t["focus"] == "indigenous_focus", c["focus"] == "indigenous_focus"
        if tf or pf:
            ty = tf and t["community_approval"] == "yes"
            py = pf and c["community_approval"] == "yes"
            tp += w * (ty and py); fp += w * (py and not ty); fn += w * (ty and not py); tn += w * (not ty and not py)
    return (tp / (tp + fn) if tp + fn else None), (tn / (tn + fp) if tn + fp else None)


def corr(obs, se, sp):
    return (obs - (1 - sp)) / (se + sp - 1)


def main():
    samp = [tuple(l.split("\t")[:3]) for l in (V.V / "sample.tsv").read_text().splitlines()[1:]]
    A, ADJ = V.readj(V.V / "labeller_A.jsonl"), V.readj(V.V / "adjudicated.jsonl")
    allrows = V.rows()
    lab = {r["pmcid"]: r for r in allrows}
    pop = Counter(V.stratum(r) + "|" + r["group"] for r in allrows)
    sn = Counter(f"{s}|{g}" for _, s, g in samp)
    cells = {}
    for r in allrows:
        if r["focus"] != "indigenous_focus" or r["year"] not in POST | PRE:
            continue
        cells.setdefault((r["group"], r["year"] in POST), []).append(int(r["community_approval"] == "yes"))

    def estimate(samp_, cells_):
        sn_ = Counter(f"{s}|{g}" for _, s, g in samp_)
        out = {}
        for g in ("plos", "comparator"):
            se, sp = sesp(samp_, A, ADJ, lab, pop, sn_, g)
            if se is None or sp is None or se + sp - 1 <= 0.05:
                return None
            obs = {post: sum(cells_[(g, post)]) / len(cells_[(g, post)]) for post in (False, True)}
            out[g] = {"se": se, "sp": sp, "obs_pre": obs[False], "obs_post": obs[True],
                      "corr_pre": corr(obs[False], se, sp), "corr_post": corr(obs[True], se, sp)}
        out["did_corrected"] = (out["plos"]["corr_post"] - out["plos"]["corr_pre"]) - \
                               (out["comparator"]["corr_post"] - out["comparator"]["corr_pre"])
        out["did_observed"] = (out["plos"]["obs_post"] - out["plos"]["obs_pre"]) - \
                              (out["comparator"]["obs_post"] - out["comparator"]["obs_pre"])
        return out

    pt = estimate(samp, cells)
    rng = random.Random(20261207)
    by_cell = {}
    for t in samp:
        by_cell.setdefault((t[1], t[2]), []).append(t)
    bs, dropped = [], 0
    for _ in range(2000):
        s2 = [x for v in by_cell.values() for x in rng.choices(v, k=len(v))]
        c2 = {k: rng.choices(v, k=len(v)) for k, v in cells.items()}
        e = estimate(s2, c2)
        if e is None:
            dropped += 1
            continue
        bs.append(e["did_corrected"])
    bs.sort()
    q = lambda a: bs[int(round(a * (len(bs) - 1)))]  # noqa: E731
    res = {"point": pt, "ci90": [q(0.05), q(0.95)], "ci95": [q(0.025), q(0.975)], "B": 2000, "dropped": dropped,
           "cells_n": {f"{g}/{'post' if p else 'pre'}": len(v) for (g, p), v in cells.items()}}
    (TAB / "s10.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({"did_corrected": pt["did_corrected"], "did_observed": pt["did_observed"], "ci90": res["ci90"],
                      "ci95": res["ci95"], "dropped": dropped,
                      "se_sp": {g: [round(pt[g]["se"], 3), round(pt[g]["sp"], 3)] for g in ("plos", "comparator")}}))


if __name__ == "__main__":
    main()
