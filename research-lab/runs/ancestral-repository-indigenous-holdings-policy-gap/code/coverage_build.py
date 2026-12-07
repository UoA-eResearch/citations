"""G2 coverage stages from the stored outputs (no statistic is recomputed).

  python3 -I code/coverage_build.py   -> results/tables/coverage.json

Stages:
  datacite_records      lexicon hits (meta.total) -> harvested records (bulk; the shortfall is a drop)
  clients               DataCite clients in the harvest -> client record fetched
  re3data_records       clients with a re3data DOI -> re3data record on disk (drop: DOI not in the re3data list, or
                        fetch failed)
  datasets_focus_label  version-merged datasets -> focus label (drop: classifier failed twice)
  repos_with_focus      repositories holding >= 1 focus dataset -> policy status: ok = classified and labelled;
                        fallback (allowed) = "no policy found: counts as no public commitment"; drop = fetch failed
                        or policy label dropped
  policy_quotes         classified repositories -> label kept as given (ok) or downgraded because a quote did not
                        verify (fallback, allowed); drop = classifier failed twice
  focus_to_h1           focus datasets -> in the H1 denominator (ok) or held by a missing repository (drop)
"""
import json
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
LAB = RUN.parents[1]
sys.path.insert(0, str(LAB / "tools"))
from coverage import Coverage  # noqa: E402

DATA, TAB = RUN / "data", RUN / "results" / "tables"
COV = TAB / "coverage.json"
NPF = "no policy found: counts as no public commitment"
DOWN = {"commitment quote not verified": "downgraded: commitment quote not verified",
        "mention quote not verified": "downgraded: mention quote not verified", "empty text": "empty text: none"}


def tsv(f):
    rows = list(open(f))
    head = rows[0].rstrip("\n").split("\t")
    return [dict(zip(head, l.rstrip("\n").split("\t"))) for l in rows[1:]]


def main():
    if COV.exists():
        COV.unlink()
    s = json.loads((DATA / "datacite" / "summary.json").read_text())
    c = Coverage("datacite_records", COV)
    c.add_counts(ok=s["records"], drops={"not returned by the cursor": max(0, s["meta_total"] - s["records"])})
    c.save()

    cl = [json.loads(l) for l in open(DATA / "clients.jsonl")]
    c = Coverage("clients", COV)
    for x in cl:
        c.attempt(x["id"])
        c.ok(x["id"]) if not x.get("error") else c.drop(x["id"], f"fetch failed ({x['error']})")
    c.save()

    import re
    lst = (DATA / "probe" / "re3data_list.xml").read_text()
    norm = lambda d: re.sub(r"^https?://(dx\.)?doi\.org/", "", (d or "").strip(), flags=re.I).lower()  # noqa: E731
    by_doi = {norm(m.group(2)): m.group(1)
              for m in re.finditer(r"<repository>\s*<id>([^<]+)</id>\s*<doi>([^<]*)</doi>", lst)}
    c = Coverage("re3data_records", COV)
    for x in cl:
        if not x.get("re3data"):
            continue
        c.attempt(x["id"])
        rid = by_doi.get(norm(x["re3data"]))
        if rid is None:
            c.drop(x["id"], "re3data DOI not in the re3data list")
        elif (DATA / "re3data" / f"{rid}.xml").exists():
            c.ok(x["id"])
        else:
            c.drop(x["id"], "re3data record fetch failed")
    c.save()

    lab = {r["dataset"]: r for r in tsv(TAB / "focus_labels.tsv")}
    c = Coverage("datasets_focus_label", COV)
    n_ok = sum(1 for r in lab.values() if r["class"])
    c.add_counts(ok=n_ok, drops={"classifier failed twice": sum(1 for r in lab.values() if not r["class"])})
    c.save()

    repos = [json.loads(l) for l in open(DATA / "repos.jsonl")]
    c2k = {cid: r["key"] for r in repos for cid in r["clients"]}
    state = {r["key"]: r["state"] for r in tsv(TAB / "repo_fetch_state.tsv")}
    pol = {r["key"]: r for r in tsv(TAB / "policy_labels.tsv")}
    fkeys = {}
    for l in open(DATA / "datasets.jsonl"):
        d = json.loads(l)
        if lab.get(d["dataset"], {}).get("class") == "focus":
            k = c2k.get(d["client"], f"client:{d['client']}")
            fkeys[k] = fkeys.get(k, 0) + 1

    def missing(k):
        st = state.get(k, "fetch_failed")
        return st == "fetch_failed" or (st == "classified" and not pol.get(k, {}).get("class"))

    c = Coverage("repos_with_focus", COV, allowed={NPF})
    for k in sorted(fkeys):
        c.attempt(k)
        st = state.get(k, "fetch_failed")
        if st == "fetch_failed":
            c.drop(k, "policy pages could not be fetched")
        elif st == "no_policy_found":
            c.fallback(k, NPF)
        elif not pol.get(k, {}).get("class"):
            c.drop(k, "policy classifier failed twice")
        else:
            c.ok(k)
    c.save()

    c = Coverage("policy_quotes", COV, allowed=set(DOWN.values()))
    for k, r in sorted(pol.items()):
        c.attempt(k)
        if not r["class"]:
            c.drop(k, "policy classifier failed twice")
        elif r["fallback"]:
            c.fallback(k, DOWN[r["fallback"]])
        else:
            c.ok(k)
    c.save()

    c = Coverage("focus_to_h1", COV)
    n_in = sum(n for k, n in fkeys.items() if not missing(k))
    n_out = sum(n for k, n in fkeys.items() if missing(k))
    c.add_counts(ok=n_in, drops={"held by a repository with missing policy status": n_out})
    c.save()


if __name__ == "__main__":
    main()
