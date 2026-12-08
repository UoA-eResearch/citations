"""G3 checks for the main analysis (written after the main statistics; no verdict depends on them).

  venv/bin/python -I code/g3_checks.py   -> results/tables/g3_checks.json (counts and rates only; no identifiers)

1. Independent re-implementation, in plain Python from the per-pointer states and successor flags (not from
   analyse.py's F1 columns): D7's imputation, H1's standardised ratio R and H2's share.
2. Expected ranges (plan section 7) against observed values.
3. Invariants: state classes add up; imputed values lie in [0, 1]; F1 never exceeds the raw failure flag.
4. Live spot check of S3 (independent route): 15 DOIs the checker recorded as handle responseCode 100 and 5 recorded
   OK_PUBLIC, sampled with seed 20261208, queried once at doi.org's handle API (no key). Expected: 100 and 1.
"""
import csv
import json
import random
import time
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
D, TAB = RUN / "data", RUN / "results" / "tables"
FAILS = {"FAIL_GONE", "FAIL_EMPTY", "FAIL_AUTH"}
out = {}

arts = {r["pmcid"]: r for r in csv.DictReader(open(D / "articles.tsv", encoding="utf-8"), delimiter="\t")}
P = list(csv.DictReader(open(TAB / "pointers_checked.csv", encoding="utf-8")))

# ---- 1. independent re-implementation ------------------------------------------------------------------------------
def fails(p, key):
    return p["state"] in FAILS or (key == "F2" and p["state"] == "OK_KEY_ONLY")


def impute(key):
    """value per pointer index: 0/1, or the no-successor share of the searched in the finest non-empty cell."""
    levels = (("group", "form", "repo", "band"), ("group", "form", "repo"), ("group", "form"))
    share = [defaultdict(lambda: [0, 0]) for _ in levels]
    for p in P:
        if fails(p, key) and p["successor"] in ("FOUND", "NONE"):
            for li, lv in enumerate(levels):
                c = share[li][tuple(p[x] for x in lv)]
                c[0] += p["successor"] == "NONE"
                c[1] += 1
    vals = []
    for p in P:
        if not fails(p, key) or p["successor"] == "FOUND":
            vals.append(0.0)
        elif p["successor"] == "PENDING":
            v = 1.0
            for li, lv in enumerate(levels):
                k, n = share[li].get(tuple(p[x] for x in lv), [0, 0])
                if n:
                    v = k / n
                    break
            vals.append(v)
        else:                       # NONE, UNVERIFIABLE or UNSEARCHED: no successor found
            vals.append(1.0)
    return vals


F1 = impute("F1")
usable = lambda p: p["state"] not in ("NOT_REACHED", "UNVERIFIABLE")  # noqa: E731
ro = [i for i, p in enumerate(P) if p["group"] == "RO" and p["form"] == "RO" and p["in_scope"] == "1" and usable(p)]
dc = [i for i, p in enumerate(P) if p["group"] == "DOI" and p["form"] == "DOI" and p["in_scope"] == "1" and usable(p)
      and P[i]["repo"] in arts[P[i]["pmcid"]]["repos"].split(",")]
cell, rep = defaultdict(lambda: [0.0, 0]), defaultdict(lambda: [0.0, 0])
for i in dc:
    cell[(P[i]["repo"], P[i]["band"])][0] += F1[i]; cell[(P[i]["repo"], P[i]["band"])][1] += 1
    rep[P[i]["repo"]][0] += F1[i]; rep[P[i]["repo"]][1] += 1
obs = sum(F1[i] for i in ro)
exp = 0.0
for i in ro:
    k, n = cell.get((P[i]["repo"], P[i]["band"]), [0, 0])
    if n < 30:
        k, n = rep[P[i]["repo"]]
    exp += k / n
summ = json.loads((RUN / "results" / "summary.json").read_text())
out["reimplementation"] = dict(R=obs / exp, observed=obs, expected=exp, ro_pointers=len(ro), doi_pointers=len(dc),
                               H2_share=obs / len(ro), analyse_R=summ["H1"]["R"], analyse_H2=summ["H2"]["share"],
                               match_R=abs(obs / exp - summ["H1"]["R"]) < 1e-9,
                               match_H2=abs(obs / len(ro) - summ["H2"]["share"]) < 1e-9,
                               match_F1_column=all(abs(F1[i] - float(P[i]["F1"])) < 1e-9 for i in range(len(P))))

# ---- 2. expected ranges --------------------------------------------------------------------------------------------
ro_all = [p for p in P if p["group"] == "RO" and p["form"] == "RO" and p["in_scope"] == "1"]
osf_ro = [p for p in ro_all if p["repo"] == "osf" and usable(p)]
dps = [p for p in P if p["form"] == "DOI" and p["state"] != "NOT_REACHED"]
s3 = summ["S3"]
unv = {}
for g in ("RO", "DOI"):
    for repo in ("osf", "figshare", "dryad", "zenodo", "mendeley"):
        sub = [p for p in P if p["group"] == g and p["form"] == g and p["in_scope"] == "1" and p["repo"] == repo]
        if sub:
            unv[f"{g}_{repo}"] = sum(p["state"] == "UNVERIFIABLE" for p in sub) / len(sub)
out["expected_ranges"] = {
    "RO pointers after scope filtering (8,000-20,000)": len(ro_all),
    "OSF share of RO pointers (40-60%)": sum(p["repo"] == "osf" for p in ro_all) / len(ro_all),
    "DOI-group F1 (1-10%)": sum(F1[i] for i in dc) / len(dc),
    "RO-group F1 (3-30%)": obs / len(ro),
    "OSF RO pointers in OK_KEY_ONLY (50-90%)": sum(p["state"] == "OK_KEY_ONLY" for p in osf_ro) / len(osf_ro),
    "UNVERIFIABLE, worst repository and group (< 5%)": max(unv.values()),
    "Reserved-never-registered DOIs, share of DOI-form pointers checked (< 2%)":
        sum(v["handle_100"] for v in s3.values()) / sum(v["n"] for v in s3.values()),
    "Reserved-never-registered, by repository": {k: v["handle_100"] / v["n"] for k, v in s3.items() if v["n"]},
    "Reserved-never-registered DOIs, DOI group's own in-scope DOI pointers": None,
}
# the S3 count pools both groups; the DOI group's own pointers are the comparison sample
st_dc = Counter()
for l in open(D / "checks" / "dryad.jsonl"):
    pass
handles = {}
for f in sorted((D / "checks").glob("*.jsonl")):
    if f.name.endswith("_v1.jsonl"):
        continue
    for l in open(f):
        r = json.loads(l)
        if r["form"] == "DOI":
            handles[(r["repo"], r["target"])] = (r.get("evidence") or {}).get("handle")
own = [P[i] for i in dc]
out["expected_ranges"]["Reserved-never-registered DOIs, DOI group's own in-scope DOI pointers"] = \
    sum(str(handles.get((p["repo"], p["target"]))) == "100" for p in own) / len(own)
ro_doi = [p for p in P if p["group"] == "RO" and p["form"] == "DOI" and p["state"] != "NOT_REACHED"]
out["expected_ranges"]["Reserved-never-registered DOIs printed in RO-group articles"] = \
    sum(str(handles.get((p["repo"], p["target"]))) == "100" for p in ro_doi) / len(ro_doi)

# ---- 3. invariants -------------------------------------------------------------------------------------------------
sc = Counter(p["state"] for p in P)
out["invariants"] = dict(
    states_sum_to_pointers=sum(sc.values()) == len(P), state_counts=dict(sc),
    imputed_in_unit_interval=all(0.0 <= float(p["F1"]) <= 1.0 and 0.0 <= float(p["F2"]) <= 1.0 for p in P),
    F1_never_above_raw_fail=all(float(p["F1"]) <= (p["state"] in FAILS) for p in P),
    pending_failing_pointers=sum(p["successor"] == "PENDING" and p["state"] in FAILS for p in P))

# ---- 4. live spot check of handle responseCode 100 -----------------------------------------------------------------
rng = random.Random(20261208)
h100 = sorted(t for (repo, t), h in handles.items() if str(h) == "100")
ok = sorted(t for (repo, t), h in handles.items() if str(h) == "1")
pick = [(t, 100) for t in rng.sample(h100, 15)] + [(t, 1) for t in rng.sample(ok, 5)]
doi_of = lambda t: t.split(":", 1)[1] if t.split(":", 1)[1].startswith("10.") else {  # noqa: E731
    "zenodo": "10.5281/zenodo.", "figshare": "10.6084/m9.figshare.", "osf": "10.17605/OSF.IO/", "mendeley": "10.17632/"}[t.split(":")[0]] + t.split(":", 1)[1]
res = Counter()
for t, want in pick:
    try:
        with urllib.request.urlopen(urllib.request.Request(f"https://doi.org/api/handles/{doi_of(t)}",
                                                           headers={"User-Agent": "research-lab open-data study"}), timeout=30) as r:
            code = json.loads(r.read()).get("responseCode")
    except urllib.error.HTTPError as e:
        code = json.loads(e.read() or b"{}").get("responseCode", f"HTTP {e.code}")
    except Exception as e:  # noqa: BLE001
        code = f"error {type(e).__name__}"
    res[(want, code)] += 1
    time.sleep(0.5)
out["handle_spot_check"] = {f"recorded {w} -> now {c}": n for (w, c), n in sorted(res.items(), key=str)}
(TAB / "g3_checks.json").write_text(json.dumps(out, indent=1, default=str))
print(json.dumps(out, indent=1, default=str))
