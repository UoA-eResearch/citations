"""Deciding analysis (plan sections 1-2, 6).

  python3 -I code/analyse.py [main|pilot]   -> results/summary.json, results/tables/*.csv, coverage.json stages

H1: standardised ratio R = observed RO F1 / expected (DOI-group F1 rate by repository x year band; strata with < 30
checked DOI pointers use the repository's pooled DOI rate); article-cluster percentile bootstrap within each group,
B = 2000. Supported if lower >= 3; Refuted if upper < 3; else Inconclusive.
H2: pooled RO F1 share; Supported if lower >= 0.05; Refuted if upper < 0.05.
H3 frozen set: OSF RO pointers in OK_KEY_ONLY with no successor -> results/tables/osf_at_risk_frozen.csv.
"""
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parent.parent
D = RUN / "data"
TAB = RUN / "results" / "tables"
sys.path.insert(0, str(RUN.parent.parent / "tools"))
from coverage import Coverage  # noqa: E402

B, SEED, MIN_STRATUM = 2000, 20261206, 30
REPOS = ("osf", "figshare", "dryad", "zenodo", "mendeley")
FAILS = ("FAIL_GONE", "FAIL_EMPTY", "FAIL_AUTH")


def band(y):
    y = int(y) if str(y).isdigit() else 0
    return "2015-19" if y <= 2019 else "2020-21" if y <= 2021 else "2022-23" if y <= 2023 else "2024" if y == 2024 else "2025-26"


def wilson(k, n, z=1.96):
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def load(mode):
    sfx = "_pilot" if mode == "pilot" else ""
    arts = {r["pmcid"]: r for r in csv.DictReader(open(D / f"articles{sfx}.tsv", encoding="utf-8"), delimiter="\t")}
    st = {}
    for f in sorted((D / f"checks{sfx}").glob("*.jsonl")):
        if f.name.endswith("_v1.jsonl"):  # D7: first-version rows kept under D5 are never read
            continue
        for l in open(f):
            r = json.loads(l)
            st[(r["repo"], r["form"], r["target"], r["key_sha"])] = r
    succ = {}
    sf = D / f"successors{sfx}.jsonl"
    if sf.exists():
        for l in open(sf):
            r = json.loads(l)
            succ[r["article_doi"]] = r["state"]
    ptrs = []
    for r in csv.DictReader(open(D / f"pointers{sfx}.tsv", encoding="utf-8"), delimiter="\t"):
        a = arts.get(r["pmcid"], {})
        c = st.get((r["repo"], r["form"], r["target"], r["key_sha"]))
        r["state"] = c["state"] if c else "NOT_REACHED"
        r["handle"] = (c or {}).get("evidence", {}).get("handle")
        r["year"] = a.get("pub_year", "")
        r["band"] = band(r["year"])
        r["publisher"] = a.get("publisher", "")
        r["sampled_repos"] = a.get("repos", "")
        adoi = a.get("article_doi", "").lower()
        s = succ.get(adoi) if adoi else None
        r["successor"] = "FOUND" if s == "FOUND" else ("NONE" if s == "NONE" else ("UNSEARCHED" if not adoi else "PENDING" if s is None else s))
        need = r["state"] in FAILS or r["state"] == "OK_KEY_ONLY"
        r["F1_raw"] = int(r["state"] in FAILS)
        r["F1"] = int(r["state"] in FAILS and r["successor"] != "FOUND")
        r["F2"] = int((r["state"] in FAILS or r["state"] == "OK_KEY_ONLY") and r["successor"] != "FOUND")
        r["need_successor"] = int(need)
        ptrs.append(r)
    impute_pending(ptrs, PENDING_MODE)
    return arts, ptrs, succ


PENDING_MODE = "impute"   # D8: "impute" (D7's rule), "none_found" or "all_found" (bounds, S9)


def impute_pending(ptrs, mode="impute"):
    """D7/D8: a failing pointer whose article the successor search did not reach by its deadline gets, for F1 (and F2),
    the share with no successor among searched pointers meeting the same failure condition in its (group, form,
    repository, year band) cell; empty cells pool over year bands, then repositories. Per cell, the sum equals
    (failing pointers) x (no-successor share among the searched), D7's estimator. Modes: 'none_found' counts every
    unreached pointer as having no successor (the unadjusted count), 'all_found' as having one (bounds)."""
    conds = {"F1": lambda p: p["state"] in FAILS, "F2": lambda p: p["state"] in FAILS or p["state"] == "OK_KEY_ONLY"}
    for key, cond in conds.items():
        cells = [("group", "form", "repo", "band"), ("group", "form", "repo"), ("group", "form")]
        tabs = []
        for c in cells:
            t = defaultdict(lambda: [0, 0])
            for p in ptrs:
                if cond(p) and p["successor"] in ("FOUND", "NONE"):
                    k = tuple(p[x] for x in c)
                    t[k][1] += 1
                    t[k][0] += p["successor"] == "NONE"
            tabs.append(t)
        for p in ptrs:
            if not (cond(p) and p["successor"] == "PENDING"):
                continue
            if mode == "none_found":
                p[key] = 1
                continue
            if mode == "all_found":
                p[key] = 0
                continue
            q = None
            for c, t in zip(cells, tabs):
                k = tuple(p[x] for x in c)
                if t.get(k, [0, 0])[1] > 0:
                    q = t[k][0] / t[k][1]
                    break
            p[key] = q if q is not None else 1
    return ptrs


def load_mode(mode, pending_mode):
    global PENDING_MODE
    old, PENDING_MODE = PENDING_MODE, pending_mode
    try:
        return load(mode)
    finally:
        PENDING_MODE = old


def groups(ptrs, scope=("1",), form_cmp="DOI"):
    ro = [p for p in ptrs if p["group"] == "RO" and p["form"] == "RO" and p["in_scope"] in scope]
    cmp_ = [p for p in ptrs if p["group"] == "DOI" and p["form"] == form_cmp and p["in_scope"] in scope
            and p["repo"] in p["sampled_repos"].split(",")]
    return ro, cmp_


def usable(ps, unverifiable="exclude"):
    out = []
    for p in ps:
        if p["state"] == "NOT_REACHED":
            continue
        if p["state"] == "UNVERIFIABLE":
            if unverifiable == "exclude":
                continue
            p = dict(p, F1=int(unverifiable == "fail"), F2=int(unverifiable == "fail"))
        out.append(p)
    return out


def ratio(ro, cmp_, key="F1"):
    """Standardised ratio and the per-stratum rates used."""
    cs = defaultdict(lambda: [0, 0])
    cr = defaultdict(lambda: [0, 0])
    for p in cmp_:
        cs[(p["repo"], p["band"])][0] += p[key]; cs[(p["repo"], p["band"])][1] += 1
        cr[p["repo"]][0] += p[key]; cr[p["repo"]][1] += 1
    obs, exp, miss = 0, 0.0, 0
    for p in ro:
        k, n = cs.get((p["repo"], p["band"]), (0, 0))
        if n < MIN_STRATUM:
            k, n = cr.get(p["repo"], (0, 0))
        if n == 0:
            miss += 1
            continue
        obs += p[key]
        exp += k / n
    return (obs / exp if exp > 0 else None), obs, exp, miss


def by_article(ps):
    d = defaultdict(list)
    for p in ps:
        d[p["pmcid"]].append(p)
    return list(d.values())


STRATA = [(r, bd) for r in REPOS for bd in ("2015-19", "2020-21", "2022-23", "2024", "2025-26")]
SIDX = {s: i for i, s in enumerate(STRATA)}
REPO_OF = np.array([REPOS.index(r) for r, _ in STRATA])


def article_matrices(ps, key="F1"):
    """Per-article counts by stratum: n[a, j] pointers, k[a, j] failures (same estimator as ratio())."""
    arts = by_article(ps)
    n = np.zeros((len(arts), len(STRATA)))
    k = np.zeros((len(arts), len(STRATA)))
    for i, a in enumerate(arts):
        for p in a:
            j = SIDX[(p["repo"], p["band"])]
            n[i, j] += 1
            k[i, j] += p[key]
    return n, k


def ratio_from_totals(Nr, Kr, Nd, Kd):
    pooled_n = np.bincount(REPO_OF, Nd, len(REPOS))[REPO_OF]
    pooled_k = np.bincount(REPO_OF, Kd, len(REPOS))[REPO_OF]
    with np.errstate(divide="ignore", invalid="ignore"):
        rate = np.where(Nd >= MIN_STRATUM, Kd / np.where(Nd > 0, Nd, 1), np.where(pooled_n > 0, pooled_k / np.where(pooled_n > 0, pooled_n, 1), np.nan))
    ok = ~np.isnan(rate)
    exp = float((Nr[ok] * rate[ok]).sum())
    obs = float(Kr[ok].sum())
    return (obs / exp if exp > 0 else None), obs, exp


def boot_ratio(ro, cmp_, key="F1", b=B, seed=SEED, mats=None):
    """Article-cluster percentile bootstrap within each group (vectorised; multinomial article weights)."""
    rng = np.random.default_rng(seed)
    nr, kr = mats[0] if mats else article_matrices(ro, key)
    nd, kd = mats[1] if mats else article_matrices(cmp_, key)
    if len(nr) == 0 or len(nd) == 0:
        return None, None, 0
    vals = []
    for _ in range(b):
        wr = rng.multinomial(len(nr), np.full(len(nr), 1 / len(nr)))
        wd = rng.multinomial(len(nd), np.full(len(nd), 1 / len(nd)))
        r, _, _ = ratio_from_totals(wr @ nr, wr @ kr, wd @ nd, wd @ kd)
        if r is not None:
            vals.append(r)
    if len(vals) < 0.9 * b:
        return None, None, len(vals)
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5)), len(vals)


def boot_share(ps, key="F1", b=B, seed=SEED):
    rng = np.random.default_rng(seed)
    arts = by_article(ps)
    k = np.array([sum(p[key] for p in a) for a in arts], float)
    n = np.array([len(a) for a in arts], float)
    v = []
    for _ in range(b):
        i = rng.integers(0, len(arts), len(arts))
        v.append(k[i].sum() / n[i].sum())
    return float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))


def h1_verdict(lo, hi, cov_ok, exp):
    if not cov_ok or exp is None or exp == 0 or lo is None:
        return "Inconclusive"
    if lo >= 3:
        return "Supported"
    if hi < 3:
        return "Refuted"
    return "Inconclusive"


def h2_verdict(lo, hi):
    return "Supported" if lo >= 0.05 else "Refuted" if hi < 0.05 else "Inconclusive"


def main(mode="main"):
    TAB.mkdir(parents=True, exist_ok=True)
    arts, ptrs, succ = load(mode)
    out = dict(mode=mode)
    covpath = TAB / ("coverage_pilot.json" if mode == "pilot" else "coverage.json")

    # coverage: check stage per repository x group (primary scope)
    ro_all, doi_all = groups(ptrs)
    cov_ok = True
    cov_rows = []
    for g, ps in (("RO", ro_all), ("DOI", doi_all)):
        for repo in REPOS:
            sub = [p for p in ps if p["repo"] == repo]
            if not sub:
                continue
            reached = [p for p in sub if p["state"] not in ("NOT_REACHED",)]
            ver = [p for p in sub if p["state"] not in ("NOT_REACHED", "UNVERIFIABLE")]
            share = len(ver) / len(sub)
            cov_rows.append(dict(group=g, repo=repo, pointers=len(sub), reached=len(reached), verified=len(ver),
                                 share_verified=round(share, 4)))
            if share < 0.8:
                cov_ok = False
            cv = Coverage(f"check_{g}_{repo}", covpath, allowed=())
            cv.add_counts(ok=len(ver), drops={"not reached (random order)": len(sub) - len(reached),
                                              "UNVERIFIABLE": len(reached) - len(ver)})
            cv.save()
    out["coverage"] = dict(rows=cov_rows, rule_80pct_met=cov_ok)

    # H1
    ro, dc = usable(ro_all), usable(doi_all)
    R, obs, exp, miss = ratio(ro, dc)
    (nr, kr), (nd, kd) = article_matrices(ro), article_matrices(dc)
    R_v, _, _ = ratio_from_totals(nr.sum(0), kr.sum(0), nd.sum(0), kd.sum(0))
    assert (R is None and R_v is None) or abs(R - R_v) < 1e-9, (R, R_v)   # two implementations agree
    lo, hi, nb = boot_ratio(ro, dc, mats=((nr, kr), (nd, kd)))
    widen = json.loads((TAB / "synthetic_summary.json").read_text()).get("widen_factor", 1.0) \
        if mode == "main" and (TAB / "synthetic_summary.json").exists() else 1.0
    if widen and widen > 1.0 and R and lo:
        lo_u, hi_u = lo, hi   # plan section 3: widen on the log scale by the synthetic factor; keep the unwidened
        lo, hi = float(np.exp(np.log(R) - widen * (np.log(R) - np.log(lo)))), float(np.exp(np.log(R) + widen * (np.log(hi) - np.log(R))))
    else:
        lo_u, hi_u = lo, hi
    out["H1"] = dict(R=R, lo=lo, hi=hi, lo_unwidened=lo_u, hi_unwidened=hi_u, widen_factor=widen, boot_valid=nb, observed=obs, expected=exp, ro_pointers=len(ro),
                     ro_articles=len({p["pmcid"] for p in ro}), doi_pointers=len(dc),
                     doi_articles=len({p["pmcid"] for p in dc}), ro_without_rate=miss,
                     verdict=h1_verdict(lo, hi, cov_ok, exp))
    out["H1"]["S1b_any_excess"] = None if lo is None else ("lower > 1" if lo > 1 else "lower <= 1")
    # H2
    k = sum(p["F1"] for p in ro)
    l2, h2 = boot_share(ro) if ro else (None, None)
    out["H2"] = dict(f1=k, n=len(ro), share=k / len(ro) if ro else None, lo=l2, hi=h2,
                     verdict=h2_verdict(l2, h2) if ro else "Inconclusive")

    # S7 UNVERIFIABLE sensitivity
    s7 = {}
    for mode_u in ("fail", "pass"):
        r2, d2 = usable(ro_all, mode_u), usable(doi_all, mode_u)
        Ru, o, e, _ = ratio(r2, d2)
        lu, hu, _ = boot_ratio(r2, d2, b=500)
        ku = sum(p["F1"] for p in r2)
        l2u, h2u = boot_share(r2, b=500)
        s7[mode_u] = dict(R=Ru, lo=lu, hi=hu, h1=h1_verdict(lu, hu, cov_ok, e), h2_share=ku / len(r2), h2_lo=l2u,
                          h2_hi=h2u, h2=h2_verdict(l2u, h2u))
    out["S7"] = s7
    out["H1"]["fragile_S7"] = any(v["h1"] != out["H1"]["verdict"] for v in s7.values())
    out["H2"]["fragile_S7"] = any(v["h2"] != out["H2"]["verdict"] for v in s7.values())

    # S1 rates by repository x form (+ group)
    s1 = []
    for g in ("RO", "DOI"):
        for form in ("RO", "DOI", "LANDING"):
            for repo in REPOS:
                sub = usable([p for p in ptrs if p["group"] == g and p["form"] == form and p["repo"] == repo
                              and p["in_scope"] == "1" and (g == "RO" or p["repo"] in p["sampled_repos"].split(","))])
                if not sub:
                    continue
                st = Counter(p["state"] for p in sub)
                f1, f2 = sum(p["F1"] for p in sub), sum(p["F2"] for p in sub)
                w1, w2 = wilson(f1, len(sub)), wilson(f2, len(sub))
                s1.append(dict(group=g, form=form, repo=repo, n=len(sub), F1=f1, F1_rate=f1 / len(sub), F1_lo=w1[0],
                               F1_hi=w1[1], F2=f2, F2_rate=f2 / len(sub), F2_lo=w2[0], F2_hi=w2[1],
                               **{s: st.get(s, 0) for s in ("OK_PUBLIC", "OK_KEY_ONLY", *FAILS)}))
    write_csv(TAB / f"s1_rates{'_pilot' if mode == 'pilot' else ''}.csv", s1)
    out["S1"] = s1
    # S3 reserved-never-registered DOIs
    dps = [p for p in ptrs if p["form"] == "DOI" and p["state"] not in ("NOT_REACHED",)]
    out["S3"] = {repo: dict(n=sum(p["repo"] == repo for p in dps),
                            handle_100=sum(p["repo"] == repo and str(p["handle"]) == "100" for p in dps))
                 for repo in REPOS}
    # S5 landing URLs vs DOI
    ro_l, land = groups(ptrs, form_cmp="LANDING")
    lu = usable(land)
    if lu:
        RL, oL, eL, _ = ratio(lu, dc)
        lL, hL, _ = boot_ratio(lu, dc, b=500)
        out["S5_landing_vs_doi"] = dict(R=RL, lo=lL, hi=hL, n=len(lu))
    # S6 scope sensitivity
    ro6, dc6 = (usable(x) for x in groups(ptrs, scope=("1", "0")))
    R6, o6, e6, _ = ratio(ro6, dc6)
    l6, h6, _ = boot_ratio(ro6, dc6, b=500)
    k6 = sum(p["F1"] for p in ro6)
    l26, h26 = boot_share(ro6, b=500) if ro6 else (None, None)
    out["S6_all_outside_reflist"] = dict(R=R6, lo=l6, hi=h6, h1=h1_verdict(l6, h6, True, e6), ro_pointers=len(ro6),
                                         doi_pointers=len(dc6), h2_share=k6 / len(ro6) if ro6 else None, h2_lo=l26,
                                         h2_hi=h26)
    # S9 (D8): bounds on D7's assumption for the unreached successor searches
    s9 = {}
    for m in ("none_found", "all_found"):
        _, pm, _ = load_mode(mode, m)
        rb, db = (usable(x) for x in groups(pm))
        Rb, _, eb, _ = ratio(rb, db)
        lb, hb, _ = boot_ratio(rb, db, b=500)
        kb = sum(p["F1"] for p in rb)
        l2b, h2b = boot_share(rb, b=500)
        s9[m] = dict(R=Rb, lo=lb, hi=hb, h1=h1_verdict(lb, hb, cov_ok, eb), h2_share=kb / len(rb), h2_lo=l2b,
                     h2_hi=h2b, h2=h2_verdict(l2b, h2b))
    srch = [a_ for a_ in {p["pmcid"]: p for p in ptrs if p["need_successor"]}.values()]
    s9["articles_needing_search"] = len(srch)
    s9["articles_not_reached"] = sum(p["successor"] == "PENDING" for p in srch)
    out["S9_successor_bounds"] = s9
    # S8 successor contribution
    out["S8"] = {g: dict(F1_before=sum(p["F1_raw"] for p in ps), F1_after=sum(p["F1"] for p in ps), n=len(ps),
                         successor_pending=sum(p["need_successor"] and p["successor"] in ("PENDING", "UNSEARCHED") for p in ps))
                 for g, ps in (("RO", ro), ("DOI", dc))}
    # S4 + H3 frozen OSF at-risk set
    risk = [p for p in ro if p["repo"] == "osf" and p["state"] == "OK_KEY_ONLY" and p["successor"] != "FOUND"]
    write_csv(TAB / f"osf_at_risk_frozen{'_pilot' if mode == 'pilot' else ''}.csv",
              [dict(pmcid=p["pmcid"], node=p["target"].split(":")[1], key_sha=p["key_sha"], year=p["year"],
                    publisher=p["publisher"]) for p in risk])
    osf_ro = [p for p in ro if p["repo"] == "osf"]
    only_risk = 0
    by = defaultdict(list)
    for p in usable([q for q in ptrs if q["in_scope"] == "1" and q["group"] == "RO"]):
        by[p["pmcid"]].append(p)
    for pm, ps in by.items():
        if ps and all(p["repo"] == "osf" and p["form"] == "RO" and p["state"] == "OK_KEY_ONLY" and p["successor"] != "FOUND" for p in ps):
            only_risk += 1
    out["S4"] = dict(osf_ro_pointers=len(osf_ro), at_risk_pointers=len(risk),
                     at_risk_share=len(risk) / len(osf_ro) if osf_ro else None,
                     articles_with_at_risk=len({p["pmcid"] for p in risk}), articles_only_at_risk=only_risk,
                     by_year=dict(Counter(p["year"] for p in risk)),
                     top_publishers=Counter(p["publisher"] for p in risk).most_common(10))
    # S2 prevalence by year and publisher (articles with any in-scope repository pointer)
    arts_any = defaultdict(set)
    for p in ptrs:
        if p["in_scope"] == "1":
            arts_any[p["pmcid"]].add(p["form"])
    out["S2_note"] = "RO articles were harvested in full, DOI articles sampled (2,000 per repository): prevalence is " \
                     "reported as counts by year and publisher, not as a rate over a common denominator."
    out["S2_ro_articles_by_year"] = dict(sorted(Counter(p["year"] for p in ro if True).items()))
    out["S2_ro_by_publisher"] = Counter(p["publisher"] for p in ro).most_common(10)
    # state tables
    out["state_counts"] = {g: dict(Counter((p["repo"], p["state"]) for p in ps).most_common())
                           for g, ps in (("RO", ro_all), ("DOI", doi_all))}
    out["state_counts"] = {g: {f"{k[0]}|{k[1]}": v for k, v in d.items()} for g, d in out["state_counts"].items()}
    # pointer-level public table (no keys, no raw URLs)
    write_csv(TAB / f"pointers_checked{'_pilot' if mode == 'pilot' else ''}.csv",
              [{k: p[k] for k in ("pmcid", "group", "repo", "form", "target", "key_sha", "in_scope", "year", "band",
                                  "publisher", "state", "successor", "F1", "F2")} for p in ptrs])
    (RUN / "results" / ("summary_pilot.json" if mode == "pilot" else "summary.json")).write_text(
        json.dumps(out, indent=1, default=str))
    print(json.dumps({k: out[k] for k in ("H1", "H2")}, indent=1, default=str))


def write_csv(path, rows):
    if not rows:
        path.write_text("")
        return
    keys = list(rows[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
