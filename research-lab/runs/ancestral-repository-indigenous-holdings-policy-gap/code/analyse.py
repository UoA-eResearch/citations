"""Analysis (plan sections 1, 3, 4). Joins the frozen focus labels and the frozen policy labels for the first time.

  python3 -I code/analyse.py   -> results/tables/analysis.json, results/tables/repositories.tsv (one row per
                                  repository: key, name, counts by focus class, fetch state, policy class,
                                  mechanisms; sorted by key; no dataset identifiers)

Repository status of a dataset (via its client -> repository key):
  commitment                 classified and policy class "commitment"
  not commitment             classified with class "mention" or "none", or state "no_policy_found"
  missing                    state "fetch_failed", or classified but the policy label was dropped
H1 share = focus datasets in commitment repositories / focus datasets in non-missing repositories.
Rule (a): missing repositories' share of all focus datasets > 15% -> Inconclusive.
Rule (b): focus precision (validation.json) < 0.70 -> Inconclusive. Rule (c): policy kappa (binary) < 0.50.

Bootstrap (B = 2000, seed 20261207): resample repositories with replacement, keeping all their datasets.
H2 resamples within each group (commitment, not commitment) separately, so both groups keep their repository counts.
Percentile intervals: 95% for H1 and the H2 Refuted rule, 90% for the H2 equivalence (TOST) rule.

H2 signals (per focus dataset; rights from the representative DOI, Local Contexts from any DOI, D1 item 5):
  non-open access   a rightsList entry whose rightsUri or rights text says closed, restricted or embargoed access or
                    metadata only
  rights terms      a rightsList rights text naming community, cultural, Indigenous, First Nations, Aboriginal,
                    Maori, tribal, CARE (upper case) or Local Contexts
  Local Contexts    merge.py's related_lc flag
"""
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
DATA, TAB = RUN / "data", RUN / "results" / "tables"
SEED, B = 20261207, 2000
NONOPEN = re.compile(r"closedaccess|restrictedaccess|embargoedaccess|\b(?:closed|restricted|embargoed) access\b|"
                     r"\bembargo|metadata[- ]only|access (?:is )?restricted", re.I)
RTERMS = re.compile(r"communit|cultur|indigenous|first nations|aboriginal|m[aā]ori|\btribal\b|local contexts", re.I)
CARE = re.compile(r"\bCARE\b")


def tsv(f):
    rows = list(open(f))
    head = rows[0].rstrip("\n").split("\t")
    return [dict(zip(head, l.rstrip("\n").split("\t"))) for l in rows[1:]]


def signals(d):
    rl = d.get("rightsList") or []
    uri_txt = " ".join(f"{r.get('rightsUri') or ''} {r.get('rights') or ''}" for r in rl)
    txt = " ".join(r.get("rights") or "" for r in rl)
    s = {"nonopen": bool(NONOPEN.search(uri_txt)), "rights_terms": bool(RTERMS.search(txt) or CARE.search(txt)),
         "local_contexts": bool(d.get("related_lc"))}
    s["any"] = any(s.values())
    return s


def pct(xs, lo, hi):
    xs = sorted(xs)
    n = len(xs)
    return [xs[int(lo * (n - 1))], xs[int(round(hi * (n - 1)))]]


def share_boot(units, rng):
    """units: list of (num, den) per repository. Returns point share and B resampled shares."""
    num, den = sum(u[0] for u in units), sum(u[1] for u in units)
    pt = num / den if den else None
    bs = []
    for _ in range(B):
        s = rng.choices(units, k=len(units))
        dn = sum(u[1] for u in s)
        bs.append(sum(u[0] for u in s) / dn if dn else 0.0)
    return pt, bs


def wilson(k, n, z=1.959964):
    if n == 0:
        return [None, None]
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * (p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5 / (1 + z * z / n)
    return [c - h, c + h]


def main():
    ds = [json.loads(l) for l in open(DATA / "datasets.jsonl")]
    focus = {r["dataset"]: r["class"] for r in tsv(TAB / "focus_labels.tsv")}
    repos = [json.loads(l) for l in open(DATA / "repos.jsonl")]
    c2k = {c: r["key"] for r in repos for c in r["clients"]}
    name = {r["key"]: r["name"] for r in repos}
    state = {r["key"]: r["state"] for r in tsv(TAB / "repo_fetch_state.tsv")}
    pol = {r["key"]: r for r in tsv(TAB / "policy_labels.tsv")}
    val = json.loads((TAB / "validation.json").read_text())

    def status(key, mention_counts=False):
        st = state.get(key, "fetch_failed")
        if st == "fetch_failed":
            return "missing"
        if st == "no_policy_found":
            return "not"
        c = pol.get(key, {}).get("class", "")
        if not c:
            return "missing"
        return "commit" if (c == "commitment" or (mention_counts and c == "mention")) else "not"

    for d in ds:
        d["fclass"] = focus.get(d["dataset"]) or "DROP"
        d["key"] = c2k.get(d["client"], f"client:{d['client']}")
        d["sig"] = signals(d)
    out = {"counts": {"datasets": len(ds), "focus_class": dict(Counter(d["fclass"] for d in ds)),
                      "repositories": len(repos), "fetch_state": dict(Counter(state.values())),
                      "policy_class": dict(Counter(r["class"] or "DROP" for r in pol.values()))}}

    def h1_like(sel, mention_counts=False, exclude_npf=False, key_of=lambda d: d["key"], weight=lambda d: 1):
        per = defaultdict(lambda: [0, 0])
        miss = tot = 0
        for d in sel:
            k = key_of(d)
            st = status(k, mention_counts)
            w = weight(d)
            tot += w
            if st == "missing":
                miss += w
                continue
            if exclude_npf and state.get(k) == "no_policy_found":
                continue
            per[k][1] += w
            per[k][0] += w if st == "commit" else 0
        units = [tuple(v) for v in per.values()]
        pt, bs = share_boot(units, random.Random(SEED))
        return {"share": pt, "ci95": pct(bs, 0.025, 0.975), "n_datasets": sum(u[1] for u in units),
                "n_in_commitment": sum(u[0] for u in units), "n_repositories": len(units),
                "n_commitment_repositories": sum(1 for u in units if u[0] > 0),
                "missing_share": miss / tot if tot else None, "missing_datasets": miss}

    F = [d for d in ds if d["fclass"] == "focus"]
    h1 = h1_like(F)
    prec = val["focus"]["precision_focus"]
    kap = val["policy"]["kappa_classifier_vs_final_binary"]
    guards = {"a_missing_share_gt_0.15": h1["missing_share"] > 0.15, "b_focus_precision_lt_0.70": prec < 0.70,
              "c_policy_kappa_lt_0.50": kap < 0.50}
    if any(guards.values()):
        v = "Inconclusive"
    elif h1["ci95"][1] < 0.25:
        v = "Supported"
    elif h1["ci95"][0] >= 0.25:
        v = "Refuted"
    else:
        v = "Inconclusive"
    out["H1"] = dict(h1, guards=guards, focus_precision=prec, policy_kappa=kap, verdict=v)

    # H2
    def h2_for(sig):
        grp = {"commit": defaultdict(lambda: [0, 0]), "not": defaultdict(lambda: [0, 0])}
        for d in F:
            st = status(d["key"])
            if st == "missing":
                continue
            g = grp[st][d["key"]]
            g[1] += 1
            g[0] += int(d["sig"][sig])
        uc, un = [tuple(v) for v in grp["commit"].values()], [tuple(v) for v in grp["not"].values()]
        pc, bc = share_boot(uc, random.Random(SEED))
        pn, bn = share_boot(un, random.Random(SEED + 1))
        diff = [100 * (a - b) for a, b in zip(bc, bn)]
        pt = 100 * (pc - pn) if (pc is not None and pn is not None) else None
        return {"share_commit": pc, "share_not": pn, "diff_pp": pt, "ci90": pct(diff, 0.05, 0.95),
                "ci95": pct(diff, 0.025, 0.975), "n_commit_repos": len(uc), "n_not_repos": len(un),
                "n_commit_datasets": sum(u[1] for u in uc), "n_not_datasets": sum(u[1] for u in un)}

    h2 = h2_for("any")
    if h2["n_commit_repos"] < 5:
        v2 = "Inconclusive"
    elif -5 < h2["ci90"][0] and h2["ci90"][1] < 5:
        v2 = "Supported"
    elif h2["ci95"][0] > 5 or h2["ci95"][1] < -5:
        v2 = "Refuted"
    else:
        v2 = "Inconclusive"
    out["H2"] = dict(h2, verdict=v2)

    # secondaries
    sec = {}
    rep_focus = defaultdict(int)
    for d in F:
        rep_focus[d["key"]] += 1
    reps = [k for k in rep_focus if status(k) != "missing"]
    kc = sum(status(k) == "commit" for k in reps)
    sec["S1_repository_weighted"] = {"share": kc / len(reps) if reps else None, "wilson95": wilson(kc, len(reps)),
                                     "n_repositories": len(reps), "n_commitment": kc}
    top3 = sorted(rep_focus, key=lambda k: (-rep_focus[k], k))[:3]
    sec["S2_leave_top3_out"] = dict(h1_like([d for d in F if d["key"] not in top3]),
                                    top3=[{"key": k, "name": name.get(k), "focus_datasets": rep_focus[k],
                                           "status": status(k)} for k in top3])
    sec["S3_variable_only"] = h1_like([d for d in ds if d["fclass"] == "variable_only"])
    sec["S4_mention_counts"] = h1_like(F, mention_counts=True)
    sec["S5_exclude_no_policy_found"] = h1_like(F, exclude_npf=True)
    doi_rows = [dict(d, _doi=x, _client=c) for d in F for x, c in d["doi_client"].items()]
    sec["S6_doi_level"] = h1_like(doi_rows, key_of=lambda r: c2k.get(r["_client"], f"client:{r['_client']}"))
    sec["S7_without_tribal_only"] = h1_like([d for d in F if d["groups"] != ["tribal"]])
    vp = val["focus"]["per_predicted_class"]
    p_true = {c: (vp[c]["true_focus"] / vp[c]["n"] if vp[c]["n"] else 0) for c in vp}
    allpred = [d for d in ds if d["fclass"] in p_true]
    sec["S8_validation_weighted"] = dict(h1_like(allpred, weight=lambda d: p_true[d["fclass"]]), p_true_focus=p_true)
    sec["S9_by_signal"] = {s: h2_for(s) for s in ("nonopen", "rights_terms", "local_contexts")}
    out["secondary"] = sec
    mech = Counter()
    for k, r in pol.items():
        if r["class"] == "commitment" and rep_focus.get(k):
            mech.update(m for m in r["mechanisms"].split(";") if m)
    out["mechanisms_among_commitment_repos_with_focus"] = dict(mech)
    out["focus_by_group"] = dict(Counter(g for d in F for g in d["groups"]))
    TAB.mkdir(parents=True, exist_ok=True)
    (TAB / "analysis.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    cls_ct = defaultdict(Counter)
    for d in ds:
        cls_ct[d["key"]][d["fclass"]] += 1
    with open(TAB / "repositories.tsv", "w") as fh:
        fh.write("key\tname\tfocus\tvariable_only\tnot\tdropped\tfetch_state\tpolicy_class\tmechanisms\n")
        for r in sorted(repos, key=lambda r: r["key"]):
            k = r["key"]
            c = cls_ct[k]
            p = pol.get(k, {})
            fh.write(f"{k}\t{(r['name'] or '').replace(chr(9), ' ')}\t{c['focus']}\t{c['variable_only']}\t{c['not']}\t"
                     f"{c['DROP']}\t{state.get(k, '')}\t{p.get('class', '')}\t{p.get('mechanisms', '')}\n")
    print(json.dumps({"H1": {k: out["H1"][k] for k in ("share", "ci95", "n_datasets", "missing_share", "verdict")},
                      "H2": {k: out["H2"][k] for k in ("diff_pp", "ci90", "ci95", "n_commit_repos", "verdict")}},
                     indent=1))


if __name__ == "__main__":
    main()
