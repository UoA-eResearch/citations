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


CATS = ("not_claim", "not", "unclear", "fulfilled")
INTERVAL = "union"   # D2: lower bound = min(percentile, Jeffreys), upper = max (results/tables/synthetic_coverage.json)


def shares(labs):
    return {c: sum(1 for x in labs if x == c) / len(labs) for c in CATS}


def theta_p(N, P, unclear_as_not=False):
    """N: {stratum: claims}; P: {stratum: {category: share}}."""
    num = sum(N[k] * (P[k]["not"] + (P[k]["unclear"] if unclear_as_not else 0)) for k in N)
    den = sum(N[k] * (1 - P[k]["not_claim"]) for k in N)
    return num / den if den else None


def theta(N, val, unclear_as_not=False):
    """N: {stratum: n}; val: {stratum: [labels]} with labels in fulfilled/not/unclear/not_claim."""
    if any(not val.get(k) for k in N if N[k]):
        return None
    return theta_p({k: N[k] for k in N if N[k]}, {k: shares(val[k]) for k in N if N[k]}, unclear_as_not)


def dirichlet(rng, labs):
    g = [rng.gammavariate(sum(1 for x in labs if x == c) + 0.5, 1.0) for c in CATS]
    t = sum(g)
    return {c: v / t for c, v in zip(CATS, g)}


def boot(claims, val_items, unclear_as_not=False, seed=SEED):
    """Resample articles in the population; for the validation shares either resample items within each stratum
    (plan: 'percentile') or draw them from Dirichlet(counts + 0.5) ('jeffreys'). Returns both and their union."""
    rng = random.Random(seed)
    strata = sorted({s for s, _ in val_items})
    by_art = collections.defaultdict(lambda: collections.Counter())
    for c in claims:
        by_art[c["base"]][c["stratum"]] += 1
    arts = list(by_art)
    vs = {k: [lab for s, lab in val_items if s == k] for k in strata}
    pct, jef = [], []
    for _ in range(B):
        N = collections.Counter()
        for _a in range(len(arts)):
            N.update(by_art[arts[rng.randrange(len(arts))]])
        N = {k: N.get(k, 0) for k in strata}
        v = {k: [vs[k][rng.randrange(len(vs[k]))] for _ in vs[k]] for k in strata}
        t = theta(N, v, unclear_as_not)
        if t is not None:
            pct.append(t)
        t = theta_p(N, {k: dirichlet(rng, vs[k]) for k in strata}, unclear_as_not)
        if t is not None:
            jef.append(t)
    def bounds(x):
        x.sort()
        return {"lower_one_sided_95": x[int(0.05 * len(x))], "upper_one_sided_95": x[int(0.95 * len(x)) - 1],
                "two_sided_95": [x[int(0.025 * len(x))], x[int(0.975 * len(x)) - 1]], "n_finite": len(x)}
    p, j = bounds(pct), bounds(jef)
    u = {"lower_one_sided_95": min(p["lower_one_sided_95"], j["lower_one_sided_95"]),
         "upper_one_sided_95": max(p["upper_one_sided_95"], j["upper_one_sided_95"]),
         "two_sided_95": [min(p["two_sided_95"][0], j["two_sided_95"][0]),
                          max(p["two_sided_95"][1], j["two_sided_95"][1])]}
    return {"percentile": p, "jeffreys": j, "union": u, "used": INTERVAL, **{k: v for k, v in
            ({"percentile": p, "jeffreys": j, "union": u}[INTERVAL]).items() if k != "n_finite"}}


def period(published):
    y = int(published[:4])
    return "to 2019" if y <= 2019 else ("2020-2022" if y <= 2022 else "2023 on")


def main():
    allc = [json.loads(line) for line in open(os.path.join(RUN, "data", "claims_verified.jsonl"))]
    v1 = [json.loads(line) for line in open(os.path.join(RUN, "data", "claims_verified_v1.jsonl"))]
    for i, (c, o) in enumerate(zip(allc, v1)):
        c["claim_id"] = i
        c["stratum"] = "UL" if (o["call"] == "F" and c["call"] == "U") else c["call"]   # D2
    claims = [c for c in allc if c["type"] in PRIMARY and c.get("call") in ("U", "F")]
    final = list(csv.DictReader(open(os.path.join(RUN, "data", "validation", "final.tsv")), delimiter="\t"))
    def lab(r):
        return "not_claim" if r["q1"] == "N" else r["q2"].lower()
    val_items = [(r["stratum"], lab(r)) for r in final]
    strata = sorted({s for s, _ in val_items})
    val = {k: [x for s, x in val_items if s == k] for k in strata}
    N = {k: sum(1 for c in claims if c["stratum"] == k) for k in strata}
    assert sum(N.values()) == len(claims), (N, len(claims))
    vj = json.load(open(os.path.join(RUN, "results", "tables", "validation.json")))
    genuine = {k: sum(1 for x in val[k] if x != "not_claim") for k in strata}
    th = theta(N, val)
    ci = boot(claims, val_items)
    guards = {"a_fewer_than_200_claims": len(claims) < 200, "b_kappa_q2_below_0.60": vj["kappa_q2"] < 0.60,
              "c_fewer_than_40_genuine_in_a_stratum": min(genuine["U"], genuine["F"]) < 40}
    if any(guards.values()):
        verdict = "Inconclusive (guard)"
    elif ci["lower_one_sided_95"] > BAR:
        verdict = "Supported"
    elif ci["upper_one_sided_95"] < BAR:
        verdict = "Refuted"
    else:
        verdict = "Inconclusive"
    def as_planned(ci_p):
        return ("Supported" if ci_p["lower_one_sided_95"] > BAR else "Refuted" if ci_p["upper_one_sided_95"] < BAR
                else "Inconclusive")
    res = {"H1": {"n_claims": len(claims), "n_articles": len({c["base"] for c in claims}),
                  "n_versions": len({c["doi"] for c in claims}), "N": N, "validation_n": {k: len(val[k]) for k in strata},
                  "genuine_in_validation": genuine, "theta": th, "ci": ci, "guards": guards, "verdict": verdict,
                  "verdict_with_each_interval": {m: ("Inconclusive (guard)" if any(guards.values()) else as_planned(ci[m]))
                                                 for m in ("percentile", "jeffreys", "union")},
                  "share_genuine_not_by_stratum": {k: sum(1 for x in val[k] if x == "not") / len(val[k]) for k in strata},
                  "extraction_precision": {k: genuine[k] / len(val[k]) for k in strata}}}
    sec = {}
    sec["S1_raw_share_U"] = sum(1 for c in claims if c["call"] == "U") / len(claims)
    def raw_and_pooled(sub):
        n = {k: sum(1 for c in sub if c["stratum"] == k) for k in strata}
        tot = sum(n.values())
        nu = sum(1 for c in sub if c["call"] == "U")
        return {"n": tot, "U": nu, "raw_share_U": nu / tot if tot else None,
                "theta_pooled_correction": theta(n, val) if tot else None}
    sec["S2_by_type"] = {t: raw_and_pooled([c for c in claims if c["type"] == t]) for t in PRIMARY}
    sec["S3_by_venue"] = {v: raw_and_pooled([c for c in claims if c["venue"] == v])
                          for v in sorted({c["venue"] for c in claims})}
    cnt = [c for c in claims if c.get("count_ok") is not None]
    sec["S4_count_fidelity"] = {"n": len(cnt), "count_short": sum(1 for c in cnt if not c["count_ok"]),
                                "share_short": (sum(1 for c in cnt if not c["count_ok"]) / len(cnt)) if cnt else None}
    sec["S5_unclear_as_not"] = {"theta": theta(N, val, unclear_as_not=True),
                                "ci": boot(claims, val_items, unclear_as_not=True)}
    # D3 (post-result): the first-run counterfactual uses the v1 strata and the original 320 adjudicated labels
    ff = list(csv.DictReader(open(os.path.join(RUN, "data", "validation", "final_first_run.tsv")), delimiter="\t"))
    vf = {k: [lab(r) for r in ff if r["stratum"] == k] for k in ("U", "F")}
    sec["D2_link_fix_as_first_run"] = {"note": "verifier v1 calls (platform DOIs and image files counted as links), "
                                               "original 320-item validation labels",
                                       "N": {"U": N["U"], "F": N["F"] + N.get("UL", 0)},
                                       "theta": theta({"U": N["U"], "F": N["F"] + N.get("UL", 0)}, vf)}
    sec["S6_note"] = ("sentence-level modal claims are almost absent (one in the main set, in a version that also has a "
                      "non-modal claim of the same type), so S6 removes nothing")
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
