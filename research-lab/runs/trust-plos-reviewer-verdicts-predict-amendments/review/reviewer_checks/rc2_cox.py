"""Reviewer check 2: own stratified Cox (Breslow and Efron), Wald and profile-likelihood CIs, and sensitivity fits.
Nothing imported from the study's code. usage: venv/bin/python -I rc2_cox.py RUN_DIR
"""
import sys, json, numpy as np, pandas as pd
RUN = sys.argv[1]

def prep(t, e, s):
    """per stratum: list of (event idx, risk idx) per distinct event time"""
    out = []
    for g in np.unique(s):
        ix = np.where(s == g)[0]
        tt, ee = t[ix], e[ix]
        for u in np.unique(tt[ee == 1]):
            out.append((ix[(tt == u) & (ee == 1)], ix[tt >= u]))
    return out

def lgh(b, X, sets, efron=False):
    eta = X @ b; w = np.exp(eta); p = X.shape[1]
    ll = 0.0; g = np.zeros(p); H = np.zeros((p, p))
    for D, R in sets:
        d = len(D); XR = X[R]; wR = w[R]
        S0 = wR.sum(); S1 = wR @ XR; S2 = (XR * wR[:, None]).T @ XR
        ll += eta[D].sum(); g += X[D].sum(0)
        if efron and d > 1:
            XD = X[D]; wD = w[D]; D0 = wD.sum(); D1 = wD @ XD; D2 = (XD * wD[:, None]).T @ XD
            for k in range(d):
                f = k / d; a0 = S0 - f * D0; a1 = S1 - f * D1; a2 = S2 - f * D2
                ll -= np.log(a0); m = a1 / a0; g -= m; H -= a2 / a0 - np.outer(m, m)
        else:
            m = S1 / S0; ll -= d * np.log(S0); g -= d * m; H -= d * (S2 / S0 - np.outer(m, m))
    return ll, g, H

def fit(X, sets, efron=False, fixed=None):
    """fixed=(j, value) holds coefficient j fixed (for the profile likelihood)."""
    p = X.shape[1]; b = np.zeros(p); free = np.arange(p)
    if fixed is not None:
        b[fixed[0]] = fixed[1]; free = np.array([i for i in range(p) if i != fixed[0]])
    for it in range(50):
        ll, g, H = lgh(b, X, sets, efron)
        if len(free) == 0: break
        step = np.linalg.solve(-H[np.ix_(free, free)], g[free])
        b[free] += step
        if np.abs(step).max() < 1e-10: break
    ll, g, H = lgh(b, X, sets, efron)
    return b, ll, H

def summarize(X, sets, j=0, efron=False, profile=False):
    b, ll, H = fit(X, sets, efron)
    se = np.sqrt(np.diag(np.linalg.inv(-H)))[j]
    r = dict(HR=np.exp(b[j]), lo=np.exp(b[j] - 1.959964 * se), hi=np.exp(b[j] + 1.959964 * se))
    if profile:
        def dev(v): return 2 * (ll - fit(X, sets, efron, (j, v))[1]) - 3.841459
        for sign, key in ((-1, "plo"), (1, "phi")):
            a, c = b[j], b[j] + sign * 3 * se
            for _ in range(40):
                mid = (a + c) / 2
                if dev(mid) < 0: a = mid
                else: c = mid
            r[key] = np.exp((a + c) / 2)
    return {k: round(float(v), 4) for k, v in r.items()}

ALIAS = {"usa": "United States of America", "united states": "United States of America", "us": "United States of America",
         "u.s.a.": "United States of America", "uk": "United Kingdom", "england": "United Kingdom", "scotland": "United Kingdom",
         "wales": "United Kingdom", "p.r. china": "China", "people's republic of china": "China", "pr china": "China",
         "p. r. china": "China", "the netherlands": "Netherlands", "korea": "Republic of Korea", "south korea": "Republic of Korea"}

def design(df, expo, country=True, subjects=True, authors=True, rounds=True, time=True, extra_alias=None):
    cols = [df[expo].astype(float)]
    if country:
        al = dict(ALIAS); al.update(extra_alias or {})
        c = df.country.str.strip().map(lambda s: al.get(s.lower(), s))
        top = c[c != ""].value_counts().index[:15]
        cg = np.where(c.isin(top), c, "other")
        cols.append(pd.get_dummies(pd.Series(cg, index=df.index)).drop(columns="other").astype(float))
    if rounds:
        for v in (2, 3): cols.append((df.n_rounds_q.clip(upper=3) == v).astype(float).rename(f"rounds{v}"))
        for v in (2, 3): cols.append((df.final_n_reviewers.clip(upper=3) == v).astype(float).rename(f"rev{v}"))
    if authors: cols.append(np.log(df.n_authors.clip(lower=1)).rename("la"))
    if time:
        d = (pd.to_datetime(df.accepted, errors="coerce") - pd.to_datetime(df.received, errors="coerce")).dt.days
        miss = d.isna() | (d < 0); lg = np.log1p(d.where(~miss)); med = lg.median()
        cols += [lg.fillna(med).rename("lrd"), miss.astype(float).rename("rmiss")]
    if subjects:
        sp = df.subjects.str.split("|"); cnt = pd.Series([s for l in sp for s in l if s]).value_counts()
        for s in cnt[cnt >= 0.01 * len(df)].index: cols.append(sp.map(lambda l, s=s: float(s in l)).rename("s_" + s))
    X = pd.concat(cols, axis=1)
    X = X.loc[:, X.std() > 0]
    return X

if __name__ == "__main__":
    df = pd.read_csv(RUN + "/data/analysis.csv", keep_default_na=False)
    for c in ("exposure", "n_rounds_q", "final_n_reviewers", "n_authors", "e_primary"): df[c] = df[c].astype(int)
    st = pd.read_csv("cache/struct.csv"); df = df.merge(st, on="doi")
    strata = (df.journal + "_" + df.pub_date.str[:4]).values
    t, e = df.t_primary.astype(float).values, df.e_primary.values
    sets = prep(t, e, strata)
    res = {}
    X = design(df, ["exposure"])
    print("columns", X.shape[1], "strata", len(set(strata)), "events", e.sum())
    res["primary_breslow_wald_profile"] = summarize(X.values, sets, profile=True)
    res["primary_efron_wald_profile"] = summarize(X.values, sets, efron=True, profile=True)
    ties = sum(len(D) > 1 for D, R in sets); res["tied_event_times"] = int(ties)
    # no +0.5 offset changes nothing in a rank-based fit unless t=0.5 events tie with censoring; report count
    res["events_at_day0"] = int(((t == 0.5) & (e == 1)).sum())
    # strata journal only x year vs pub-year-month strata (finer calendar control)
    s2 = (df.journal + "_" + df.pub_date.str[:7]).values
    res["strata_journal_x_month"] = summarize(X.values, prep(t, e, s2))
    # structure of the exposure: objection in the LAST decision letter (stands at acceptance) vs in an earlier letter
    df["x_last"] = ((df.exposure == 1) & (df.final_is_last_dl == 1)).astype(int)
    df["x_earlier"] = ((df.exposure == 1) & (df.final_is_last_dl == 0)).astype(int)
    df["u_earlier"] = ((df.exposure == 0) & (df.final_is_last_dl == 0)).astype(int)
    print(df.groupby(["x_last", "x_earlier", "u_earlier"]).agg(n=("e_primary", "size"), ev=("e_primary", "sum")))
    for name, kw in (("full", {}), ("strata_only", dict(country=False, subjects=False, authors=False, rounds=False, time=False))):
        X2 = design(df, ["x_last", "x_earlier"], **kw)
        res[f"split_{name}_objection_in_last_letter"] = summarize(X2.values, sets, j=0)
        res[f"split_{name}_objection_in_earlier_letter"] = summarize(X2.values, sets, j=1)
        X3 = design(df, ["x_last", "x_earlier", "u_earlier"], **kw)
        for j, n in enumerate(["x_last", "x_earlier", "u_earlier(no objection, answers not in last letter)"]):
            res[f"split3_{name}_{n}"] = summarize(X3.values, sets, j=j)
    # restricted to articles whose final answers are in the last decision letter
    sub = df[df.final_is_last_dl == 1]
    ss = prep(sub.t_primary.astype(float).values, sub.e_primary.values, (sub.journal + "_" + sub.pub_date.str[:4]).values)
    Xs = design(sub, ["exposure"]); ev = sub.e_primary.values
    Xs = Xs.loc[:, [c for c in Xs.columns if not (set(np.unique(Xs[c])) <= {0., 1.} and ((Xs[c].values * ev).sum() == 0 or ((1 - Xs[c].values) * ev).sum() == 0)) or c == "exposure"]]
    res["restricted_final_in_last_letter"] = dict(n=len(sub), exposed=int(sub.exposure.sum()), events=int(ev.sum()),
                                                 ev_exposed=int(sub.e_primary[sub.exposure == 1].sum()), **summarize(Xs.values, ss))
    # decomposition
    for name, kw in (("no_time", dict(time=False)), ("no_rounds", dict(rounds=False)), ("no_time_no_rounds", dict(time=False, rounds=False))):
        res["full_" + name] = summarize(design(df, ["exposure"], **kw).values, sets)
    # more country aliases
    extra = {"türkiye": "Turkey", "turkiye": "Turkey", "islamic republic of iran": "Iran", "russian federation": "Russia",
             "united states of america": "United States of America", "republic of korea": "Republic of Korea", "viet nam": "Vietnam",
             "people’s republic of china": "China", "united kingdom": "United Kingdom", "northern ireland": "United Kingdom"}
    res["more_country_aliases"] = summarize(design(df, ["exposure"], extra_alias=extra).values, sets)
    # other outcomes, replicate
    for o in ("S1_retraction_eoc", "S2_corr_substantive", "S3_negative_control_minor"):
        eo = df["e_" + o].astype(int).values; so = prep(df["t_" + o].astype(float).values, eo, strata)
        Xo = design(df, ["exposure"])
        keep = [c for c in Xo.columns if c == "exposure" or not (set(np.unique(Xo[c])) <= {0., 1.} and ((Xo[c].values * eo).sum() == 0 or ((1 - Xo[c].values) * eo).sum() == 0))]
        res[o] = summarize(Xo[keep].values, so)
        X2 = design(df, ["x_last", "x_earlier"])[[c for c in keep if c != "exposure"] + ["x_last", "x_earlier"]]
        cols = list(X2.columns)
        res[o + "_x_last"] = summarize(X2.values, so, j=cols.index("x_last")); res[o + "_x_earlier"] = summarize(X2.values, so, j=cols.index("x_earlier"))
    json.dump(res, open("rc2_results.json", "w"), indent=1)
    print(json.dumps(res, indent=1))
