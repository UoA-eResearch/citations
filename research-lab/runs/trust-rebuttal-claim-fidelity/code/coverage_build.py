"""G2 coverage: every stage's counts from the stored outputs.

    python3 -I code/coverage_build.py   -> results/tables/coverage.json
"""
import collections, json, os, sys
RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RUN, "..", "..", "tools"))
from coverage import Coverage  # noqa: E402
sys.path.insert(0, os.path.join(RUN, "code"))
from verify import PRIMARY  # noqa: E402

out = os.path.join(RUN, "results", "tables", "coverage.json")
if os.path.exists(out):
    os.remove(out)
c = json.load(open(os.path.join(RUN, "data", "extract_main_coverage.json")))
cov = Coverage("versions_v2plus", out)
cov.add_counts(ok=c["with_previous_xml"], drops={
    "no XML for this version (fetch gap)": c["v2plus_listed"] - c["v2plus_with_xml"],
    "pilot article (sha256 mod 10 == 0)": c["v2plus_with_xml"] - c["in_set"],
    "seen during scoping": c["excluded_seen"],
    "no amendments section": c["in_set"] - c["excluded_seen"] - c["with_amendments"],
    "previous version XML missing": c["with_amendments"] - c["with_previous_xml"]})
cov.save()
cov = Coverage("versions_with_checkable_claim", out)
cov.add_counts(ok=c["with_claim"], drops={"no rule-matched change claim": c["with_previous_xml"] - c["with_claim"]})
cov.save()
claims = [json.loads(l) for l in open(os.path.join(RUN, "data", "claims_verified.jsonl"))]
assert len(claims) == c["claims"], (len(claims), c["claims"])
k = collections.Counter("primary" if x["type"] in PRIMARY else x["type"] for x in claims)
cov = Coverage("claims_to_primary_analysis", out)
cov.add_counts(ok=k["primary"], drops={"SECTION_ADD (secondary S8 only)": k["SECTION_ADD"],
                                       "supplementary figure/table (outside the XML, D1)": k["SUPP_FIG"] + k["SUPP_TABLE"]})
cov.save()
calls = collections.Counter(x["call"] for x in claims if x["type"] in PRIMARY)
assert set(calls) <= {"U", "F"}, calls
cov = Coverage("primary_claims_verified", out)
cov.add_counts(ok=calls["U"] + calls["F"])
cov.save()
vp = os.path.join(RUN, "data", "validation", "key.tsv")
n = sum(1 for _ in open(vp)) - 1
n2 = sum(1 for _ in open(os.path.join(RUN, "data", "validation", "key_d2.tsv"))) - 1
fin = sum(1 for _ in open(os.path.join(RUN, "data", "validation", "final.tsv"))) - 1
cov = Coverage("validation_items", out)
# D2: 10 LINK_ADD items of the original sample were relabelled in the 24-item D2 batch (first labels not used)
cov.add_counts(ok=fin, drops={"relabelled in the D2 batch (first labels not used)": n + n2 - fin})
cov.save()
