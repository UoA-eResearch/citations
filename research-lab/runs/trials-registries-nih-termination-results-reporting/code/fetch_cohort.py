"""Pre-plan cohort pull: DESIGN fields only, for every ClinicalTrials.gov study with an NIH grant as a secondary ID.

No status, whyStopped, results or submission-tracking field is requested here; those are pulled after plan.md is
committed (fetch_outcomes.py). This pull fixes who is in the cohort and when each trial's results fall due.

  fetch_cohort.py -> data/cohort_design.jsonl (one study per line), data/cohort_design.meta.json
"""
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
API = "https://clinicaltrials.gov/api/v2/studies"
FIELDS = ["NCTId", "SecondaryIdInfo", "StudyType", "Phase", "PrimaryCompletionDate", "PrimaryCompletionDateType",
          "StartDate", "EnrollmentCount", "EnrollmentType", "IsFDARegulatedDrug", "IsFDARegulatedDevice",
          "LeadSponsorClass", "LeadSponsorName"]
UA = {"User-Agent": "Mozilla/5.0 (research-lab; open-data study)"}


def get(params):
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return json.load(r)
        except Exception as e:                      # retried, then raised: a failed page is an error, never absence
            if attempt == 5:
                raise
            time.sleep(5 * (attempt + 1))


def main():
    out = DATA / "cohort_design.jsonl"
    params = {"query.term": "AREA[SecondaryIdType]NIH", "fields": ",".join(FIELDS), "pageSize": 1000,
              "countTotal": "true", "format": "json"}
    n, pages, total, token = 0, 0, None, None
    with open(out, "w") as f:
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
    meta = {"pulled_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "query": params["query.term"], "fields": FIELDS,
            "studies": n, "total_count_reported": total, "pages": pages}
    (DATA / "cohort_design.meta.json").write_text(json.dumps(meta, indent=1))
    print(meta)


if __name__ == "__main__":
    main()
