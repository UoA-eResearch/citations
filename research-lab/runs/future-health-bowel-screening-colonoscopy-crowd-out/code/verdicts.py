"""Apply the preregistered decision rules (plan.md section 1, with D1) to results/tables/did_results.json and
extension.json. D1: the H1 and H2 verdicts stand only if the same rule gives the same verdict for S3 (anticipation 6).

  python3 -I code/verdicts.py   -> results/tables/verdicts.json
"""
import json
from pathlib import Path

T = Path(__file__).resolve().parents[1] / "results" / "tables"


def guard(r):
    """Pre-trend guard: |PT| >= 2.5 points with its 95% CI excluding 0."""
    lo, hi = r["pretrend_ci95"]
    return abs(r["pretrend_avg"]) >= 2.5 and (lo > 0 or hi < 0)


def rule1(r):
    lo, hi = r["ci95"]
    return "Supported" if r["att_0_11"] <= -5.0 and hi < 0 else "Refuted" if lo > -5.0 else "Inconclusive"


def rule2(r):
    lo90, hi90 = r["ci90"]
    lo, hi = r["ci95"]
    return "Supported" if -2 < lo90 and hi90 < 2 else "Refuted" if lo > 2 or hi < -2 else "Inconclusive"


def decide(rule, main, ant6):
    v, va = rule(main), rule(ant6)
    g = guard(main)
    final = v
    if g and v != "Inconclusive":
        final = "Inconclusive"
    if va != v:
        final = "Inconclusive"
    return dict(verdict=final, main_spec=v, anticipation6=va, guard_triggered=g)


def main():
    d = json.loads((T / "did_results.json").read_text())
    e = json.loads((T / "extension.json").read_text())
    out = {"H1": decide(rule1, d["H1_surveillance"], d["S3_surveillance_anticipation6"]),
           "H2": decide(rule2, d["H2_urgent"], d["S3b_urgent_anticipation6"]),
           "H3": dict(verdict=e["H3_age58"]["verdict"]), "H4": dict(verdict=e["H4_age56"]["verdict"])}
    (T / "verdicts.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main()
