"""Reviewer check: population-weighted precision of the flag. The G7 sample is stratified evenly by containment bin
(50 per bin), so the unweighted share A is not the share among all flagged pairs. Aggregates only."""
import csv, json, sys, math
from collections import Counter
from pathlib import Path
RUN = Path(sys.argv[1]); D = RUN / "data"
meta = list(csv.DictReader(open(D / "clean_meta.tsv"), delimiter="\t"))
def b(x): return "0.50-0.70" if x < 0.7 else ("0.70-0.90" if x < 0.9 else "0.90-1.00")
N = Counter(); Nplos = Counter()
for p in csv.DictReader(open(D / "pairs.tsv"), delimiter="\t"):
    mx = max(float(p["c_a_in_b"]), float(p["c_b_in_a"]))
    if p["share_author"] == "0" and mx >= 0.5:
        N[b(mx)] += 1
        if "plos" in (meta[int(p["a"])]["corpus"], meta[int(p["b"])]["corpus"]): Nplos[b(mx)] += 1
v = json.load(open(RUN / "results/tables/validation.json"))["by_bin_final"]
tot = sum(N.values())
pw = sum(N[k] / tot * v[k]["precision"] for k in N)
se = math.sqrt(sum((N[k] / tot) ** 2 * v[k]["precision"] * (1 - v[k]["precision"]) / v[k]["n"] for k in N))
print("flagged pairs by bin", dict(N), "total", tot, "| touching PLOS", dict(Nplos))
print("weighted precision %.3f (approx 95%% CI %.3f to %.3f); unweighted 0.653" % (pw, pw - 1.96 * se, pw + 1.96 * se))
json.dump(dict(N=N, Nplos=Nplos, weighted=pw, se=se), open(RUN / "review/reviewer_checks/weighted_precision.json", "w"), indent=1)
