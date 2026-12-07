"""Version merging (plan section 2.2) and lexicon groups.

  python3 -I code/merge.py   -> data/datasets.jsonl (one row per version-merged dataset), results/tables/merge_summary.json

A dataset is a connected component of harvested DOIs joined by IsVersionOf / HasVersion / IsNewVersionOf /
IsPreviousVersionOf links between harvested DOIs or to a shared concept DOI, or by ICPSR study number. The dataset's
representative record (used for classification and repository) is its most recent DOI (publicationYear, then
registered date, then DOI).
"""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
DATA, TAB = RUN / "data", RUN / "results" / "tables"
VERSION_TYPES = {"IsVersionOf", "HasVersion", "IsNewVersionOf", "IsPreviousVersionOf"}
ICPSR = re.compile(r"^10\.3886/icpsr(\d+)(?:\.v\d+)?$", re.I)
GROUP_RE = {
    "indigenous": r"indigenous", "first_nations": r"first nations", "aboriginal": r"aboriginal",
    "maori": r"m[aā]ori", "iwi_hapu": r"\b(?:iwi|hap[uū])\b", "torres_strait": r"torres strait",
    "metis_inuit": r"\bm[eé]tis\b|\binuit", "sami": r"\bs[aá]a?mi\b",
    "native_american": r"native american|american indian|alaska native|native hawaiian",
    "pacific": r"pacific islander|pasifika|pacific peoples", "tribal": r"\btrib(?:al|e|es)\b",
    "named_nations": r"navajo|din[eé]\b|cherokee|lakota|ojibw[ea]|anishinaabe|\bhopi\b|choctaw|yup'?ik|i[nñ]upiat|"
                     r"haudenosaunee|\bcree\b",
}
GROUP_RE = {k: re.compile(v, re.I) for k, v in GROUP_RE.items()}
LC_RE = re.compile(r"localcontexts|local contexts|\b(?:tk|bc) (?:label|notice)|traditional knowledge (?:label|notice)|"
                   r"biocultural (?:label|notice)", re.I)   # D1 item 5


class DSU:
    def __init__(self):
        self.p = {}

    def find(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[max(ra, rb)] = min(ra, rb)


def text_of(r):
    t = " ".join(x.get("title", "") or "" for x in (r.get("titles") or []))
    d = " ".join(x.get("description", "") or "" for x in (r.get("descriptions") or []))
    s = " ".join(x.get("subject", "") or "" for x in (r.get("subjects") or []))
    return t, d, s


def main():
    recs = {}
    for l in open(DATA / "datacite" / "records.jsonl"):
        r = json.loads(l)
        recs[r["doi"].lower()] = r
    dsu = DSU()
    links = Counter()
    for doi, r in recs.items():
        dsu.find(doi)
        m = ICPSR.match(doi)
        if m:
            dsu.union(doi, f"icpsr:{m.group(1)}")
            links["icpsr"] += 1
        for ri in r.get("relatedIdentifiers") or []:
            if ri.get("relationType") in VERSION_TYPES and (ri.get("relatedIdentifierType") or "").upper() == "DOI":
                other = (ri.get("relatedIdentifier") or "").lower().replace("https://doi.org/", "").strip()
                if other:
                    dsu.union(doi, f"doi:{other}" if other not in recs else other)
                    links[ri["relationType"]] += 1
    comp = defaultdict(list)
    for doi in recs:
        comp[dsu.find(doi)].append(doi)

    def recency(d):
        r = recs[d]
        return (r.get("publicationYear") or 0, r.get("registered") or "", d)

    n_multi_repo = 0
    groups_ct = Counter()
    with open(DATA / "datasets.jsonl", "w") as fh:
        for root, dois in comp.items():
            rep = max(dois, key=recency)
            r = recs[rep]
            clients = sorted({recs[d]["client"] for d in dois if recs[d].get("client")})
            n_multi_repo += len(clients) > 1
            t, d, s = text_of(r)
            alltxt = " ".join(" ".join(text_of(recs[x])) for x in dois)
            g = sorted(k for k, rx in GROUP_RE.items() if rx.search(alltxt))
            groups_ct.update(g)
            fh.write(json.dumps({"dataset": rep, "dois": sorted(dois), "client": r.get("client"), "clients": clients,
                                 "doi_client": {x: recs[x].get("client") for x in sorted(dois)},
                                 "year": r.get("publicationYear"), "groups": g, "title": t, "description": d,
                                 "subjects": s, "rightsList": r.get("rightsList"),
                                 "related_lc": any(LC_RE.search(json.dumps(recs[x], ensure_ascii=False)) for x in dois)},
                                ensure_ascii=False) + "\n")
    summ = {"dois": len(recs), "datasets": len(comp), "multi_doi_datasets": sum(len(v) > 1 for v in comp.values()),
            "datasets_spanning_clients": n_multi_repo, "version_links": dict(links),
            "lexicon_groups_matched_locally": dict(groups_ct),
            "datasets_with_no_local_group_match": None}
    no_match = sum(1 for l in open(DATA / "datasets.jsonl") if not json.loads(l)["groups"])
    summ["datasets_with_no_local_group_match"] = no_match
    TAB.mkdir(parents=True, exist_ok=True)
    (TAB / "merge_summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
