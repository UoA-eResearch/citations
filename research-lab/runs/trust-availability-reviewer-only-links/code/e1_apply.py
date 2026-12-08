"""E1 (D11, exploratory): H1, H2 and the secondaries with the re-checked states of figshare /s/ FAIL_EMPTY pointers.

  python3 -I code/e1_apply.py   -> results/tables/e1_summary.json (aggregates only)

analyse.py is not changed. A private working copy of data/ (data/e1_work/) links every input; its checks/figshare_s.jsonl
is the original file with the E1 records appended, so a re-checked pointer's E1 state replaces its original state
(load() keeps the last record per pointer). A pointer whose re-check was UNVERIFIABLE keeps its original state.
analyse.main() then runs unchanged with D and TAB pointed at the working copy; only its summary is copied out.
"""
import json
import shutil
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyse as A  # noqa: E402

RUN = A.RUN
W = RUN / "data" / "e1_work"
if W.exists():
    shutil.rmtree(W)
(W / "checks").mkdir(parents=True)
(W / "tables").mkdir()
for name in ("articles.tsv", "pointers.tsv", "successors.jsonl"):
    (W / name).symlink_to(A.D / name)
for f in (A.D / "checks").glob("*.jsonl"):
    if f.name != "figshare_s.jsonl":
        (W / "checks" / f.name).symlink_to(f)
NULL = "--null" in sys.argv   # check: with no E1 record substituted, the confirmatory numbers must come back exactly
e1 = [] if NULL else [json.loads(l) for l in open(A.D / "checks_e1" / "figshare_s_recheck.jsonl")]
orig = {}
for l in open(A.D / "checks" / "figshare_s.jsonl"):
    x = json.loads(l)
    orig[(x["target"], x["key_sha"])] = x["state"]
trans = Counter((orig.get((x["target"], x["key_sha"])), x["state"]) for x in e1)
with open(W / "checks" / "figshare_s.jsonl", "w", encoding="utf-8") as fh:
    fh.write(open(A.D / "checks" / "figshare_s.jsonl", encoding="utf-8").read())
    for x in e1:
        if x["state"] != "UNVERIFIABLE":
            fh.write(json.dumps(x) + "\n")
shutil.copy(A.TAB / "synthetic_summary.json", W / "tables" / "synthetic_summary.json")
(W / "results").mkdir()
confirmatory = (RUN / "results" / "summary.json").read_bytes()
A.D, A.TAB, A.RUN = W, W / "tables", W   # analyse.main writes RUN/results/summary.json: keep it in the working copy
A.main("main")
assert (RUN / "results" / "summary.json").read_bytes() == confirmatory, "confirmatory summary.json was touched"
s = json.loads((W / "results" / "summary.json").read_text())
keep = {k: s[k] for k in ("H1", "H2", "S1", "S7", "S8", "S9_successor_bounds") if k in s}
keep["E1_rechecked"] = len(e1)
keep["E1_transitions"] = {f"{a}->{b}": n for (a, b), n in sorted(trans.items())}
if NULL:
    c = json.loads(confirmatory)
    for k in ("H1", "H2"):
        for f in ("R", "lo", "hi", "share", "verdict"):
            if f in c[k]:
                assert c[k][f] == keep[k][f], (k, f, c[k][f], keep[k][f])
    print("null check passed: H1 and H2 identical to results/summary.json")
    sys.exit(0)
(RUN / "results" / "tables" / "e1_summary.json").write_text(json.dumps(keep, indent=1))
print(json.dumps({k: keep[k] for k in ("H1", "H2", "E1_rechecked", "E1_transitions")}, indent=1)[:3000])
