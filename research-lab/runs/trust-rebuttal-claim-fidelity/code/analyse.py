"""H1 and secondaries (plan sections 1, 3, 4).

    python3 -I code/analyse.py   -> results/tables/analysis.json, results/tables/aggregates.tsv

Reads data/claims_verified.jsonl (verifier calls) and data/validation/final.tsv (adjudicated labels).
"""
import collections
import csv
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parse  # noqa: E402
from verify import PRIMARY  # noqa: E402

RUN = parse.RUN
SEED = 20261208
B = 2000
BAR = 0.05


def theta(N, val, unclear_as_not=False):
    """N: {'U': n, 'F': n}; val: {'U': [labels], 'F': [labels]} with labels in fulfilled/not/unclear/not_claim."""
    num = den = 0.0
    for k in ("U", "F"):
        labs = val[k]
        if not labs:
            return None
        g = sum(1 for x in labs if x != "not_claim") / len(labs)
        bad = sum(1 for x in labs if x == "not" or (unclear_as_not and x == "unclear")) / len(labs)
        num += N[k] * bad
        den += N[k] * g
    return num / den if den else None


def boot(claims, val_items, unclear_as_not=False, seed=SEED):
    """Resample articles in the population and, independently, validation items (one per article) per stratum."""
    rng = random.Random(seed)
    by_art = collections.defaultdict(lambda: {"U": 0, "F": 0})
    for c in claims:
        by_art[c["base"]][c["call"]] += 1
    arts = list(by_art)
    vs = {k: [lab for s, lab in val_items if s == k] for k in ("U", "F")}
    out = []
    for _ in range(B):
        N = {"U": 0, "F": 0}
        for _a in range(len(arts)):
            a = by_art[arts[rng.randrange(len(arts))]]
            N["U"] += a["U"]
            N["F"] += a["F"]
        v = {k: [vs[k][rng.randrange(len(vs[k]))] for _ in vs[k]] for k in ("U", "F")}
        t = theta(N, v, unclear_as_not)
        if t is not None:
            out.append(t)
    out.sort()
    return {"lower_one_sided_95": out[int(0.05 * len(out))], "upper_one_sided_95": out[int(0.95 * len(out)) - 1],
            "two_sided_95": [out[int(0.025 * len(out))], out[int(0.975 * len(out)) - 1]], "n_finite": len(out)}


def period(published):
    y = int(published[:4])
    return "to 2019" if y <= 2019 else ("2020-2022" if y <= 2022 else "2023 on")


def main():
    allc = [json.loads(line) for line in open(os.path.join(RUN, "data", "claims_verified.jsonl"))]
    for i, c in enumerate(allc):
        c["claim_id"] = i
    claims = [c for c in allc if c["type"] in PRIMARY and c.get("call") in ("U", "F")]
    final = list(csv.DictReader(open(os.path.join(RUN, "data", "validation", "final.tsv")), delimiter="\t"))
    def lab(r):
        return "not_claim" if r["q1"] == "N" else r["q2"].lower()
    val_items = [(r["stratum"], lab(r)) for r in final]
    val = {k: [x for s, x in val_items if s == k] for k in ("U", "F")}
    N = {k: sum(1 for c in claims if c["call"] == k) for k in ("U", "F")}
    vj = json.load(open(os.path.join(RUN, "results", "tables", "validation.json")))
    genuine = {k: sum(1 for x in val[k] if x != "not_claim") for k in ("U", "F")}
    th = theta(N, val)
    ci = boot(claims, val_items)
    guards = {"a_fewer_than_200_claims": len(claims) < 200, "b_kappa_q2_below_0.60": vj["kappa_q2"] < 0.60,
              "c_fewer_than_40_genuine_in_a_stratum": min(genuine.values()) < 40}
    if any(guards.values()):
        verdict = "Inconclusive (guard)"
    elif ci["lower_one_sided_95"] > BAR:
        verdict = "Supported"
    elif ci["upper_one_sided_95"] < BAR:
        verdict = "Refuted"
    else:
        verdict = "Inconclusive"
    res = {"H1": {"n_claims": len(claims), "n_articles": len({c["base"] for c in claims}),
                  "n_versions": len({c["doi"] for c in claims}), "N": N, "genuine_in_validation": genuine,
                  "theta": th, "ci": ci, "guards": guards, "verdict": verdict,
                  "ppv_U_not": sum(1 for x in val["U"] if x == "not") / len(val["U"]),
                  "F_genuine_not": sum(1 for x in val["F"] if x == "not") / len(val["F"]),
                  "extraction_precision": {k: genuine[k] / len(val[k]) for k in ("U", "F")}}}
    sec = {}
    sec["S1_raw_share_U"] = N["U"] / (N["U"] + N["F"])
    def raw_and_pooled(sub):
        n = {k: sum(1 for c in sub if c["call"] == k) for k in ("U", "F")}
        tot = n["U"] + n["F"]
        return {"n": tot, "U": n["U"], "raw_share_U": n["U"] / tot if tot else None,
                "theta_pooled_correction": theta(n, val) if tot else None}
    sec["S2_by_type"] = {t: raw_and_pooled([c for c in claims if c["type"] == t]) for t in PRIMARY}
    sec["S3_by_venue"] = {v: raw_and_pooled([c for c in claims if c["venue"] == v])
                          for v in sorted({c["venue"] for c in claims})}
    cnt = [c for c in claims if c.get("count_ok") is not None]
    sec["S4_count_fidelity"] = {"n": len(cnt), "count_short": sum(1 for c in cnt if not c["count_ok"]),
                                "share_short": (sum(1 for c in cnt if not c["count_ok"]) / len(cnt)) if cnt else None}
    sec["S5_unclear_as_not"] = {"theta": theta(N, val, unclear_as_not=True),
                                "ci": boot(claims, val_items, unclear_as_not=True)}
    sec["S6_without_modal"] = raw_and_pooled([c for c in claims if not c["modal_all"]])
    sec["S7_by_period"] = {p: raw_and_pooled([c for c in claims if period(c["published"]) == p])
                           for p in ("to 2019", "2020-2022", "2023 on")}
    s8 = [c for c in allc if c["type"] == "SECTION_ADD" and c.get("call") in ("U", "F")]
    sec["S8_section_add"] = {"n": len(s8), "U": sum(1 for c in s8 if c["call"] == "U"),
                             "raw_share_U": (sum(1 for c in s8 if c["call"] == "U") / len(s8)) if s8 else None}
    s9 = [c for c in claims if c.get("strict") in ("U", "F")]
    sec["S9_strict_labelled"] = {"n": len(s9), "strict_U": sum(1 for c in s9 if c["strict"] == "U"),
                                 "lenient_U_among_them": sum(1 for c in s9 if c["call"] == "U")}
    sec["supplementary_claims_excluded"] = sum(1 for c in allc if c["type"].startswith("SUPP_"))
    res["secondary"] = sec
    json.dump(res, open(os.path.join(RUN, "results", "tables", "analysis.json"), "w"), indent=1)
    with open(os.path.join(RUN, "results", "tables", "aggregates.tsv"), "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["dimension", "value", "claims", "verifier_U"])
        for dim, key in (("type", "type"), ("venue", "venue")):
            for v in sorted({c[key] for c in claims}):
                sub = [c for c in claims if c[key] == v]
                w.writerow([dim, v, len(sub), sum(1 for c in sub if c["call"] == "U")])
        for p in ("to 2019", "2020-2022", "2023 on"):
            sub = [c for c in claims if period(c["published"]) == p]
            w.writerow(["period", p, len(sub), sum(1 for c in sub if c["call"] == "U")])
    print(json.dumps(res["H1"], indent=1))


if __name__ == "__main__":
    main()
