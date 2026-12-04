"""H3 (age-58 wave) and H4 (age-56 wave, prospective) from plan.md section 1.

  python3 -I code/extension_test.py [data/panel.csv]   -> results/tables/extension.json

D = [weighted mean over early districts of (district mean share in the post window - district mean share in the
baseline window)] - [the same over late districts]; weights w_i = mean surveillance denominator 2015-01..2017-06.
Exact two-sided permutation test over every way of choosing the early set (same size) among all 20 districts.
Standard library only.
H4 is computed only when the panel covers its windows (it does not in the 2026-12-05 snapshot).
"""
import csv
import itertools
import json
import sys
from pathlib import Path


RUN = Path(__file__).resolve().parents[1]
OUT = RUN / "results" / "tables" / "extension.json"

TESTS = {
    "H3_age58": dict(group_col="early58", post=("2025-10", "2026-02"), base=("2024-10", "2025-02")),
    "H3_age58_nov_start": dict(group_col="early58", post=("2025-11", "2026-02"), base=("2024-11", "2025-02")),
    "H4_age56": dict(group_col="early56", post=("2026-10", "2027-03"), base=("2026-04", "2026-09")),
}


def verdict(d, p):
    if d is None:
        return "not yet scorable"
    if d <= -3.0 and p < 0.05:
        return "Supported"
    if d >= 0:
        return "Refuted"
    return "Inconclusive"


def main(path):
    rows = [r for r in csv.DictReader(open(path, newline="")) if r["indicator"] == "surv"]
    months = {r["month"] for r in rows}
    res = {}
    for name, spec in TESTS.items():
        need = {spec["post"][1], spec["base"][0]}
        if not need <= months:
            res[name] = dict(verdict="not yet scorable", reason=f"panel ends {max(months)}; needs {sorted(need)}")
            continue
        dist, delta, w, early = [], [], [], []
        dropped = []
        for dname in sorted({r["district"] for r in rows}):
            rr = [r for r in rows if r["district"] == dname]
            post = [float(r["y"]) for r in rr if spec["post"][0] <= r["month"] <= spec["post"][1] and r["y"] != ""]
            base = [float(r["y"]) for r in rr if spec["base"][0] <= r["month"] <= spec["base"][1] and r["y"] != ""]
            if not post or not base:
                dropped.append(dname)
                continue
            dist.append(dname)
            delta.append(sum(post) / len(post) - sum(base) / len(base))
            w.append(float(rr[0]["w"]))
            early.append(rr[0][spec["group_col"]] == "1")
        wd = [a * b for a, b in zip(w, delta)]
        tot_w, tot_wd = sum(w), sum(wd)

        def stat(idx):
            sw = sum(w[i] for i in idx)
            swd = sum(wd[i] for i in idx)
            return swd / sw - (tot_wd - swd) / (tot_w - sw)

        obs = stat([i for i, e in enumerate(early) if e])
        k, n = sum(early), len(dist)
        perm = [stat(c) for c in itertools.combinations(range(n), k)]
        p = sum(abs(x) >= abs(obs) - 1e-12 for x in perm) / len(perm)
        res[name] = dict(D=obs, p_two_sided=p, n_permutations=len(perm), n_districts=n, n_early=k,
                         dropped_no_data=dropped, verdict=verdict(obs, p),
                         early_districts=[d for d, e in zip(dist, early) if e],
                         post_window=spec["post"], base_window=spec["base"])
    OUT.write_text(json.dumps(res, indent=1))
    print("extension tests written:", {k: v["verdict"] for k, v in res.items()})


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else RUN / "data" / "panel.csv")
