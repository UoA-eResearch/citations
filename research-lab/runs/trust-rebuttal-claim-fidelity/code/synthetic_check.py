"""Synthetic check of theta and its bootstrap (known answer), at the pilot's scale.

    python3 -I code/synthetic_check.py [--sims 200]  -> results/tables/synthetic_check.json
"""
import json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyse  # noqa: E402

def world(rng, n_art=2500, p_u=0.07, ppv=0.35, f_not=0.015, g_u=0.6, g_f=0.85):
    claims = []
    for a in range(n_art):
        for _ in range(1 + (rng.random() < 0.25)):
            claims.append({"base": a, "call": "U" if rng.random() < p_u else "F"})
    def lab(k):
        r = rng.random()
        if k == "U":
            return "not_claim" if r < 1 - g_u else ("not" if r < 1 - g_u + ppv else "fulfilled")
        return "not_claim" if r < 1 - g_f else ("not" if r < 1 - g_f + f_not else "fulfilled")
    val = [("U", lab("U")) for _ in range(160)] + [("F", lab("F")) for _ in range(160)]
    true = (p_u * ppv + (1 - p_u) * f_not) / (p_u * g_u + (1 - p_u) * g_f)
    return claims, val, true

def main():
    sims = int(sys.argv[sys.argv.index("--sims") + 1]) if "--sims" in sys.argv else 200
    analyse.B = 400
    rng = random.Random(7)
    cover = cover_lo = 0
    bias = []
    for s in range(sims):
        claims, val, true = world(rng)
        N = {k: sum(1 for c in claims if c["call"] == k) for k in ("U", "F")}
        v = {k: [x for t, x in val if t == k] for k in ("U", "F")}
        th = analyse.theta(N, v)
        ci = analyse.boot(claims, val, seed=s)
        bias.append(th - true)
        cover += ci["two_sided_95"][0] <= true <= ci["two_sided_95"][1]
        cover_lo += ci["lower_one_sided_95"] <= true
    res = {"sims": sims, "boot_draws": analyse.B, "true_theta": true, "mean_bias": sum(bias) / len(bias),
           "coverage_two_sided_95": cover / sims, "coverage_one_sided_lower_95": cover_lo / sims}
    json.dump(res, open(os.path.join(analyse.RUN, "results", "tables", "synthetic_check.json"), "w"), indent=1)
    print(res)

if __name__ == "__main__":
    main()
