"""Figure 1: Indigenous-focus datasets by the policy status of the repository that holds them (from repositories.tsv).

  ../energy-movement-edb-peak-forecast-calibration/venv/bin/python -I code/figures.py   (any Python with matplotlib)
"""
import csv
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader(open(RUN / "results/tables/repositories.tsv"), delimiter="\t"))
ORDER = [("commitment", "Public commitment"), ("mention", "Mentions Indigenous data only"),
         ("none", "Policy pages, nothing on Indigenous data"), ("no_policy_found", "No policy pages found"),
         ("fetch_failed", "Pages could not be fetched")]
ds, rp = Counter(), Counter()
for r in rows:
    f = int(r["focus"])
    if f == 0:
        continue
    k = r["policy_class"] if r["fetch_state"] == "classified" else r["fetch_state"]
    ds[k] += f
    rp[k] += 1
fig, ax = plt.subplots(figsize=(8.2, 3.2))
y = list(range(len(ORDER)))[::-1]
vals = [ds[k] for k, _ in ORDER]
ax.barh(y, vals, height=0.55, color=["#1b7f5f", "#7fb8a4", "#9aa5b1", "#c3cad2", "#e1e5ea"])
for yi, (k, lab), v in zip(y, ORDER, vals):
    ax.text(v + 120, yi, f"{v:,} datasets, {rp[k]} repositories", va="center", fontsize=8.5, color="#333")
ax.set_yticks(y, [lab for _, lab in ORDER], fontsize=9)
ax.set_xlim(0, max(vals) * 1.8)
ax.set_xlabel("Indigenous-focus datasets (version-merged)")
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
out = RUN / "results/figures"
out.mkdir(parents=True, exist_ok=True)
fig.savefig(out / "fig1_status.png", dpi=150)
total = sum(ds.values())
(out / "fig1_status.txt").write_text(
    f"Figure 1. Where the {total:,} Indigenous-focus datasets sit, by what the holding repository's public pages say "
    f"about Indigenous data governance (policy classifier labels, December 2026). {ds['commitment']:,} datasets "
    f"({100 * ds['commitment'] / (total - ds['fetch_failed']):.1f}% of those whose repository's pages could be read) "
    f"are held by the {rp['commitment']} repositories whose pages state a governance mechanism. One library holds "
    f"4,638 of the datasets in the 'nothing on Indigenous data' bar. Validation judged 4 of the 7 commitment "
    f"repositories here to be 'mention' (E1). Source: DataCite, re3data and the repositories' own pages.\n")
print(dict(ds), dict(rp))
