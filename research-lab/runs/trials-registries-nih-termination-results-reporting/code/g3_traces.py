"""G3 traces: seeded picks re-fetched live from ClinicalTrials.gov, plus one trial decided by the submission-tracking
path only (results released to quality control but not posted), as the review asked.

  g3_traces.py -> results/tables/g3_traces.json
"""
import csv
import json
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(__file__).resolve().parents[1]
T, DATA = RUN / "results" / "tables", RUN / "data"
UA = {"User-Agent": "Mozilla/5.0 (research-lab; open-data study)"}
TRACKING_ONLY = "NCT06603090"


def main():
    a = pd.read_csv(T / "analysis_set.csv", dtype=str, keep_default_na=False)
    el = a[(a.eligible == "True") & (a.window == "primary") & a.group.isin(["exposed", "unexposed"]) & (a.certified == "False")]
    rng = np.random.default_rng(20261202)
    picks = [el[el.group == "exposed"].sample(1, random_state=int(rng.integers(1 << 30))).iloc[0],
             el[el.group == "exposed"].sample(1, random_state=int(rng.integers(1 << 30))).iloc[0],
             el[el.group == "unexposed"].sample(1, random_state=int(rng.integers(1 << 30))).iloc[0]]
    picks.append(a[a.nct == TRACKING_ONLY].iloc[0])
    gw = {}
    for r in csv.DictReader(open(next(DATA.glob("gw/*/data/nih_disruptions.csv")), encoding="utf-8")):
        gw.setdefault(r["Award ID"], []).append((r["Detailed Status"], r["Earliest Disruption"], r["Latest Restoration"]))
    out = []
    for p in picks:
        s = json.load(urllib.request.urlopen(urllib.request.Request(f"https://clinicaltrials.gov/api/v2/studies/{p.nct}", headers=UA), timeout=60))
        ps = s["protocolSection"]; st = ps["statusModule"]
        out.append({"nct": p.nct, "group": p.group, "window": p.window,
                    "nih_ids": [x["id"] for x in ps["identificationModule"].get("secondaryIdInfos", []) if x.get("type") == "NIH"],
                    "grant_used": p.grant, "gw_rows": gw.get(p.grant, []), "pcd": st.get("primaryCompletionDateStruct"),
                    "due_in_analysis": p.due, "resultsFirstSubmitDate": st.get("resultsFirstSubmitDate"),
                    "submissionTracking": s.get("derivedSection", {}).get("miscInfoModule", {}).get("submissionTracking", {}),
                    "disp": st.get("dispFirstSubmitDate"), "submit_in_analysis": p.submit,
                    "reported_in_analysis": p.reported, "status": st.get("overallStatus"),
                    "phase": ps.get("designModule", {}).get("phases")})
    json.dump(out, open(T / "g3_traces.json", "w"), indent=1)
    for t in out:
        print(json.dumps(t)[:420])


if __name__ == "__main__":
    main()
