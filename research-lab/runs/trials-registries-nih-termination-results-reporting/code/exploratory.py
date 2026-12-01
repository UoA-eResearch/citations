"""EXPLORATORY analyses added after the independent review (deviation D1). Not preregistered, not confirmatory.

Point estimates only unless stated. Uses the preregistered pipeline's functions so definitions match exactly.

  exploratory.py -> results/tables/exploratory.json
"""
import csv
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "code"))
import analyse as A  # noqa: E402

DATA, T = RUN / "data", RUN / "results" / "tables"
PULL = date(2026, 12, 2)
TERM = {"Terminated", "Reinstated (confirmed)", "Reinstated (unconfirmed)"}
WIN = (date(2025, 2, 28), date(2025, 8, 15))
CENTRE = re.compile(r"^\s*\d?(P30|P50|U54|UL1|KL2|UM1|OT2|U24)", re.I)   # centre / infrastructure awards only


def gw_grants():
    g = {}
    for r in csv.DictReader(open(next(DATA.glob("gw/*/data/nih_disruptions.csv")), encoding="utf-8")):
        m = A.re.compile(r"([A-Z]{2})\s*-?\s*(\d{6})").search(r["Award ID"]) if hasattr(A, "re") else None
        m = m or re.search(r"([A-Z]{2})\s*-?\s*(\d{6})", r["Award ID"])
        if not m:
            continue
        g.setdefault(m.group(1) + m.group(2), []).append(r)
    return g


def term_rows(rows):
    return [r for r in rows if r["Detailed Status"] in TERM and r["Earliest Disruption"]
            and WIN[0] <= date.fromisoformat(r["Earliest Disruption"]) <= WIN[1]]


def main():
    c = A.ic_pool(A.prep(A.load()))
    G = gw_grants()
    out = {"note": "Exploratory, added after the review (D1); not preregistered."}
    base = c[c.eligible & c.group.isin(["exposed", "unexposed"]) & ~c.certified]
    prim, plac = base[base.window == "primary"], base[base.window == "placebo"]

    # 1. exposure dilution among the primary exposed trials
    ex = prim[prim.group == "exposed"].copy()
    def grant_info(row):
        gs = [g for g in row.exposed_grants.split(";") if g]
        tr = [r for g in gs for r in term_rows(G.get(g, []))]
        dis = min(date.fromisoformat(r["Earliest Disruption"]) for r in tr)
        reinstated = all(r["Detailed Status"].startswith("Reinstated") for r in tr)
        rest = [r["Latest Restoration"] for r in tr if r["Latest Restoration"]]
        rest_d = max(date.fromisoformat(x) for x in rest) if reinstated and rest else None
        return dis, reinstated, rest_d
    info = ex.apply(grant_info, axis=1, result_type="expand"); info.columns = ["dis", "reinst", "rest"]
    ex = ex.join(info)
    fixed = [(du + timedelta(days=30) < d) or (s is not None and s < d) for du, d, s in zip(ex.due_d, ex.dis, ex.submit)]
    ex["fixed_before"] = fixed
    nih_ids = {}
    for line in open(DATA / "cohort_design.jsonl"):
        s = json.loads(line)["protocolSection"]["identificationModule"]
        nih_ids[s["nctId"]] = [x["id"] for x in s.get("secondaryIdInfos", []) if x.get("type") == "NIH"]
    ser = lambda i: (lambda m: m.group(1) + m.group(2) if m else None)(re.search(r"([A-Z]{2})\s*-?\s*(\d{6})", i.upper()))
    centre = sum(any(CENTRE.search(i) and ser(i) in set(eg.split(";")) for i in nih_ids.get(n, []))
                 for n, eg in zip(ex.nct, ex.exposed_grants))   # the TERMINATED grant itself is a centre award
    out["exposure_dilution_primary"] = {
        "exposed": len(ex), "only_reinstated_grants": int(ex.reinst.sum()),
        "restored_before_deadline": int(sum(r is not None and r < du for r, du in zip(ex.rest, ex.due_d))),
        "still_terminated": int((~ex.reinst).sum()), "completed_before_disruption": int(sum(p < d for p, d in zip(ex.pc_d, ex.dis))),
        "outcome_fixed_before_disruption": int(sum(fixed)), "linked_via_centre_or_infrastructure_award": int(centre),
        "median_disruption_days_if_reinstated": float(np.median([(r - d).days for r, d in zip(ex.rest, ex.dis) if r is not None]))}

    # 2. sensitivities (point estimates)
    def rd(df):
        return round(A.matched_rd(df)[0], 4)
    keep_ex = set(ex[~ex.fixed_before].nct)
    after = set(ex[[p >= d for p, d in zip(ex.pc_d, ex.dis)]].nct)
    still = set(ex[~ex.reinst].nct)
    sens = {
        "primary_excluding_outcome_fixed_before_disruption": rd(prim[(prim.group == "unexposed") | prim.nct.isin(keep_ex)]),
        "primary_completion_on_or_after_disruption": rd(prim[(prim.group == "unexposed") | prim.nct.isin(after)]),
        "primary_still_terminated_only": rd(prim[(prim.group == "unexposed") | prim.nct.isin(still)])}
    def regrace(df, days):
        df = df.copy(); df["reported"] = [bool(s) and s <= du + timedelta(days=days) for s, du in zip(df.submit, df.due_d)]
        return df
    def rd_halfonly(df):
        df = df.assign(ic_g="all", phase_g="all", pact=False)
        return round(A.matched_rd(df)[0], 4)
    raw = plac.groupby("group").reported.mean()
    sens.update({
        "placebo_grace_0d": rd(regrace(plac, 0)), "placebo_grace_90d": rd(regrace(plac, 90)),
        "placebo_grace_180d": rd(regrace(plac, 180)), "placebo_halfyear_only_matching": rd_halfonly(plac),
        "placebo_raw_difference": round(float(raw["exposed"] - raw["unexposed"]), 4),
        "primary_grace_0d": rd(regrace(prim, 0)), "primary_grace_90d": rd(regrace(prim, 90)),
        "primary_grace_180d": rd(regrace(prim, 180)), "primary_halfyear_only_matching": rd_halfonly(prim)})
    termg = {g: term_rows(r) for g, r in G.items() if term_rows(r)}
    rfs = {}
    for line in open(DATA / "outcomes.jsonl"):
        s_ = json.loads(line); rfs[s_["protocolSection"]["identificationModule"]["nctId"]] = s_["protocolSection"]["statusModule"].get("resultsFirstSubmitDate")
    trk = prim[prim.reported & prim.nct.map(lambda n: not rfs.get(n))]
    out["context"] = {"grants_terminated_in_window": len(termg),
                      "share_reinstated": round(sum(all(x["Detailed Status"].startswith("Reinstated") for x in v) for v in termg.values()) / len(termg), 3),
                      "on_time_via_submission_tracking_only_primary": {k: int(v) for k, v in trk.group.value_counts().items()}}
    out["sensitivities"] = sens

    # 3. matched comparator shares (exposed share and the stratum-weighted unexposed share)
    def matched_shares(df):
        _, g, n, _ = A.matched_rd(df)
        w = g[("size", "exposed")]
        return {"exposed": round(float((g[("mean", "exposed")] * w).sum() / w.sum()), 4),
                "matched_unexposed": round(float((g[("mean", "unexposed")] * w).sum() / w.sum()), 4), "exposed_matched": n}
    out["matched_shares"] = {"primary": matched_shares(prim), "placebo": matched_shares(plac)}

    # 4. stopping reasons restricted to records updated since 2025-03-01
    ws = c[c.group.isin(["exposed", "unexposed"]) & (c.why_stopped != "") & c.status.isin(["TERMINATED", "SUSPENDED", "WITHDRAWN"])].copy()
    ws["rule"] = ws.why_stopped.map(lambda s: bool(A.FUND.search(s)))
    noterm = re.compile(r"fund|grant|\bnih\b|sponsor withdrew support", re.I)
    ws["rule_noterm"] = ws.why_stopped.map(lambda s: bool(noterm.search(s)))
    ws["recent"] = ws.last_update.map(lambda d: d is not None and d >= date(2025, 3, 1))
    def share(df, col):
        return {g: f"{int(df[df.group == g][col].sum())}/{int((df.group == g).sum())}" for g in ("exposed", "unexposed")}
    out["why_stopped"] = {"all_rule": share(ws, "rule"), "recent_rule": share(ws[ws.recent], "rule"),
                          "all_rule_without_terminat": share(ws, "rule_noterm"), "recent_rule_without_terminat": share(ws[ws.recent], "rule_noterm")}

    # 5. staleness among trials listed as active
    sb = c[(c.study_type == "INTERVENTIONAL") & (c.pc_actual != "True") & c.pc_d.notna() & (c.pc_d < A.PRIMARY[1])
           & c.group.isin(["exposed", "unexposed"]) & c.status.isin(A.ACTIVE)].copy()
    sb["stale"] = sb.last_update.map(lambda d: d is not None and d < date(2025, 3, 1))
    allact = c[c.group.isin(["exposed", "unexposed"]) & c.status.isin(A.ACTIVE) & (c.study_type == "INTERVENTIONAL")].copy()
    allact["stale"] = allact.last_update.map(lambda d: d is not None and d < date(2025, 3, 1))
    out["staleness_active_only"] = {"past_anticipated_completion": share(sb, "stale"), "all_active_trials": share(allact, "stale")}

    # 6. Kaplan-Meier numbers at risk (same cohort as analyse.py)
    km = c[c.eligible & c.group.isin(["exposed", "unexposed"]) & ~c.certified & c.pc_d.map(lambda x: x is not None and x > date(2025, 2, 28))]
    km = km[km.due_d.map(lambda x: x is not None and x <= PULL)]
    def at_risk(sub, days):
        return int(sum(1 for s, du in zip(sub.submit, sub.due_d)
                       if (s is None or (s - du).days >= days) and (PULL - du).days >= days))
    out["km_at_risk"] = {g: {f"day_{d}": at_risk(km[km.group == g], d) for d in (0, 30, 90, 180)} for g in ("exposed", "unexposed")}

    # 7. ExPORTER link cross-check (file supplied by the owner on 2026-12-02)
    xp = DATA / "exporter_clinicalstudies.csv"
    if xp.exists():
        links = {}
        for r in csv.DictReader(open(xp, encoding="utf-8", errors="replace")):
            m = re.search(r"([A-Z]{2})(\d{6})", r["Core Project Number"].upper())
            if m and r["ClinicalTrials.gov ID"].startswith("NCT"):
                links.setdefault(r["ClinicalTrials.gov ID"], set()).add(m.group(1) + m.group(2))
        termset = {g for g, rows in G.items() if term_rows(rows)}
        xp_exposed = {n for n, gs in links.items() if gs & termset}
        reg_exposed = set(c[c.group == "exposed"].nct)
        ce = c.copy()
        ce["xp_exposed"] = ce.nct.isin(xp_exposed)
        pr = ce[ce.eligible & (ce.window == "primary") & ~ce.certified & (ce.group != "other_disruption")]
        union = pr.assign(group=["exposed" if (g == "exposed" or x) else g for g, x in zip(pr.group, pr.xp_exposed)])
        out["exporter_crosscheck"] = {
            "exporter_links": sum(len(v) for v in links.values()), "trials_with_links": len(links),
            "exposed_by_exporter_all": len(xp_exposed), "exposed_by_registry_all": len(reg_exposed),
            "overlap_all": len(xp_exposed & reg_exposed), "exporter_only_all": len(xp_exposed - reg_exposed),
            "primary_window_exposed_union": int((union.group == "exposed").sum()),
            "primary_rd_union_link": rd(union),
            "note": "ExPORTER-only exposed trials outside the 31,166-study registry cohort cannot enter (no design or outcome pulled)"}

    # 7b. ExPORTER-linked exposed trials OUTSIDE the registry cohort (list no NIH grant on ClinicalTrials.gov):
    #     fetched once, the study's own eligibility, window and outcome rules applied; uncontrolled (no comparators)
    if xp.exists():
        sys.path.insert(0, str(RUN / "code"))
        from fetch_cohort import get
        outside = sorted(xp_exposed - set(c.nct))
        fields = ["protocolSection.identificationModule.nctId", "protocolSection.designModule.studyType",
                  "protocolSection.statusModule.primaryCompletionDateStruct", "protocolSection.designModule.enrollmentInfo",
                  "protocolSection.statusModule.resultsFirstSubmitDate", "protocolSection.statusModule.dispFirstSubmitDate",
                  "derivedSection.miscInfoModule.submissionTracking"]
        recs = []
        for i in range(0, len(outside), 200):
            d = get({"filter.ids": ",".join(outside[i:i + 200]), "fields": ",".join(fields), "pageSize": 1000, "format": "json"})
            recs += d.get("studies", [])
        res = {"primary": [0, 0], "placebo": [0, 0]}
        n_int = 0
        for r in recs:
            ps = r["protocolSection"]; st = ps.get("statusModule", {}); de = ps.get("designModule", {})
            if de.get("studyType") != "INTERVENTIONAL":
                continue
            n_int += 1
            pcd = st.get("primaryCompletionDateStruct", {})
            if pcd.get("type") != "ACTUAL" or not pcd.get("date"):
                continue
            enr = de.get("enrollmentInfo", {})
            if enr.get("type") == "ACTUAL" and enr.get("count") == 0:
                continue
            import calendar
            y, m, *dd = [int(x) for x in pcd["date"].split("-")]
            pc = date(y, m, dd[0] if dd else calendar.monthrange(y, m)[1])
            due = date(pc.year + 1, pc.month, min(pc.day, 28) if (pc.month == 2 and pc.day == 29) else pc.day)
            disp = st.get("dispFirstSubmitDate")
            if disp and date.fromisoformat(disp) <= due:
                continue
            tr = r.get("derivedSection", {}).get("miscInfoModule", {}).get("submissionTracking", {}) or {}
            cands = [st.get("resultsFirstSubmitDate"), tr.get("estimatedResultsFirstSubmitDate")] + [x.get("releaseDate") for x in tr.get("submissionInfos", []) or []]
            cands = [date.fromisoformat(x) for x in cands if x]
            sub = min(cands) if cands else None
            win = "primary" if A.PRIMARY[0] <= due <= A.PRIMARY[1] else "placebo" if A.PLACEBO[0] <= due <= A.PLACEBO[1] else None
            if win:
                res[win][1] += 1
                res[win][0] += int(sub is not None and sub <= due + timedelta(days=30))
        out["exporter_only_outside_cohort"] = {
            "trials": len(outside), "fetched": len(recs), "interventional": n_int,
            "primary_on_time": f"{res['primary'][0]}/{res['primary'][1]}", "placebo_on_time": f"{res['placebo'][0]}/{res['placebo'][1]}",
            "registry_link_recall_of_exporter_exposed": f"{len(xp_exposed & reg_exposed)}/{len(xp_exposed)}",
            "note": "uncontrolled: these trials list no NIH grant on ClinicalTrials.gov, so no matched comparators were drawn"}
    # staleness, active-listed trials, with the plan's three statuses
    plan3 = {"RECRUITING", "ACTIVE_NOT_RECRUITING", "NOT_YET_RECRUITING"}
    sb3 = sb[sb.status.isin(plan3)]
    out["staleness_active_only"]["past_anticipated_completion_plan_statuses"] = share(sb3, "stale")
    # DeVito et al.'s window: likely applicable trials due 2018-01-18 .. 2019-09-16
    dv = c[c.eligible & ~c.certified & (c.group == "unexposed") & c.pact
           & c.due_d.map(lambda x: x is not None and date(2018, 1, 18) <= x <= date(2019, 9, 16))]
    out["devito_window_pact"] = {"n": int(len(dv)), "on_time": round(float(dv.reported.mean()), 3)}

    # registration dates of the primary exposed trials (studyFirstSubmitDate, fetched once)
    from fetch_cohort import get as _get
    d = _get({"filter.ids": ",".join(ex.nct), "fields": "protocolSection.identificationModule.nctId,protocolSection.statusModule.studyFirstSubmitDate", "pageSize": 1000, "format": "json"})
    reg = {x["protocolSection"]["identificationModule"]["nctId"]: date.fromisoformat(x["protocolSection"]["statusModule"]["studyFirstSubmitDate"]) for x in d["studies"]}
    out["registration_primary_exposed"] = {
        "registered_after_disruption": int(sum(reg[n] > dd for n, dd in zip(ex.nct, ex.dis))),
        "registered_after_disruption_and_completion": int(sum(reg[n] > dd and reg[n] > pc for n, dd, pc in zip(ex.nct, ex.dis, ex.pc_d)))}

    # 8. trend capped at deadlines that had passed (due <= 2026-10-31), and applicable trials as a benchmark
    tr = c[c.eligible & ~c.certified & c.group.isin(["exposed", "unexposed"]) & c.due_d.map(lambda x: x is not None and x <= A.PRIMARY[1])].copy()
    tr["year"] = tr.due_d.map(lambda x: x.year)
    out["trend_capped"] = {str(y): round(float(v), 3) for y, v in tr[tr.group == "unexposed"].groupby("year").reported.mean().items() if y >= 2015}
    out["trend_capped_pact"] = {str(y): round(float(v), 3) for y, v in tr[(tr.group == "unexposed") & tr.pact].groupby("year").reported.mean().items() if 2017 <= y <= 2026}
    (T / "exploratory.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
