"""Primary and secondary analyses exactly as preregistered in plan.md (commit bdd890b).

  analyse.py -> results/tables/primary.json, results/tables/analysis_set.csv, results/tables/strata_primary.csv
"""
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(__file__).resolve().parents[1]
DATA, T = RUN / "data", RUN / "results" / "tables"
sys.path.insert(0, str(RUN.parents[1] / "tools"))
from coverage import Coverage  # noqa: E402

SEED, B = 20261202, 2000
PRIMARY = (date(2025, 3, 1), date(2026, 10, 31))
PLACEBO = (date(2023, 1, 1), date(2024, 12, 31))
EARLY = {"EARLY_PHASE1", "PHASE1", "PHASE1+PHASE2"}
LATE = {"PHASE2", "PHASE2+PHASE3", "PHASE3", "PHASE4"}
ACTIVE = {"RECRUITING", "ACTIVE_NOT_RECRUITING", "NOT_YET_RECRUITING", "ENROLLING_BY_INVITATION"}
FUND = re.compile(r"fund|grant|\bnih\b|terminat|sponsor withdrew support", re.I)


def d(s):
    return date.fromisoformat(s) if isinstance(s, str) and len(s) == 10 else None


def load():
    c = pd.read_csv(DATA / "cohort.csv", dtype=str, keep_default_na=False)
    o = {}
    for line in open(DATA / "outcomes.jsonl"):
        s = json.loads(line)
        ps = s["protocolSection"]; st = ps.get("statusModule", {})
        tr = s.get("derivedSection", {}).get("miscInfoModule", {}).get("submissionTracking", {}) or {}
        cands = [st.get("resultsFirstSubmitDate"), tr.get("estimatedResultsFirstSubmitDate")]
        cands += [x.get("releaseDate") for x in tr.get("submissionInfos", []) or []]
        cands = [d(x) for x in cands if x]
        o[ps["identificationModule"]["nctId"]] = {
            "status": st.get("overallStatus", ""), "why_stopped": st.get("whyStopped", ""),
            "submit": min(cands) if cands else None, "disp": d(st.get("dispFirstSubmitDate")),
            "last_update": d(st.get("lastUpdateSubmitDate")), "has_results": bool(s.get("hasResults"))}
    c["status"] = c.nct.map(lambda n: o.get(n, {}).get("status", ""))
    c["why_stopped"] = c.nct.map(lambda n: o.get(n, {}).get("why_stopped", ""))
    c["submit"] = c.nct.map(lambda n: o.get(n, {}).get("submit"))
    c["disp"] = c.nct.map(lambda n: o.get(n, {}).get("disp"))
    c["last_update"] = c.nct.map(lambda n: o.get(n, {}).get("last_update"))
    c["outcome_found"] = c.nct.isin(o.keys())
    return c


def prep(c):
    c["due_d"] = c.due.map(d)
    c["pc_d"] = c.pc_date.map(d)
    c["eligible"] = ((c.study_type == "INTERVENTIONAL") & (c.pc_actual == "True") & c.due_d.notna()
                     & ~((c.enrollment_type == "ACTUAL") & (c.enrollment == "0")))
    c["window"] = c.due_d.map(lambda x: "primary" if x and PRIMARY[0] <= x <= PRIMARY[1]
                              else "placebo" if x and PLACEBO[0] <= x <= PLACEBO[1] else "other")
    c["certified"] = [bool(ds) and bool(du) and ds <= du for ds, du in zip(c.disp, c.due_d)]
    c["reported"] = [bool(s) and bool(du) and s <= du + timedelta(days=30) for s, du in zip(c.submit, c.due_d)]
    c["phase_g"] = c.phase.map(lambda p: "early" if p in EARLY else "late" if p in LATE else "na")
    c["pact"] = ((c.fda_drug == "True") | (c.fda_device == "True")) & ~c.phase.isin({"EARLY_PHASE1", "PHASE1"})
    c["half"] = c.due_d.map(lambda x: f"{x.year}H{1 if x.month <= 6 else 2}" if x else "")
    c["grant"] = c.exposed_grants.map(lambda s: s.split(";")[0] if s else "")
    return c


def ic_pool(c):
    ex = c[(c.group == "exposed") & c.eligible & c.window.isin(["primary", "placebo"]) & ~c.certified]
    keep = set(ex.ic.value_counts()[lambda v: v >= 5].index)
    c["ic_g"] = c.ic.map(lambda i: i if i in keep else "other")
    return c


def matched_rd(df):
    """Stratum-weighted (by exposed count) risk difference over strata with both groups present."""
    df = df.assign(key=df.ic_g + "|" + df.phase_g + "|" + df.pact.astype(str) + "|" + df.half)
    g = df.groupby(["key", "group"]).reported.agg(["mean", "size"]).unstack("group")
    g = g.dropna(subset=[("mean", "exposed"), ("mean", "unexposed")])
    w = g[("size", "exposed")]
    rd = float(((g[("mean", "exposed")] - g[("mean", "unexposed")]) * w).sum() / w.sum()) if len(g) else float("nan")
    return rd, g, int(w.sum()), int((df.group == "exposed").sum())


def boot_rd(df, rng):
    df = df.assign(key=df.ic_g + "|" + df.phase_g + "|" + df.pact.astype(str) + "|" + df.half)
    ex, un = df[df.group == "exposed"], df[df.group == "unexposed"]
    grants = ex.grant.unique()
    by_grant = {g: ex[ex.grant == g] for g in grants}
    un_by_key = {k: v for k, v in un.groupby("key")}
    out = []
    for _ in range(B):
        pick = rng.choice(grants, len(grants), replace=True)
        e = pd.concat([by_grant[g] for g in pick])
        u = pd.concat([v.sample(len(v), replace=True, random_state=int(rng.integers(1 << 31))) for v in un_by_key.values()])
        out.append(matched_rd(pd.concat([e, u]))[0])
    return np.array(out)


def analyse_window(c, win, rng, include_certified=False):
    df = c[c.eligible & (c.window == win) & c.group.isin(["exposed", "unexposed"])]
    if not include_certified:
        df = df[~df.certified]
    rd, strata, n_matched, n_exp = matched_rd(df)
    bs = boot_rd(df, rng)
    lo, hi = np.nanpercentile(bs, [2.5, 97.5])
    raw = df.groupby("group").reported.agg(["mean", "size"])
    return {"rd": round(rd, 4), "ci": [round(float(lo), 4), round(float(hi), 4)], "exposed_matched": n_matched,
            "exposed_total": n_exp, "unexposed_total": int((df.group == "unexposed").sum()),
            "raw_share": {k: round(float(v), 4) for k, v in raw["mean"].items()},
            "n": {k: int(v) for k, v in raw["size"].items()}}, bs, strata


def main():
    c = ic_pool(prep(load()))
    cov = Coverage("trials", T / "coverage.json")
    cov.add_counts(ok=int(c.outcome_found.sum()), drops={"no outcome record": int((~c.outcome_found).sum())})
    cov.save()
    rng = np.random.default_rng(SEED)
    prim, bs_p, strata_p = analyse_window(c, "primary", rng)
    plac, bs_q, _ = analyse_window(c, "placebo", rng)
    lo, hi = prim["ci"]
    if prim["rd"] <= -0.10 and hi < 0 and abs(plac["rd"]) <= 0.05:
        verdict = "Supported"
    elif lo > -0.05:
        verdict = "Refuted"
    else:
        verdict = "Inconclusive"
    did = bs_p - bs_q
    out = {"H1": {"primary": prim, "placebo": plac, "verdict": verdict,
                  "rule": "Supported if primary RD <= -10 pp, CI excludes 0 and |placebo RD| <= 5 pp; Refuted if primary CI > -5 pp"},
           "secondary": {}}
    out["secondary"]["did"] = {"estimate": round(prim["rd"] - plac["rd"], 4),
                               "ci": [round(float(x), 4) for x in np.nanpercentile(did, [2.5, 97.5])]}
    sens, _, _ = analyse_window(c, "primary", np.random.default_rng(SEED), include_certified=True)
    out["secondary"]["primary_with_certified"] = sens
    # reinstated against still-terminated (exposed trials only, primary window, unmatched shares)
    ex = c[c.eligible & (c.window == "primary") & (c.group == "exposed") & ~c.certified]
    out["secondary"]["reinstated_vs_terminated"] = {
        "all_reinstated": {"n": int((ex.all_reinstated == "True").sum()), "share": round(float(ex[ex.all_reinstated == "True"].reported.mean()), 4) if (ex.all_reinstated == "True").any() else None},
        "still_terminated": {"n": int((ex.all_reinstated != "True").sum()), "share": round(float(ex[ex.all_reinstated != "True"].reported.mean()), 4) if (ex.all_reinstated != "True").any() else None}}
    # logistic regression with the matching variables
    try:
        import statsmodels.formula.api as smf
        df = c[c.eligible & (c.window == "primary") & c.group.isin(["exposed", "unexposed"]) & ~c.certified].copy()
        df["y"] = df.reported.astype(int); df["exposed"] = (df.group == "exposed").astype(int); df["pact_i"] = df.pact.astype(int)
        m = smf.logit("y ~ exposed + C(ic_g) + C(phase_g) + pact_i + C(half)", data=df).fit(disp=False, maxiter=200)
        ci = m.conf_int().loc["exposed"]
        out["secondary"]["logit_exposed_or"] = {"or": round(float(np.exp(m.params["exposed"])), 3),
                                                "ci": [round(float(np.exp(ci[0])), 3), round(float(np.exp(ci[1])), 3)], "n": int(m.nobs)}
    except Exception as e:
        out["secondary"]["logit_exposed_or"] = {"error": f"{type(e).__name__}: {e}"}
    # registry staleness
    stale_base = c[(c.study_type == "INTERVENTIONAL") & (c.pc_actual != "True") & c.pc_d.notna()
                   & (c.pc_d < PRIMARY[1]) & c.group.isin(["exposed", "unexposed"])]
    stale = stale_base.assign(is_stale=[(lu is not None and lu < date(2025, 3, 1)) and st in ACTIVE
                                        for lu, st in zip(stale_base.last_update, stale_base.status)])
    plan3 = {"RECRUITING", "ACTIVE_NOT_RECRUITING", "NOT_YET_RECRUITING"}   # the plan's three statuses (D1)
    stale3 = stale_base.assign(is_stale=[(lu is not None and lu < date(2025, 3, 1)) and st in plan3
                                         for lu, st in zip(stale_base.last_update, stale_base.status)])
    out["secondary"]["registry_staleness_plan_statuses"] = {g: {"n": int((stale3.group == g).sum()), "stale": int(stale3[stale3.group == g].is_stale.sum())}
                                                       for g in ("exposed", "unexposed")}
    out["secondary"]["registry_staleness"] = {g: {"n": int((stale.group == g).sum()), "stale": int(stale[stale.group == g].is_stale.sum()),
                                                  "share": round(float(stale[stale.group == g].is_stale.mean()), 4) if (stale.group == g).any() else None}
                                              for g in ("exposed", "unexposed")}
    # whyStopped funding mentions: exposed vs unexposed, every trial with a stopping reason and a stopped status (no date
    # restriction; a date-restricted version is in exploratory.py, added after the review)
    ws = c[c.group.isin(["exposed", "unexposed"]) & (c.why_stopped != "") & c.status.isin(["TERMINATED", "SUSPENDED", "WITHDRAWN"])]
    ws = ws.assign(funding=ws.why_stopped.map(lambda s: bool(FUND.search(s))))
    out["secondary"]["why_stopped_funding"] = {g: {"n": int((ws.group == g).sum()), "funding": int(ws[ws.group == g].funding.sum())}
                                               for g in ("exposed", "unexposed")}
    out["secondary"]["counts"] = {"exposed_trials_all": int((c.group == "exposed").sum()),
                                  "exposed_status": c[c.group == "exposed"].status.value_counts().to_dict(),
                                  "certified_excluded_primary": int((c.eligible & (c.window == "primary") & c.certified & c.group.isin(["exposed", "unexposed"])).sum())}
    # Kaplan-Meier (planned): time from due date to submission, censored at the pull, trials completed after 2025-02-28
    pull = date(2026, 12, 2)
    km = c[c.eligible & c.group.isin(["exposed", "unexposed"]) & ~c.certified & c.pc_d.map(lambda x: x is not None and x > date(2025, 2, 28))]
    km = km[km.due_d.map(lambda x: x is not None and x <= pull)]
    def km_at(sub, days):
        t = [((s - du).days if s else (pull - du).days) for s, du in zip(sub.submit, sub.due_d)]
        e = [bool(s) for s in sub.submit]
        pts = sorted(zip(t, e)); n_risk = len(pts); surv = 1.0; i = 0
        while i < len(pts) and pts[i][0] <= days:
            ti = pts[i][0]; d = sum(1 for x in pts if x[0] == ti and x[1]); cnt = sum(1 for x in pts if x[0] == ti)
            if n_risk > 0 and d: surv *= 1 - d / n_risk
            n_risk -= cnt; i += cnt
        return round(1 - surv, 4)
    out["secondary"]["kaplan_meier_submitted_share"] = {g: {"n": int((km.group == g).sum()),
        **{f"by_due_plus_{d}d": km_at(km[km.group == g], d) for d in (0, 30, 90, 180)}} for g in ("exposed", "unexposed")}
    keep = ["nct", "group", "window", "eligible", "certified", "reported", "ic_g", "phase_g", "pact", "half", "grant",
            "all_reinstated", "status", "due", "submit"]
    c[keep].to_csv(T / "analysis_set.csv", index=False)
    strata_p.to_csv(T / "strata_primary.csv")
    (T / "primary.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
