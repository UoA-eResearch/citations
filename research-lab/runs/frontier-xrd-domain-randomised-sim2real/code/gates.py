"""G2 coverage for the XRD study: every structure and pattern accounted for, from download to scoring.

  venv/bin/python -I code/gates.py   -> results/tables/coverage.json
"""
import glob
import hashlib
import json
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
TAB = RUN / "results" / "tables"
done = json.loads((RUN / "data" / "raw" / "mp" / "DONE").read_text())
bp = json.loads((TAB / "build_peaks.json").read_text())
z = np.load(RUN / "data" / "peaks" / "all.npz")
ok = z["status"] == 0
val = np.array([int(hashlib.md5(f.encode()).hexdigest(), 16) % 20 == 0 for f in z["formula"][ok]])
eg = z["eg"][ok]
syn = {Path(f).stem: json.loads(Path(f).read_text()) for f in sorted(glob.glob(str(TAB / "synval" / "main" / "*.json")))}
ev = json.loads((TAB / "eval.json").read_text()) if (TAB / "eval.json").exists() else {}
cov = {
    "stages": [
        {"stage": "OPTIMADE records downloaded", "n": done["records"], "expected": done["data_available"]},
        {"stage": "peak build: structures processed", "n": bp["structures"], "dropped": {k: v for k, v in bp["status_counts"].items() if k != "0"},
         "dropped_legend": bp["status_legend"]},
        {"stage": "usable structures (status 0)", "n": int(ok.sum())},
        {"stage": "training split", "n": int((~val).sum()), "extinction_groups": int(len(set(eg[~val].tolist())))},
        {"stage": "synthetic validation split (formula-grouped 5%)", "n": int(val.sum()),
         "formulas_in_both_splits": int(len(set(z["formula"][ok][val].tolist()) & set(z["formula"][ok][~val].tolist())))},
        {"stage": "structures with peaks truncated at 512", "n": bp["structures_truncated"]},
    ],
    "runs_planned": 36, "runs_with_results": len(syn),
    "runs_capped": [k for k, v in syn.items() if v.get("capped")],
    "runs_missing": sorted({f"{a}_s{s}" for s in (0, 1, 2) for a in ["A", "B"] + [f"C{k}" for k in range(1, 11)]} - set(syn)),
    "benchmarks_scored": {k: v.get("n") for k, v in ev.get("benchmarks", {}).items()},
    "benchmarks_expected": {"RRUFF-325": 325, "RRUFF-473": 473, "opXRD-98": 98},
    "fallbacks": "none: every usable structure is in exactly one split; no pattern is dropped at scoring",
}
assert cov["stages"][0]["n"] == cov["stages"][0]["expected"]
assert bp["structures"] == done["records"]
assert cov["stages"][4]["formulas_in_both_splits"] == 0
(TAB / "coverage.json").write_text(json.dumps(cov, indent=1))
print(json.dumps(cov, indent=1))
