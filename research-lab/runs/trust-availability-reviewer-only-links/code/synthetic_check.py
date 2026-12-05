"""Synthetic check of H1's estimator and bootstrap CI (plan section 3), run before the deciding analysis.

  python3 -I code/synthetic_check.py [main|pilot] [--sims 500]   -> results/tables/synthetic_summary[_pilot].json

Uses the real harvest's structure only (articles, pointers per article, repository x year band, both groups;
outcomes are never read) and simulates F1 with article random effects (logit SD 1.0):
true within-stratum ratio 3 or 1, DOI-group rate 2% or 5%. Reports the coverage of the true R by the article-cluster
percentile bootstrap (B = 500 per dataset) and the median relative bias. If coverage < 0.90 in any scenario, the
widen factor that restores 0.95 (on the log scale, the smallest factor in 1.00-3.00 by 0.05) is written for analyse.py.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyse as A  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
TAB = RUN / "results" / "tables"
SD = 1.0


def intercept_for(m, rng_u):
    """Logit intercept a with mean(expit(a + u)) = m over the random-effect draws."""
    lo, hi = -15.0, 5.0
    for _ in range(60):
        a = (lo + hi) / 2
        if (1 / (1 + np.exp(-(a + rng_u)))).mean() < m:
            lo = a
        else:
            hi = a
    return (lo + hi) / 2


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "main"
    sims = int(sys.argv[sys.argv.index("--sims") + 1]) if "--sims" in sys.argv else 500
    arts, ptrs, _ = A.load(mode)
    ro, dc = A.groups(ptrs)
    ro = [p for p in ro if p["state"] != "UNVERIFIABLE"]   # structure only; NOT_REACHED kept (all will be checked)
    dc = [p for p in dc if p["state"] != "UNVERIFIABLE"]
    nr, _ = A.article_matrices(ro)
    nd, _ = A.article_matrices(dc)
    print(f"structure: RO {len(nr)} articles {int(nr.sum())} pointers; DOI {len(nd)} articles {int(nd.sum())} pointers", flush=True)
    rng = np.random.default_rng(A.SEED)
    u_ref = rng.normal(0, SD, 200000)
    res = {}
    for true_r in (3.0, 1.0):
        for pd in (0.02, 0.05):
            a_d, a_r = intercept_for(pd, u_ref), intercept_for(min(true_r * pd, 0.95), u_ref)
            los, his, ests = [], [], []
            for s in range(sims):
                ur = rng.normal(0, SD, len(nr))[:, None]
                ud = rng.normal(0, SD, len(nd))[:, None]
                kr = rng.binomial(nr.astype(int), 1 / (1 + np.exp(-(a_r + ur)))).astype(float)
                kd = rng.binomial(nd.astype(int), 1 / (1 + np.exp(-(a_d + ud)))).astype(float)
                R, _, _ = A.ratio_from_totals(nr.sum(0), kr.sum(0), nd.sum(0), kd.sum(0))
                lo, hi, _ = A.boot_ratio(None, None, b=500, seed=s, mats=((nr, kr), (nd, kd)))
                ests.append(R if R else np.nan)
                los.append(lo if lo else np.nan)
                his.append(hi if hi else np.nan)
            ests, los, his = map(np.array, (ests, los, his))
            ok = ~np.isnan(los) & ~np.isnan(ests)
            cover = float(((los <= true_r) & (his >= true_r))[ok].mean()) if ok.any() else None
            widen = 1.0
            if cover is not None and cover < 0.95:
                for f in np.arange(1.0, 3.0001, 0.05):
                    l2 = np.exp(np.log(ests[ok]) - f * (np.log(ests[ok]) - np.log(los[ok])))
                    h2 = np.exp(np.log(ests[ok]) + f * (np.log(his[ok]) - np.log(ests[ok])))
                    if ((l2 <= true_r) & (h2 >= true_r)).mean() >= 0.95:
                        widen = round(float(f), 2)
                        break
                else:
                    widen = 3.0
            res[f"R{true_r:g}_p{pd:g}"] = dict(coverage=cover, median_rel_bias=float(np.nanmedian(ests / true_r - 1)),
                                               valid=int(ok.sum()), sims=sims, widen_to_95=widen)
            print(f"true R {true_r} DOI rate {pd}: coverage {cover}, bias {res[f'R{true_r:g}_p{pd:g}']['median_rel_bias']:.3f}, widen {widen}", flush=True)
    worst = min(v["coverage"] for v in res.values() if v["coverage"] is not None)
    factor = max(v["widen_to_95"] for v in res.values()) if worst < 0.90 else 1.0
    out = dict(scenarios=res, worst_coverage=worst, widen_factor=factor,
               rule="widen if any scenario's coverage < 0.90, by the largest factor restoring 0.95 (plan section 3)",
               structure=dict(ro_articles=len(nr), ro_pointers=int(nr.sum()), doi_articles=len(nd), doi_pointers=int(nd.sum())))
    (TAB / ("synthetic_summary_pilot.json" if mode == "pilot" else "synthetic_summary.json")).write_text(json.dumps(out, indent=1))
    print("widen_factor", factor)


if __name__ == "__main__":
    main()
