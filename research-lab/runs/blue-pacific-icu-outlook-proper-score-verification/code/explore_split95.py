"""EXPLORATORY, post-result (D5): the before/after split of S3 moved from issue 107 to issue 95.

The plan's S3 split at issue 107 assumed it was the first issue stating that the probabilities are averaged from
global climate models. The PDFs say so from issue 95 (August 2008); the HTML pages of issues 95-106 kept the older
"interpretation of several global climate models" wording. This recomputes the stratum at 95 with score.py's own
stratum statistics (2,000 block-bootstrap draws). Labelled exploratory; it does not replace S3.

  venv/bin/python -I code/explore_split95.py   -> results/tables/explore_split95.json
"""
import csv
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import block_bootstrap, ci, d_sums, delta_stat, per_issue_matrix  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
COLS = ["rps_icu", "rps_enso", "rps_clim"]


def stratum(rows):
    _, M = per_issue_matrix(rows, COLS)
    n_iss = len({r["issue"] for r in rows})
    out = dict(n_rows=len(rows), n_issues=n_iss, delta_rpss=delta_stat(M, 0, 1, 2),
               rpss_icu=1 - M[:, 0].sum() / M[:, 2].sum(), rpss_enso=1 - M[:, 1].sum() / M[:, 2].sum())
    if n_iss < 24:  # with block length 12, a circular bootstrap of 12-23 issues has one or two blocks: no usable interval
        out["delta_ci"], out["note"] = None, "fewer than 24 issues: no interval"
    else:
        out["delta_ci"] = list(ci(block_bootstrap(M, lambda S: d_sums(S, 0, 1, 2), b=2000)))
    return out


def main():
    out = {}
    for truth in ("gpcp", "cmap"):
        rows = []
        for r in csv.DictReader(open(RUN / "data" / f"scored_rows_{truth}.csv")):
            rows.append(dict(issue=int(r["issue"]), **{c: float(r[c]) for c in COLS}))
        assert not any(math.isnan(r[c]) for r in rows for c in COLS)
        out[truth] = {"issues_before_95": stratum([r for r in rows if r["issue"] < 95]),
                      "issues_95_to_106": stratum([r for r in rows if 95 <= r["issue"] < 107]),
                      "issues_from_95": stratum([r for r in rows if r["issue"] >= 95])}
    (RUN / "results" / "tables" / "explore_split95.json").write_text(json.dumps(out, indent=1) + "\n")
    for t, v in out.items():
        for k, s in v.items():
            c = f"({s['delta_ci'][0]:.3f} to {s['delta_ci'][1]:.3f})" if s["delta_ci"] else "(no interval)"
            print(t, k, s["n_issues"], s["n_rows"], f"{s['delta_rpss']:.3f} {c} icu {s['rpss_icu']:.3f} enso {s['rpss_enso']:.3f}")


if __name__ == "__main__":
    main()
