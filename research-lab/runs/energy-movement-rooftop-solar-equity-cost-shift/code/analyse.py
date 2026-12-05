"""Deciding run for the rooftop-solar study: H1, H2 and S1-S11 (plan.md sections 1-2, D1-D5).

  venv/bin/python -I code/analyse.py          -> results/tables/*.csv, results/summary.json, results/figures/*

Run once, after build.py full and the synthetic check. Reads sa2_covariates_units.csv (D4), solar_sa2.csv, edb.csv.
"""
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import model as M  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from coverage import Coverage  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
TAB = RUN / "results" / "tables"
FIG = RUN / "results" / "figures"
SHARES = (0.25, 0.40, 0.60)
BAR = 10.0
NEED = 25


def _boot(args):
    a, y = args
    return M.cluster_bootstrap(a, y, B=999, seed=20261206)


def h1_verdict(r):
    if r["rr"] >= 2.0 and r["lo"] > 1.5:
        return "Supported"
    if r["hi"] < 2.0:
        return "Refuted"
    return "Inconclusive"


def h2_verdict(counts):
    if counts[0.40] >= NEED and counts[0.60] >= NEED:
        return "Supported"
    if counts[0.40] < NEED and counts[0.25] < NEED:
        return "Refuted"
    return "Inconclusive"


def caption(name, text):
    (FIG / f"{name}.txt").write_text(text.strip() + "\n")


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    out = {}
    cov = pd.read_csv(TAB / "sa2_covariates_units.csv", dtype={"sa2": str})  # D4: harmonised 2018/2023 SA2 units
    sol = pd.read_csv(TAB / "solar_sa2.csv", dtype={"sa2": str})
    synth = json.loads((TAB / "synthetic_summary.json").read_text())
    use_boot = synth["rule"]["switch_to_bootstrap"]
    t = cov.merge(sol, on="sa2", how="left")
    for c in ("lower", "mid", "upper", "calib", "n_rows", "n_suppressed"):
        if c in t:
            t[c] = t[c].fillna(0.0)
    a = M.analysis_set(t)
    out["analysis_set"] = dict(sa2=int(len(a)), households=float(a.households.sum()), tas=int(a.ta.nunique()),
                               solar_mid_in_set=float(a.mid.sum()), solar_mid_all=float(t.mid.sum()),
                               solar_mid_outside_set=float(t.mid.sum() - a.mid.sum()))

    # ---------------------------------------------------------------- H1 and S1, S10
    rows = []
    treat = ["mid", "lower", "upper"] + (["calib"] if "calib" in a else [])
    for tr in treat:
        p, c, method, conv, llf, aic = M.h1(a, a[tr])
        r = M.rr(p, c, "quintile_1")
        r.update(treatment=tr, method=method, converged=conv, aic=aic, alpha=float(p.get("alpha", np.nan)))
        for q in (2, 3, 4):
            r[f"rr_q{q}"] = float(np.exp(p[f"quintile_{q}"]))
        rows.append(r)
    p, c, method, conv, llf, aic = M.h1(a, a["mid"], poisson=True)
    r = M.rr(p, c, "quintile_1")
    r.update(treatment="mid (S10 Poisson QMLE)", method=method, converged=conv, aic=aic)
    rows.append(r)
    h1t = pd.DataFrame(rows)
    cv = Coverage("h1_models", TAB / "coverage.json", allowed=("Poisson QMLE fallback",))
    for _, rw in h1t.iloc[:-1].iterrows():
        cv.attempt(rw.treatment)
        if rw.method.startswith("nb2"):
            cv.ok(rw.treatment)
        else:
            cv.fallback(rw.treatment, "Poisson QMLE fallback")
    cv.save()
    h1t["wald_lo"], h1t["wald_hi"] = h1t["lo"], h1t["hi"]
    h1t["ci"] = "Wald, TA-clustered"
    if use_boot:  # D3: every suppression treatment (S1) gets the same CI method as the primary
        with Pool(len(treat)) as pool:
            boots = pool.map(_boot, [(a, a[tr].to_numpy()) for tr in treat])
        for k, b in enumerate(boots):
            h1t.loc[k, ["lo", "hi", "ci", "boot_ok"]] = [b["lo"], b["hi"], "TA cluster bootstrap (999)", b["n_ok"]]
    primary = h1t.iloc[0].to_dict()
    for i, rr in h1t.iterrows():
        h1t.loc[i, "verdict"] = h1_verdict(rr)
    h1t.to_csv(TAB / "h1_rr.csv", index=False)
    v1 = h1_verdict(primary)
    s1 = [h1t.loc[h1t.treatment == tr, "verdict"].iloc[0] for tr in treat[1:]]
    out["H1"] = dict(primary={k: primary[k] for k in ("rr", "lo", "hi", "ci", "wald_lo", "wald_hi", "method", "rr_q2",
                                                      "rr_q3", "rr_q4", "alpha")},
                     verdict=v1, fragile=bool(any(v != v1 for v in s1)),
                     s1={tr: dict(rr=float(h1t.loc[h1t.treatment == tr, "rr"].iloc[0]),
                                  lo=float(h1t.loc[h1t.treatment == tr, "lo"].iloc[0]),
                                  hi=float(h1t.loc[h1t.treatment == tr, "hi"].iloc[0]),
                                  verdict=h1t.loc[h1t.treatment == tr, "verdict"].iloc[0]) for tr in treat[1:]},
                     s10=dict(rr=float(h1t.iloc[-1].rr), lo=float(h1t.iloc[-1].lo), hi=float(h1t.iloc[-1].hi)),
                     synthetic_bias_flag=synth["rule"]["bias_flag"], synthetic_rel_bias=synth["rule"]["rel_bias_rr2_mid"])

    # raw rates by quintile (descriptive)
    raw = a.groupby("quintile").agg(sa2=("sa2", "size"), households=("households", "sum"), solar_mid=("mid", "sum"),
                                    solar_lower=("lower", "sum"), solar_upper=("upper", "sum"))
    raw["per_100_households_mid"] = 100 * raw.solar_mid / raw.households
    raw.to_csv(TAB / "h1_raw_by_quintile.csv")
    out["raw_per_100_households"] = raw.per_100_households_mid.round(3).to_dict()

    # S2 per person
    ap = a[a["pop"] > 0]
    p, c, method, *_ = M.h1(ap, ap["mid"], exposure="pop")
    out["S2_per_person"] = dict(M.rr(p, c, "quintile_1"), method=method, sa2=int(len(ap)))
    # S3 decile curve
    a["decile_i"] = a.decile.astype(int)
    p, c, method, *_ = M.h1(a, a["mid"], factor="decile_i", ref=10)
    dec = pd.DataFrame([dict(decile=d, **M.rr(p, c, f"decile_i_{d}")) for d in range(1, 10)])
    dec.to_csv(TAB / "s3_decile_rr.csv", index=False)
    out["S3_decile"] = dec.set_index("decile").rr.round(3).to_dict()
    # S4 tenure and housing
    a4 = a[a.owned_share.notna() & a.sep_house_share.notna()].copy()
    a4["owned10"] = a4.owned_share * 10
    a4["sephouse10"] = a4.sep_house_share * 10
    p, c, m4, _, _, aic_both = M.h1(a4, a4["mid"], extra=("owned10", "sephouse10"))
    s4 = dict(rr_q1_adjusted=M.rr(p, c, "quintile_1"), owned_per10=M.rr(p, c, "owned10"),
              sephouse_per10=M.rr(p, c, "sephouse10"), method=m4, sa2=int(len(a4)), aic_nzdep_plus_tenure=aic_both)
    p, c, _, _, _, aic_ten = M.h1(a4, a4["mid"], factor=None, extra=("owned10", "sephouse10"))
    p0, c0, _, _, _, aic_dep = M.h1(a4, a4["mid"])
    s4.update(aic_tenure_only=aic_ten, aic_nzdep_only=aic_dep, tenure_only_owned_per10=M.rr(p, c, "owned10"),
              tenure_only_sephouse_per10=M.rr(p, c, "sephouse10"), rr_q1_same_set=M.rr(p0, c0, "quintile_1"))
    out["S4_tenure"] = s4
    # S5 system size
    sz = a[a.kw_mid.notna() & (a.mid > 0)]
    s5 = sz.groupby("quintile").apply(lambda g: np.average(g.kw_mid, weights=g.mid), include_groups=False)
    out["S5_kw_by_quintile"] = s5.round(3).to_dict()

    # ---------------------------------------------------------------- H2, S6, S7, S9, S11
    e = pd.read_csv(TAB / "edb.csv")
    e = e[e[["S", "K", "Y", "N", "r"]].notna().all(axis=1)].copy()

    def c_e(rate, s, y=None, n=None, sS=None):
        y = e.Y if y is None else y
        n = e.N if n is None else n
        ar = s * rate * e.K * y
        return ar, ar / (n - e.S)

    counts, tab = {}, e[["edb", "r", "r_dist", "K", "S", "N", "Y"]].copy()
    for s in SHARES:
        ar, ce = c_e(e.r, s)
        tab[f"AR_{s}"] = ar
        tab[f"C_{s}"] = ce
        counts[s] = int((ce < BAR).sum())
    tab.sort_values("C_0.4", ascending=False).to_csv(TAB / "s11_edb_table.csv", index=False)
    out["H2"] = dict(n_edbs=int(len(e)), counts_under_10={str(k): v for k, v in counts.items()},
                     verdict=h2_verdict(counts), median_C={str(s): float(tab[f"C_{s}"].median()) for s in SHARES},
                     max_C={str(s): float(tab[f"C_{s}"].max()) for s in SHARES},
                     national_AR={str(s): float(tab[f"AR_{s}"].sum()) for s in SHARES},
                     national_C={str(s): float(tab[f"AR_{s}"].sum() / (e.N - e.S).sum()) for s in SHARES})
    # D5b robustness: Network Tasman keeps the whole Tasman region; Nelson Electricity counted both ways
    if "region_split" in e and e.region_split.any() and "S_unsplit" in e:
        f = e[e.edb != "Nelson Electricity"].copy()
        m = f.edb == "Network Tasman"
        f.loc[m, "S"], f.loc[m, "K"] = f.loc[m, "S_unsplit"], f.loc[m, "K_unsplit"]
        base_counts = {s: int(((s * f.r * f.K * f.Y) / (f.N - f.S) < BAR).sum()) for s in SHARES}
        alt = {"Nelson not under": {s: base_counts[s] for s in SHARES},
               "Nelson under": {s: base_counts[s] + 1 for s in SHARES}}
        alt_v = {k: h2_verdict(v) for k, v in alt.items()}
        out["H2"]["D5b_unsplit"] = dict(counts={k: {str(s): v[s] for s in SHARES} for k, v in alt.items()}, verdicts=alt_v,
                                        fragile=any(v != out["H2"]["verdict"] for v in alt_v.values()))
    sens = {}
    variants = {"DY2026 scaled rates": dict(rate=e.r_2026_scaled), "distribution-only rates": dict(rate=e.r_dist),
                "yield x 0.85": dict(rate=e.r, y=e.Y * 0.85),
                "strict residential classifier": dict(rate=e.r_strict, n=e.N_strict)}
    for name, kw in variants.items():
        rate = kw.pop("rate")
        sens[name] = {str(s): int((c_e(rate, s, **kw)[1] < BAR).sum()) for s in SHARES}
    out["S6"] = sens
    ar22 = (0.40 * e.r_2022 * e.K * e.Y).sum()
    ar25 = (0.40 * e.r * e.K * e.Y).sum()
    ar26 = (0.40 * e.r_2026_scaled * e.K * e.Y).sum()
    out["S7"] = dict(AR_DY2022=float(ar22), AR_DY2025=float(ar25), AR_DY2026_scaled=float(ar26),
                     ratio_2025_to_2022=float(ar25 / ar22))
    out["S9"] = {str(s): float(tab[f"AR_{s}"].sum() / e.S.sum()) for s in SHARES}

    # ---------------------------------------------------------------- S8 incidence by quintile
    a8 = a[a.edb.isin(e.edb)].merge(e[["edb", "N", "S"]], on="edb").merge(tab[["edb", "AR_0.4"]], on="edb")
    a8["paid"] = a8.households * a8["AR_0.4"] / a8.N
    a8["saved"] = a8.mid * a8["AR_0.4"] / a8.S
    inc = a8.groupby("quintile").agg(households=("households", "sum"), paid=("paid", "sum"), saved=("saved", "sum"))
    inc["net_per_household"] = (inc.paid - inc.saved) / inc.households
    inc.to_csv(TAB / "s8_incidence.csv")
    out["S8_net_per_household"] = inc.net_per_household.round(2).to_dict()

    (RUN / "results" / "summary.json").write_text(json.dumps(out, indent=1, default=float))
    figures(a, h1t, dec, tab, e)
    print(json.dumps(out, indent=1, default=float))


def figures(a, h1t, dec, tab, e):
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    # F1 raw rate and adjusted RR by decile
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    raw = a.groupby(a.decile.astype(int)).apply(lambda g: 100 * g.mid.sum() / g.households.sum(), include_groups=False)
    ax[0].bar(raw.index, raw.values, color="#3b6e8f", width=0.7)
    ax[0].set_xlabel("NZDep2023 decile (1 = least deprived)")
    ax[0].set_ylabel("Residential solar per 100 households")
    ax[0].set_xticks(range(1, 11))
    d = pd.concat([dec, pd.DataFrame([dict(decile=10, rr=1.0, lo=1.0, hi=1.0)])])
    ax[1].errorbar(d.decile, d.rr, yerr=[d.rr - d.lo, d.hi - d.rr], fmt="o", color="#3b6e8f", capsize=3)
    ax[1].axhline(1, color="grey", lw=0.8)
    ax[1].axhline(2, color="#b5523b", lw=0.8, ls="--")
    ax[1].set_xlabel("NZDep2023 decile (reference: 10)")
    ax[1].set_ylabel("Adjusted rate ratio (NB2, TA + urban-rural)")
    ax[1].set_xticks(range(1, 11))
    fig.tight_layout()
    fig.savefig(FIG / "f1_deprivation_gradient.png", dpi=150)
    plt.close(fig)
    caption("f1_deprivation_gradient", """Residential rooftop solar by area deprivation, harmonised SA2 units (EA files of
2026-12-04, midpoint treatment of suppressed street counts). Left: raw installations per 100 households by NZDep2023
decile. Right: adjusted rate ratio against decile 10 (most deprived) from the NB2 model with territorial-authority
fixed effects and urban-rural class, 95% TA-clustered Wald intervals. Dashed line: H1's 2.0 threshold.""")
    # F2 C_e by EDB at three shares
    tb = tab.sort_values("C_0.4")
    fig, ax = plt.subplots(figsize=(8, 7))
    yy = np.arange(len(tb))
    ax.hlines(yy, tb["C_0.25"], tb["C_0.6"], color="#9fb7c7", lw=3)
    ax.plot(tb["C_0.4"], yy, "o", color="#3b6e8f")
    ax.axvline(BAR, color="#b5523b", ls="--", lw=0.8)
    ax.set_yticks(yy)
    ax.set_yticklabels(tb.edb, fontsize=8)
    ax.set_xlabel("Avoided line-charge revenue per non-solar residential ICP ($ a year)")
    fig.tight_layout()
    fig.savefig(FIG / "f2_cost_shift_by_edb.png", dpi=150)
    plt.close(fig)
    caption("f2_cost_shift_by_edb", """Avoided network line-charge revenue from residential rooftop solar, spread over
non-solar residential connections (C_e), by electricity distribution business. Dot: self-consumption share 0.40; bar:
0.25 to 0.60. Rates are DY2025 residential variable line charges (distribution plus transmission); solar capacity from
the EA region file (2026-12-04); yield from PVGIS-ERA5. Dashed line: H2's $10 a year bar.""")


if __name__ == "__main__":
    main()
