"""Coverage of the theta interval on synthetic worlds with a known answer (D2), at the main set's structure:
2,379 claims in 1,847 articles, verifier U share 0.113, 160 validation items per stratum.

    python3 -I code/synthetic_coverage.py  -> results/tables/synthetic_coverage.json

Methods: 'percentile' = plan section 1 (resample articles; resample validation items with replacement);
'jeffreys' = same article resample, validation shares drawn from Dirichlet(counts + 0.5);
'union' = lower bound the smaller of the two, upper bound the larger (D2).
Reports, per scenario, how often the one-sided 95% lower bound is <= truth and the upper bound >= truth.
"""
import json, os
import numpy as np

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N_ART, N_CLAIM, P_U, NV = 1847, 2379, 0.113, 160
CATS = ("not_claim", "not", "fulfilled")

def world(rng, ppv, f_not, g_u, g_f):
    k = np.ones(N_ART, int); extra = rng.choice(N_ART, N_CLAIM - N_ART, replace=True)
    np.add.at(k, extra, 1)
    art = np.repeat(np.arange(N_ART), k)
    isu = rng.random(N_CLAIM) < P_U
    u_per = np.bincount(art, weights=isu, minlength=N_ART); f_per = np.bincount(art, weights=~isu, minlength=N_ART)
    pu = np.array([1 - g_u, ppv, g_u - ppv]); pf = np.array([1 - g_f, f_not, g_f - f_not])
    cu = rng.multinomial(NV, pu); cf = rng.multinomial(NV, pf)
    true = (P_U * ppv + (1 - P_U) * f_not) / (P_U * g_u + (1 - P_U) * g_f)
    return u_per, f_per, cu, cf, true

def theta(NU, NF, pu, pf):
    return (NU * pu[..., 1] + NF * pf[..., 1]) / (NU * (1 - pu[..., 0]) + NF * (1 - pf[..., 0]))

def interval(rng, u_per, f_per, cu, cf, method, B=1000):
    idx = rng.integers(0, N_ART, size=(B, N_ART))
    NU = u_per[idx].sum(1); NF = f_per[idx].sum(1)
    if method == "percentile":
        pu = rng.multinomial(NV, cu / NV, size=B) / NV; pf = rng.multinomial(NV, cf / NV, size=B) / NV
    else:
        pu = rng.dirichlet(cu + 0.5, size=B); pf = rng.dirichlet(cf + 0.5, size=B)
    t = np.sort(theta(NU, NF, pu, pf))
    t = t[np.isfinite(t)]
    return t[int(0.05 * len(t))], t[int(0.95 * len(t)) - 1]

def main():
    rng = np.random.default_rng(20261208)
    out = []
    M = ("percentile", "jeffreys", "union")
    for ppv in (0.2, 0.35, 0.5):
        for f_not in (0.005, 0.015, 0.03):
            for g_u, g_f in ((0.6, 0.85), (0.45, 0.75), (0.75, 0.9)):
                if ppv > g_u:
                    continue
                res = {"ppv": ppv, "f_not": f_not, "g_u": g_u, "g_f": g_f}
                ok = {m: [0, 0] for m in M}; S = 400
                for _ in range(S):
                    u_per, f_per, cu, cf, true = world(rng, ppv, f_not, g_u, g_f)
                    b = {m: interval(rng, u_per, f_per, cu, cf, m) for m in ("percentile", "jeffreys")}
                    b["union"] = (min(b["percentile"][0], b["jeffreys"][0]), max(b["percentile"][1], b["jeffreys"][1]))
                    for m in M:
                        ok[m][0] += b[m][0] <= true; ok[m][1] += b[m][1] >= true
                for m in M:
                    res[m] = {"lower_cov": ok[m][0] / S, "upper_cov": ok[m][1] / S}
                res["true_theta"] = true
                out.append(res); print(json.dumps(res), flush=True)
    summ = {m: {"min_lower_cov": min(r[m]["lower_cov"] for r in out), "min_upper_cov": min(r[m]["upper_cov"] for r in out)}
            for m in M}
    json.dump({"sims_per_scenario": 400, "boot_draws": 1000, "scenarios": out, "summary": summ},
              open(os.path.join(RUN, "results", "tables", "synthetic_coverage.json"), "w"), indent=1)
    print("SUMMARY", json.dumps(summ))


if __name__ == "__main__":
    main()
