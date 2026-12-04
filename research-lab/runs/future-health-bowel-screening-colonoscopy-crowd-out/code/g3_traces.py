"""G3 hand traces for the go-live analysis (plan.md section 4). Standard library only; written apart from did_lib.R.

  python3 -I code/g3_traces.py   -> results/g3_traces.txt

1. Three district-months (seed 20261205): raw CSV numerator and denominator -> share, against data/panel.csv.
2. Three ATT(g, t) cells of the primary (surveillance, e = 0..11, seed 20261205) recomputed from the four weighted
   cell means: [mean_g(t) - mean_g(g-1)] - [mean_C(t) - mean_C(g-1)], C = districts not yet treated at t
   (g > t, or treated after April 2022), Waitemata excluded, weights w_i. With no covariates this is what the
   doubly robust repeated-cross-section estimator reduces to.
3. National surveillance share (sum of numerators / sum of denominators, all 20 districts) by quarter, 2019-2021,
   for comparison with the Ministry's three-monthly indicator figures (about 50-61%).
"""
import csv
import random
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
T_MAIN = 88
out = []

raw = list(csv.DictReader(open(RUN / "data/diagnostic_extract.csv", newline="")))
panel = list(csv.DictReader(open(RUN / "data/panel.csv", newline="")))
pidx = {(r["district"], r["month"], r["indicator"]): r for r in panel}
mod = {"Surveillance Colonoscopy": "surv", "Urgent Colonoscopy": "urg", "Non-urgent Colonoscopy": "nonurg"}

rng = random.Random(20261205)
cand = [r for r in raw if r["Modality"] in mod and "<5" not in (r["Masked_Numerator"], r["Masked_Denominator"])
        and float(r["Masked_Denominator"]) > 0]
out.append("1. District-month traces (raw CSV -> panel)")
for r in rng.sample(cand, 3):
    mo = datetime.fromtimestamp(int(r["MONTH_YEAR"]) / 1000, tz=timezone.utc).strftime("%Y-%m")
    share = 100 * float(r["Masked_Numerator"]) / float(r["Masked_Denominator"])
    pr = pidx[(r["District"], mo, mod[r["Modality"]])]
    ok = abs(share - float(pr["y"])) < 1e-4
    out.append(f"   {r['District']} {mo} {r['Modality']}: {r['Masked_Numerator']} / {r['Masked_Denominator']} = "
               f"{share:.4f}; panel {float(pr['y']):.4f} -> {'MATCH' if ok else 'MISMATCH'}")

# 2. ATT(g, t) cells
surv = [r for r in panel if r["indicator"] == "surv" and r["excluded"] == "0" and int(r["t"]) <= T_MAIN]
y = {(r["district"], int(r["t"])): float(r["y"]) for r in surv if r["y"] != ""}
g = {r["district"]: (int(r["g"]) if int(r["g"]) <= T_MAIN else 0) for r in surv}
w = {r["district"]: float(r["w"]) for r in surv}


def wmean(ds, t):
    obs = [(w[d], y[(d, t)]) for d in ds if (d, t) in y]
    return sum(a * b for a, b in obs) / sum(a for a, _ in obs), len(obs)


attgt = list(csv.DictReader(open(RUN / "results/tables/attgt_surv.csv", newline="")))
cells = [r for r in attgt if r["att"] not in ("", "NA") and 0 <= int(float(r["e"])) <= 11]
out.append("2. ATT(g, t) traces, surveillance (four weighted cell means)")
for r in random.Random(20261205).sample(cells, 3):
    gg, t = int(float(r["g"])), int(float(r["t"]))
    treated = [d for d, x in g.items() if x == gg]
    control = [d for d, x in g.items() if x == 0 or x > t]
    mt1, n1 = wmean(treated, t)
    mt0, n0 = wmean(treated, gg - 1)
    mc1, m1 = wmean(control, t)
    mc0, m0 = wmean(control, gg - 1)
    att = (mt1 - mt0) - (mc1 - mc0)
    ok = abs(att - float(r["att"])) < 1e-6
    out.append(f"   g={gg} t={t} (e={t - gg}): treated {treated} {mt1:.3f}-{mt0:.3f} (n {n1},{n0}); controls "
               f"{len(control)} districts {mc1:.3f}-{mc0:.3f} (n {m1},{m0}); ATT {att:.6f} vs did {float(r['att']):.6f}"
               f" -> {'MATCH' if ok else 'MISMATCH'}")

# 3. national quarterly level
num, den = defaultdict(float), defaultdict(float)
for r in panel:
    if r["indicator"] == "surv" and r["num"] != "" and r["den"] != "" and "2019-01" <= r["month"] <= "2021-12":
        yy, mm = r["month"].split("-")
        q = f"{yy}Q{(int(mm) - 1) // 3 + 1}"
        num[q] += float(r["num"])
        den[q] += float(r["den"])
out.append("3. National surveillance share within 84 days by quarter (sum num / sum den, 20 districts)")
out.append("   " + "; ".join(f"{q} {100 * num[q] / den[q]:.1f}%" for q in sorted(num)))
(RUN / "results/g3_traces.txt").write_text("\n".join(out) + "\n")
print("\n".join(out))
