"""G7 follow-up (plan section 5), written before any label existed: population weighting and audit correction.

  python3 -I code/g7_corrected.py   -> results/tables/g7_corrected.json   (after validation.py score)

Inputs: results/tables/g7_validation.json (per-stratum agreement of the pipeline's fail/ok call with the labellers'
agreed label: fail = not found, no files, login only; ok = public, or private with files), the stratum pool sizes
(validation sample sizes from data/validation/sample.tsv), and results/summary.json.

- Precision of a pipeline FAIL (PPV) and of a pipeline OK (NPV) per group, with Wilson 95% intervals.
- Population-weighted agreement per group: (N_fail * PPV + N_ok * NPV) / N.
- Audit-corrected raw failure count per group: N_fail * PPV + N_ok * (1 - NPV); the successor search's effect is
  carried over as the group's ratio F1 / raw failures (S8). Corrected H2 = corrected RO F1 / RO pointers. Corrected
  R = R * (corrected RO F1 / RO F1) / (corrected DOI F1 / DOI F1) (an approximation: the stratum weights are held
  fixed). Low and high versions use the Wilson bounds that make R (or H2) smallest and largest.
- Plan rule: if F1 precision (PPV) in either group is below 0.85, H1 and H2 are reported with the corrected values
  alongside, and a verdict is called fragile if a corrected value's verdict differs.
"""
import csv
import json
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
TAB = RUN / "results" / "tables"
g7 = json.loads((TAB / "g7_validation.json").read_text())
S = json.loads((RUN / "results" / "summary.json").read_text())
pool = {}
for r in csv.DictReader(open(RUN / "data" / "validation" / "sample.tsv", encoding="utf-8"), delimiter="\t"):
    pool[r["stratum"]] = int(r["pool"])


def wil(k, n, z=1.96):
    if not n:
        return (None, None, None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * (p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5 / d
    return (p, c - h, c + h)


out = {"pool": pool}
corr = {}
for g in ("RO", "DOI"):
    f, o = g7[f"agreement_fail_vs_ok_{g}-FAIL"], g7[f"agreement_fail_vs_ok_{g}-OK"]
    ppv, npv = wil(f["k"], f["n"]), wil(o["k"], o["n"])
    nf, no = pool[f"{g}-FAIL"], pool[f"{g}-OK"]
    s8 = S["S8"][g]
    succ = s8["F1_after"] / s8["F1_before"]
    def corrected(pp, nn):
        return (nf * pp + no * (1 - nn)) * succ
    corr[g] = dict(PPV=ppv, NPV=npv, n_fail_items=f["n"], n_ok_items=o["n"],
                   weighted_agreement=(nf * ppv[0] + no * npv[0]) / (nf + no),
                   F1=s8["F1_after"], F1_corrected=corrected(ppv[0], npv[0]),
                   F1_corrected_low=corrected(ppv[1], npv[2]), F1_corrected_high=corrected(ppv[2], npv[1]),
                   n=s8["n"])
out["groups"] = corr
R = S["H1"]["R"]
ro, dc = corr["RO"], corr["DOI"]
scale = lambda a, b: R * (a / ro["F1"]) / (b / dc["F1"])  # noqa: E731
out["H1_corrected"] = dict(R=scale(ro["F1_corrected"], dc["F1_corrected"]),
                           R_low=scale(ro["F1_corrected_low"], dc["F1_corrected_high"]),
                           R_high=scale(ro["F1_corrected_high"], dc["F1_corrected_low"]))
out["H2_corrected"] = dict(share=ro["F1_corrected"] / ro["n"], low=ro["F1_corrected_low"] / ro["n"],
                           high=ro["F1_corrected_high"] / ro["n"])
out["plan_rule_triggered"] = any(corr[g]["PPV"][0] < 0.85 for g in corr)
h1 = lambda lo, hi: "Supported" if lo >= 3 else "Refuted" if hi < 3 else "Inconclusive"  # noqa: E731
h2 = lambda lo, hi: "Supported" if lo >= 0.05 else "Refuted" if hi < 0.05 else "Inconclusive"  # noqa: E731
out["verdict_if_corrected_range_used"] = dict(
    H1=h1(min(out["H1_corrected"]["R_low"], S["H1"]["lo"]), max(out["H1_corrected"]["R_high"], S["H1"]["hi"])),
    H2=h2(min(out["H2_corrected"]["low"], S["H2"]["lo"]), max(out["H2_corrected"]["high"], S["H2"]["hi"])))
out["fragile"] = dict(H1=out["verdict_if_corrected_range_used"]["H1"] != S["H1"]["verdict"],
                      H2=out["verdict_if_corrected_range_used"]["H2"] != S["H2"]["verdict"])
(TAB / "g7_corrected.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
