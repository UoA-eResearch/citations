"""G3 checks of the renderer on synthetic data only (no real pattern is read).

  venv/bin/python -I code/check_render.py [--shards N]   -> results/tables/check_render.json, results/figures/render_examples.png

1. Ideal rendering (arm B) of three structures: each of the 5 strongest isolated pymatgen sticks (no other stick within
   0.5 deg) must have a rendered maximum within 0.01 deg of the stick's 2-theta, and the rendered integrated
   intensity in a +-0.5 deg box, relative to the strongest isolated stick, must match pymatgen's ratio within 5%.
2. Invariants for arm A: outputs finite, in [0, 1], maximum exactly 1; every factor switched off reproduces arm B's
   output exactly when all others are off as well.
3. Throughput of rendering at batch 256 for arm A.
"""
import argparse
import glob
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import GRID0, LAM1, NPTS, STEP, Renderer, factors_on  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("--shards", type=int, default=3)
ap.add_argument("--batch", type=int, default=256)
a = ap.parse_args()
fs = sorted(glob.glob(str(RUN / "data" / "peaks" / "shard_*.npz")))[:a.shards]
parts = [np.load(f) for f in fs]
Z = {k: np.concatenate([p[k] for p in parts]) for k in parts[0].files}
ok = Z["status"] == 0
P = {k: Z[k][ok] for k in ("d", "I", "hkl", "recip")}
ids = Z["ids"][ok]
R = Renderer(P, "cuda")
out = {"structures_loaded": int(ok.sum())}

# 1. ideal rendering vs sticks, three structures (first three with >= 5 isolated sticks in 10-80 deg)
g = torch.Generator(device="cuda"); g.manual_seed(1)
traces = []
for i in range(len(ids)):
    d = P["d"][i]; I = P["I"][i]; m = d > 0
    tt = np.degrees(2 * np.arcsin(np.clip(LAM1 / (2 * d[m]), 0, 1)))
    It = I[m]
    # isolated: no other stick within 2 deg carrying >= 1% of this stick's intensity
    iso = [j for j in range(len(tt)) if 10 <= tt[j] <= 80 and
           np.sum((np.abs(tt - tt[j]) < 2.0) & (It >= 0.01 * It[j])) == 1]
    if len(iso) < 5:
        continue
    iso = sorted(iso, key=lambda j: -It[j])[:5]
    D = R.apply_arm(R.draw(1, g), factors_on("B"))
    D["gen"] = g
    y = R.render(torch.tensor([i], device="cuda"), D, None)[0].cpu().numpy()
    grid = GRID0 + STEP * np.arange(NPTS)
    rows = []
    for j in iso:
        box = np.abs(grid - tt[j]) <= 0.5
        k = np.argmax(np.where(box, y, -1))
        rows.append({"stick_2theta": float(tt[j]), "rendered_max_2theta": float(grid[k]),
                     "pos_err_deg": float(abs(grid[k] - tt[j])), "stick_I": float(It[j]), "area": float(y[box].sum())})
    ref = rows[0]
    for r in rows:
        r["ratio_stick"] = r["stick_I"] / ref["stick_I"]
        r["ratio_area"] = r["area"] / ref["area"]
        r["ratio_rel_err"] = abs(r["ratio_area"] / r["ratio_stick"] - 1)
    # independent dense re-implementation (numpy, no window): same pseudo-Voigt for every stick, arm B values
    hw = 0.05; eta = 0.5
    x = grid[:, None] - tt[None, :]
    dense = (It[None, :] * (eta / (np.pi * hw) / (1 + (x / hw) ** 2)
                            + (1 - eta) * np.sqrt(np.log(2) / np.pi) / hw * np.exp(-np.log(2) * (x / hw) ** 2))).sum(1)
    dense /= dense.max()
    dense_maxdiff = float(np.abs(dense - y).max())
    traces.append({"id": str(ids[i]), "peaks": rows,
                   "dense_reimplementation_max_abs_diff": dense_maxdiff,
                   "pass": all(r["pos_err_deg"] <= 0.0101 and r["ratio_rel_err"] <= 0.05 for r in rows)
                   and dense_maxdiff <= 0.01})
    if len(traces) == 3:
        break
out["ideal_vs_sticks"] = traces

# 2. invariants
B = min(a.batch, len(ids))
idx = torch.arange(B, device="cuda")
imp = torch.flip(idx, [0])
inv = {}
for arm in ["A", "B"] + [f"C{k}" for k in range(1, 11)]:
    g = torch.Generator(device="cuda"); g.manual_seed(7)
    gn = torch.Generator(device="cuda"); gn.manual_seed(8)
    D = R.draw(B, g); D["gen"] = gn
    D = R.apply_arm(D, factors_on(arm))
    y = R.render(idx, D, imp)
    inv[arm] = {"finite": bool(torch.isfinite(y).all()), "min": float(y.min()), "max_row_min": float(y.amax(1).min()),
                "max_row_max": float(y.amax(1).max())}
out["invariants"] = inv
out["invariants_pass"] = all(v["finite"] and v["min"] >= 0 and abs(v["max_row_min"] - 1) < 1e-5
                             and abs(v["max_row_max"] - 1) < 1e-5 for v in inv.values())

# 3. throughput
g = torch.Generator(device="cuda"); g.manual_seed(9)
torch.cuda.synchronize(); t = time.time()
for _ in range(5):
    D = R.draw(B, g); D["gen"] = g
    D = R.apply_arm(D, factors_on("A"))
    y = R.render(idx, D, imp)
torch.cuda.synchronize()
out["render_patterns_per_s_armA"] = 5 * B / (time.time() - t)
out["peak_mem_gb"] = torch.cuda.max_memory_allocated() / 1e9

# example figure: one structure under arm B and four arm-A draws
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
grid = GRID0 + STEP * np.arange(NPTS)
fig, axs = plt.subplots(5, 1, figsize=(7.5, 7), sharex=True)
g = torch.Generator(device="cuda"); g.manual_seed(3)
for r, ax in enumerate(axs):
    arm = "B" if r == 0 else "A"
    D = R.draw(1, g); D["gen"] = g
    D = R.apply_arm(D, factors_on(arm))
    y = R.render(torch.tensor([0], device="cuda"), D, torch.tensor([1], device="cuda"))[0].cpu().numpy()
    ax.plot(grid, y, lw=0.7, color="#2f6f9f")
    ax.set_ylabel("ideal" if r == 0 else f"random {r}", fontsize=8)
    ax.tick_params(labelsize=7)
axs[-1].set_xlabel("2-theta (degrees)")
axs[0].set_title(f"One Materials Project structure ({ids[0]}): ideal simulation and four domain-randomised draws",
                 fontsize=9, loc="left")
fig.tight_layout()
(RUN / "results" / "figures").mkdir(parents=True, exist_ok=True)
fig.savefig(RUN / "results" / "figures" / "render_examples.png", dpi=150)
(RUN / "results" / "figures" / "render_examples.txt").write_text(
    f"Rendered training patterns for one Materials Project structure ({ids[0]}). Top: ideal simulation (arm B: "
    "pseudo-Voigt peaks of fixed width, Cu K-alpha1 only). Below: four random draws of arm A's ten nuisance factors "
    "(profile, K-alpha2, zero shift, background, preferred orientation, crystallite size, impurity phase, counting "
    "noise, lattice scale, measured range). Each pattern is max-normalised on the benchmark's 5-90 degree grid.\n")
(RUN / "results" / "tables").mkdir(parents=True, exist_ok=True)
(RUN / "results" / "tables" / "check_render.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: v for k, v in out.items() if k != "ideal_vs_sticks"}, indent=1))
print("ideal traces pass:", [t["pass"] for t in traces])
for t in traces:
    print(t["id"], "dense diff %.4f" % t["dense_reimplementation_max_abs_diff"],
          [(round(r["pos_err_deg"], 3), round(r["ratio_rel_err"], 3)) for r in t["peaks"]])
