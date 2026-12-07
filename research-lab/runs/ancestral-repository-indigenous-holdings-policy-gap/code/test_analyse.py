"""Synthetic check of analyse.py with a known answer (run: python3 -I code/test_analyse.py).

Repositories: R1 commitment (30 focus, 10 with a non-open right), R2 mention (60 focus, 6 non-open, 2 variable-only),
R3 fetch_failed (10 focus), R4 no_policy_found (0 focus, 5 variable-only).
Expected: H1 share 30/90 = 0.3333; missing share 10/100 = 0.10; S4 (mention counts) 90/90 = 1.0;
S3 variable-only 0/7 = 0; H2 diff = 100*(10/30 - 6/60) = 23.33 pp.
"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyse as A  # noqa: E402

tmp = Path(tempfile.mkdtemp())
D, T = tmp / "data", tmp / "results" / "tables"
D.mkdir(parents=True)
T.mkdir(parents=True)
A.DATA, A.TAB = D, T
rows, labels = [], []
n = 0


def add(client, cls, k, nonopen=0):
    global n
    for i in range(k):
        n += 1
        ds = f"10.x/{n}"
        rl = [{"rightsUri": "info:eu-repo/semantics/closedAccess"}] if i < nonopen else [{"rights": "CC BY 4.0"}]
        rows.append({"dataset": ds, "dois": [ds], "client": client, "clients": [client], "doi_client": {ds: client},
                     "groups": ["indigenous"], "rightsList": rl, "related_lc": False})
        labels.append((ds, cls))


add("c1", "focus", 30, 10)
add("c2", "focus", 60, 6)
add("c2", "variable_only", 2)
add("c3", "focus", 10)
add("c4", "variable_only", 5)
(D / "datasets.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
(T / "focus_labels.tsv").write_text("dataset\tclass\terror\n" + "".join(f"{d}\t{c}\t\n" for d, c in labels))
(D / "repos.jsonl").write_text("".join(json.dumps({"key": f"R{i}", "clients": [f"c{i}"], "name": f"Repo {i}"}) + "\n"
                                       for i in range(1, 5)))
(T / "repo_fetch_state.tsv").write_text("key\tstate\tn_pages_ok\treason\nR1\tclassified\t3\t\nR2\tclassified\t2\t\n"
                                        "R3\tfetch_failed\t0\thttp_403\nR4\tno_policy_found\t1\t\n")
(T / "policy_labels.tsv").write_text("key\tclass\traw\tmechanisms\tfallback\terror\nR1\tcommitment\tcommitment\tCARE\t\t\n"
                                     "R2\tmention\tmention\t\t\t\n")
(T / "validation.json").write_text(json.dumps({"focus": {"precision_focus": 0.9, "per_predicted_class": {
    "focus": {"n": 10, "true_focus": 9}, "variable_only": {"n": 10, "true_focus": 1}, "not": {"n": 10, "true_focus": 0}}},
    "policy": {"kappa_classifier_vs_final_binary": 0.8}}))
A.main()
o = json.loads((T / "analysis.json").read_text())
assert abs(o["H1"]["share"] - 30 / 90) < 1e-12, o["H1"]["share"]
assert abs(o["H1"]["missing_share"] - 0.10) < 1e-12
assert o["secondary"]["S4_mention_counts"]["share"] == 1.0
assert o["secondary"]["S3_variable_only"]["share"] == 0.0
assert abs(o["H2"]["diff_pp"] - 100 * (10 / 30 - 6 / 60)) < 1e-9
assert o["H2"]["verdict"] == "Inconclusive"   # only 1 commitment repository
s8 = o["secondary"]["S8_validation_weighted"]["share"]
exp = (30 * 0.9) / (90 * 0.9 + 2 * 0.1 + 5 * 0.1)   # R4 no_policy_found counts in the denominator
assert abs(s8 - exp) < 1e-12, (s8, exp)
print("synthetic check passed", o["H1"]["ci95"], round(s8, 4))
