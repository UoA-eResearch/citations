"""Outcome pull, after plan.md was committed (bdd890b): status, why stopped, results and submission-tracking dates,
delayed-results certifications and last-update dates for every study with an NIH grant as a secondary ID.

  fetch_outcomes.py -> data/outcomes.jsonl, data/outcomes.meta.json
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_cohort import get  # noqa: E402  (same retrying client)

DATA = Path(__file__).resolve().parents[1] / "data"
FIELDS = [
    "protocolSection.identificationModule.nctId",
    "protocolSection.statusModule.overallStatus",
    "protocolSection.statusModule.whyStopped",
    "protocolSection.statusModule.resultsFirstSubmitDate",
    "protocolSection.statusModule.resultsFirstPostDateStruct",
    "protocolSection.statusModule.dispFirstSubmitDate",
    "protocolSection.statusModule.lastUpdateSubmitDate",
    "protocolSection.statusModule.lastUpdatePostDateStruct",
    "derivedSection.miscInfoModule.submissionTracking",
    "hasResults",
]


def main():
    params = {"query.term": "AREA[SecondaryIdType]NIH", "fields": ",".join(FIELDS), "pageSize": 1000,
              "countTotal": "true", "format": "json"}
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    n, pages, total, token = 0, 0, None, None
    with open(DATA / "outcomes.jsonl", "w") as f:
        while True:
            if token:
                params["pageToken"] = token
            d = get(params)
            total = total or d.get("totalCount")
            for s in d.get("studies", []):
                f.write(json.dumps(s) + "\n"); n += 1
            pages += 1
            token = d.get("nextPageToken")
            if not token:
                break
    meta = {"pull_started": started, "pull_finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "fields": FIELDS,
            "studies": n, "total_count_reported": total, "pages": pages, "plan_commit": "bdd890b"}
    (DATA / "outcomes.meta.json").write_text(json.dumps(meta, indent=1))
    print(meta)


if __name__ == "__main__":
    main()
