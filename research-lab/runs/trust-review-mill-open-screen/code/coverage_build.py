"""G2 coverage accounting from the stage tables (plan sections 1-3). Reads results/tables only.

  venv/bin/python -I code/coverage_build.py   -> results/tables/coverage.json
"""
import json
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
TAB = RUN / "results" / "tables"
sys.path.insert(0, str(RUN.parents[1] / "tools"))
from coverage import Coverage  # noqa: E402


def J(n):
    return json.loads((TAB / f"{n}.json").read_text())


def main():
    out = TAB / "coverage.json"
    if out.exists():
        out.unlink()
    p, f, e, c, d, lk = J("extract_plos"), J("extract_f1000"), J("extract_elife"), J("clean"), J("detect"), J("linkage")
    cov = Coverage("C1 PLOS articles (allofplos, e-published in window)", out)
    cov.add_counts(ok=p["with_history"], drops={"no published review history (not in C1)": p["articles_in_window"] - p["with_history"]})
    cov.save()
    cov = Coverage("C2 F1000-platform versions", out)
    cov.add_counts(ok=f["versions_listed"] - f["versions_missing_xml"],
                   drops={"HRB Open Research refused (403, D6)": 1022,
                          "no XML link in Crossref (never fetchable, D7)": f["versions_missing_xml"] - 1022})
    cov.save()
    cov = Coverage("C3 eLife reviewed preprints", out)
    cov.add_counts(ok=e["preprints_listed"] - e["versions_missing_json"], drops={"missing JSON": e["versions_missing_json"]})
    cov.save()
    cov = Coverage("Reports kept for detection (>= 100 words after cleaning)", out)
    cov.add_counts(ok=c["kept_100_words"], drops={"under 100 words after cleaning": c["reports_read"] - c["kept_100_words"]})
    cov.save()
    cov = Coverage("Verified candidate pairs (containment >= 0.30)", out)
    cov.add_counts(ok=d["verified_pairs_c030"] - d["pairs_author_shared"],
                   drops={"articles share an author (excluded by rule)": d["pairs_author_shared"]})
    cov.save()
    cov = Coverage("First retractions in C1 (outcome linkage)", out)
    cov.add_counts(ok=lk["first_retraction_qualifies"],
                   drops={"peer-review reason: competing event, censors follow-up": lk["first_retraction_peer_review"]})
    cov.save()


if __name__ == "__main__":
    main()
