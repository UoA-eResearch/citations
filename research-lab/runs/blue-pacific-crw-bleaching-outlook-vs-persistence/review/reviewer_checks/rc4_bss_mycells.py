"""BSS with the reviewer's P_O (matplotlib point-in-polygon; Nauru keeps the lab's fallback value) against the
lab's baseline. Shows how much the cell-boundary ambiguity (cell centres at x.25/x.75 lie on the 0.025-degree
staircase polygon edges) moves the primary statistic.   venv/bin/python -I review/reviewer_checks/rc4_bss_mycells.py"""
import csv, json, os
import numpy as np
RUN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(RUN, "review", "reviewer_checks")
mine = {(r["ic"], r["station"]): float(r["p_o"]) for r in csv.DictReader(open(os.path.join(OUT, "rc1_mine.csv")))}
rows = [r for r in csv.DictReader(open(os.path.join(RUN, "results/tables/primary/pairs.csv"))) if r["hawaii"] == "0"]
y = np.array([float(r["e"]) for r in rows]); pb = np.array([float(r["p_b"]) for r in rows])
po_lab = np.array([float(r["p_o"]) for r in rows])
po_me = np.array([mine.get((r["ic"], r["station"]), float(r["p_o"])) for r in rows])
out = dict(n=len(rows), n_diff=int((np.abs(po_me - po_lab) > 1e-9).sum()),
           bss_lab=float(1 - ((po_lab - y) ** 2).mean() / ((pb - y) ** 2).mean()),
           bss_reviewer_cells=float(1 - ((po_me - y) ** 2).mean() / ((pb - y) ** 2).mean()),
           bs_o_reviewer_cells=float(((po_me - y) ** 2).mean()))
json.dump(out, open(os.path.join(OUT, "rc4_out.json"), "w"), indent=1); print(out)
