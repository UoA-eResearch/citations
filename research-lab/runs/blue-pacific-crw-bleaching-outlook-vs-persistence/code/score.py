"""Score one sample (plan.md sections 0-2).

  venv/bin/python -I code/score.py pilot|secondary|primary|prospective [--reps N]

Writes results/tables/<sample>/pairs.csv (one row per issue x station, Hawai'i included and flagged),
results/tables/<sample>/summary.json, and merges G2 counts into results/tables/coverage.json.
The block length comes from results/tables/synthetic_check.json (plan section 3); the pilot uses 13 if it is absent.
"""
import csv
import hashlib
import json
import sys
from datetime import date, datetime, timedelta

import numpy as np
from sklearn.metrics import roc_auc_score

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
import crw_lib as L
from baseline import Baseline, build_panel

sys.path.insert(0, str(L.RUN.parents[1] / "tools"))
from coverage import Coverage  # noqa: E402

SAMPLES = {"pilot": ("20110101", "20111231", False), "secondary": ("20110101", "20190421", False),
           "primary": ("20190428", "20991231", True), "prospective": ("20261206", "20270228", True)}
SEED = 20261206
K_WIDEN = {"k": 1.0}          # set in main() from results/tables/synthetic_widen.json (D3, S13)
WEEK_LAYERS = [f"CRW_BAA_Week_{k:02d}" for k in range(2, 18)]       # composite weeks 1-16
LEADS = {m: WEEK_LAYERS[4 * (m - 1):4 * m] for m in (1, 2, 3, 4)}


def ymd(s):
    return datetime.strptime(s[:8], "%Y%m%d").date()


def main(sample, reps):
    lo, hi, as_issued_rule = SAMPLES[sample]
    out_dir = L.RUN / "results" / "tables" / sample
    out_dir.mkdir(parents=True, exist_ok=True)
    cov_path = L.RUN / "results" / "tables" / ("coverage.json" if sample == "primary" else f"coverage_{sample}.json")

    stations = {s: L.Station(s) for s in L.STUDY + L.HAWAII}
    cutoff = min(stations[s].last for s in L.STUDY)
    roni = L.load_roni()
    polys = L.station_polygons()
    cov_st = Coverage("stations", cov_path)
    for s in L.STUDY + L.HAWAII:
        cov_st.attempt(s)
        cov_st.ok(s)
    cov_st.save()

    # ------------------------------------------------------------------ issues
    issues = {ic: f for ic, f in L.issue_files("outlook/*/*.nc").items() if lo <= ic <= hi}
    cov_is = Coverage("issues", cov_path)
    rows = []
    cell_cache = {}
    issue_meta = []
    for ic in sorted(issues):
        cov_is.attempt(ic)
        files = issues[ic]
        if sorted(files) != L.LEVELS:
            cov_is.drop(ic, "not all ten percentile files")
            continue
        d = L.read_issue(files, layers=("CRW_BAA_FourMonth",) + tuple(WEEK_LAYERS))
        t0 = ymd(ic)
        lag = (ymd(d["date_issued"]) - t0).days
        start, stop = d["start"], d["stop"]
        issue_meta.append(dict(ic=ic, date_issued=d["date_issued"], lag_days=lag, start=str(start), stop=str(stop),
                               start_minus_ic=(start - t0).days, length=(stop - start).days,
                               monotonicity_violations=d["monotonicity_violations"], source=d["source"][:80],
                               product_version=d["product_version"],
                               week02=d["week_windows"]["CRW_BAA_Week_02"],
                               week17=d["week_windows"]["CRW_BAA_Week_17"]))
        if (start, stop) != L.crw_window(t0):
            cov_is.drop(ic, "composite window differs from the D4 rule")
            continue
        if as_issued_rule and lag > 14:
            cov_is.drop(ic, "date_issued more than 14 days after IC")
            continue
        if stop - timedelta(1) > cutoff:
            cov_is.drop(ic, "window ends after station-data cutoff")
            continue
        key = hashlib.sha1(d["valid"].tobytes() + d["lat"].tobytes() + d["lon"].tobytes()).hexdigest()
        if key not in cell_cache:
            cell_cache[key] = {s: L.station_cells(polys[s], d["lat"], d["lon"], d["valid"]) for s in stations}
        cells = cell_cache[key]
        four = d["levels"]["CRW_BAA_FourMonth"]
        pg3, pg4 = L.cell_prob(four, 3), L.cell_prob(four, 4)
        lead_grid = {m: np.max([L.cell_prob(d["levels"][ly], 3) for ly in LEADS[m]], axis=0) for m in LEADS}
        for s in stations:
            c, fb, cc = cells[s]
            st = stations[s]
            r = dict(ic=ic, station=s, hawaii=int(s in L.HAWAII), t0=t0, start=start, stop=stop, year=t0.year,
                     n_cells=len(c), fallback=int(fb),
                     p_o=L.station_prob(pg3, c), p_o_max=L.station_prob(pg3, c, "max"),
                     p_o_cent=float(pg3[cc]), p_o_nb3=L.nbhd_max(pg3, cc), p_o2=L.station_prob(pg4, c),
                     e=st.event(start, stop, 3), e2=st.event(start, stop, 4),
                     f=st.features(t0), roni=L.roni_at(roni, t0))
            for m in LEADS:
                r[f"p_o_l{m}"] = L.station_prob(lead_grid[m], c)
                r[f"e_l{m}"] = st.event(start + timedelta(28 * (m - 1)), start + timedelta(28 * m), 3)
            rows.append(r)
        cov_is.ok(ic)
    cov_is.save()
    (out_dir / "issues.json").write_text(json.dumps(issue_meta, indent=1))

    # ------------------------------------------------------------------ pairs with complete inputs
    cov_pr = Coverage("pairs", cov_path)
    keep = []
    for r in rows:
        u = f"{r['ic']}:{r['station']}"
        cov_pr.attempt(u)
        if r["e"] is None:
            cov_pr.drop(u, "missing station day in window")
        elif r["f"] is None or r["roni"] is None:
            cov_pr.drop(u, "baseline feature missing at issue")
        else:
            r["f"] = r["f"] + [r["roni"]]
            keep.append(r)
            cov_pr.ok(u)
    cov_pr.save()
    if not keep:
        raise SystemExit("no scoreable pairs")

    # ------------------------------------------------------------------ baselines (annual refit)
    panels = {"e": build_panel(stations, roni, 3), "e2": build_panel(stations, roni, 4)}
    for m in LEADS:
        panels[f"e_l{m}"] = build_panel(stations, roni, 3, start_off=8 + 28 * (m - 1), length=28)
    years = sorted({r["year"] for r in keep})
    fits = []
    for y in years:
        cut = date(y, 1, 1)
        items = [r for r in keep if r["year"] == y]
        for target, pname in (("e", "p_b"), ("e2", "p_b2")):
            mdl = Baseline(panels[target], cut, fit_stations=L.STUDY)
            pb, pc = mdl.predict(items), mdl.climatology(items) if target == "e" else None
            for r, v in zip(items, pb):
                r[pname] = float(v)
            if target == "e":
                for r, v in zip(items, pc):
                    r["p_c"] = float(v)
                hgb = Baseline(panels[target], cut, kind="hgb", fit_stations=L.STUDY)
                for r, v in zip(items, hgb.predict(items)):
                    r["p_hgb"] = float(v)
            fits.append(dict(year=y, target=target, n_train=mdl.n_train, train_rate=mdl.train_rate))
        for m in LEADS:
            mdl = Baseline(panels[f"e_l{m}"], cut, fit_stations=L.STUDY)
            lead_items = [dict(r, start=r["start"] + timedelta(28 * (m - 1))) for r in items]
            for r, v in zip(items, mdl.predict(lead_items)):
                r[f"p_b_l{m}"] = float(v)

    # ------------------------------------------------------------------ write pairs
    cols = ["ic", "station", "hawaii", "year", "start", "stop", "n_cells", "fallback", "roni", "e", "e2",
            "p_o", "p_b", "p_c", "p_hgb", "p_o2", "p_b2", "p_o_max", "p_o_cent", "p_o_nb3"] + \
           [f"{k}_l{m}" for m in LEADS for k in ("e", "p_o", "p_b")]
    with open(out_dir / "pairs.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for r in keep:
            w.writerow([r[c] if not isinstance(r[c], float) else f"{r[c]:.6f}" for c in cols])

    # ------------------------------------------------------------------ scores
    syn = L.RUN / "results" / "tables" / "synthetic_check.json"
    block = json.loads(syn.read_text())["chosen_block"] if syn.exists() else 13
    wid = L.RUN / "results" / "tables" / "synthetic_widen.json"
    K_WIDEN["k"] = json.loads(wid.read_text())["k_95"] if wid.exists() else 1.0
    summ = dict(sample=sample, station_cutoff=str(cutoff), block=block, reps=reps, k_widen=K_WIDEN["k"], fits=fits)
    study = [r for r in keep if not r["hawaii"]]
    summ["primary_set"] = score_set(study, "p_o", "p_b", "e", block, reps)
    summ["S1_outlook_vs_climatology"] = score_set(study, "p_o", "p_c", "e", block, reps)
    summ["S1_baseline_vs_climatology"] = score_set(study, "p_b", "p_c", "e", block, reps)
    summ["S2_alert_level_2"] = score_set(study, "p_o2", "p_b2", "e2", block, reps)
    summ["S3_auc"] = auc_set(study, "p_o", "p_b", "e", block, min(reps, 1999))
    summ["S4_murphy"] = {k: murphy(study, k, "e") for k in ("p_o", "p_b", "p_c")}
    summ["S5_by_lead"] = {m: score_set(study, f"p_o_l{m}", f"p_b_l{m}", f"e_l{m}", block, reps,
                                       drop_missing=True) for m in LEADS}
    summ["S6_enso"] = {}
    for name, cond in (("el_nino", lambda v: v >= 0.5), ("la_nina", lambda v: v <= -0.5),
                       ("neutral", lambda v: -0.5 < v < 0.5)):
        sub = [r for r in study if cond(r["roni"])]
        summ["S6_enso"][name] = score_set(sub, "p_o", "p_b", "e", block, reps) if sub else None
    sub = [r for r in study if date(2023, 1, 1) <= r["t0"] <= date(2025, 6, 30)]
    summ["S7_global_event_2023_25"] = score_set(sub, "p_o", "p_b", "e", block, reps) if sub else None
    haw = [r for r in keep if r["hawaii"]]
    summ["S8_hawaii"] = score_set(haw, "p_o", "p_b", "e", block, reps) if haw else None
    summ["S10_cells"] = {k: score_set(study, k, "p_b", "e", block, reps) for k in ("p_o_max", "p_o_cent", "p_o_nb3")}
    summ["S11_hgb_baseline"] = score_set(study, "p_o", "p_hgb", "e", block, reps)
    summ["S12_two_way"] = two_way(study, "p_o", "p_b", "e", block, reps)
    summ["by_station"] = {s: station_row(study, s) for s in L.STUDY}
    (out_dir / "summary.json").write_text(json.dumps(summ, indent=1, default=str))
    ps = summ["primary_set"]
    print(f"{sample}: pairs {ps['n_pairs']} issues {ps['n_issues']} event rate {ps['event_rate']:.3f} "
          f"BSS {ps['bss']:.4f} [{ps['lo']:.4f}, {ps['hi']:.4f}] widened [{ps['lo_w']:.4f}, {ps['hi_w']:.4f}] "
          f"block {block}", flush=True)


def _by_issue(rows, pa, pb, e):
    ics = sorted({r["ic"] for r in rows})
    ix = {ic: k for k, ic in enumerate(ics)}
    sa, sb = np.zeros(len(ics)), np.zeros(len(ics))
    for r in rows:
        sa[ix[r["ic"]]] += (r[pa] - r[e]) ** 2
        sb[ix[r["ic"]]] += (r[pb] - r[e]) ** 2
    return sa, sb


def score_set(rows, pa, pb, e, block, reps, drop_missing=False):
    if drop_missing:
        rows = [r for r in rows if r[e] is not None]
    sa, sb = _by_issue(rows, pa, pb, e)
    bss, lo, hi, bb = L.bss_ci(sa, sb, block, reps=reps, seed=SEED)
    y = np.array([r[e] for r in rows], float)
    k = K_WIDEN["k"]
    return dict(n_pairs=len(rows), n_issues=len(sa), event_rate=float(y.mean()), bs_a=float(sa.sum() / len(rows)),
                bs_b=float(sb.sum() / len(rows)), bss=bss, lo=lo, hi=hi,
                lo_w=bss - k * (bss - lo), hi_w=bss + k * (hi - bss),
                share_ge_005=float((bb >= 0.05).mean()), share_le_0=float((bb <= 0).mean()))


def auc_set(rows, pa, pb, e, block, reps):
    ics = sorted({r["ic"] for r in rows})
    by = {ic: [] for ic in ics}
    for r in rows:
        by[r["ic"]].append(r)
    y = np.array([r[e] for r in rows], float)
    a, b = roc_auc_score(y, [r[pa] for r in rows]), roc_auc_score(y, [r[pb] for r in rows])
    idx = L.bootstrap_index(len(ics), block, reps, SEED)
    diffs = []
    for row in idx:
        sel = [r for k in row for r in by[ics[k]]]
        yy = np.array([r[e] for r in sel], float)
        if yy.min() == yy.max():
            continue
        diffs.append(roc_auc_score(yy, [r[pa] for r in sel]) - roc_auc_score(yy, [r[pb] for r in sel]))
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    return dict(auc_a=float(a), auc_b=float(b), diff=float(a - b), lo=float(lo), hi=float(hi), reps_used=len(diffs))


def murphy(rows, p, e, nbins=11):
    """Brier = reliability - resolution + uncertainty, with 11 bins centred on 0, 0.1, ..., 1."""
    pr = np.array([r[p] for r in rows])
    y = np.array([r[e] for r in rows], float)
    k = np.clip(np.rint(pr * 10).astype(int), 0, nbins - 1)
    ybar = y.mean()
    rel = res = 0.0
    table = []
    for b in range(nbins):
        m = k == b
        if not m.any():
            continue
        pb, ob = pr[m].mean(), y[m].mean()
        rel += m.sum() * (pb - ob) ** 2
        res += m.sum() * (ob - ybar) ** 2
        table.append(dict(bin=b / 10, n=int(m.sum()), mean_p=float(pb), obs=float(ob)))
    n = len(y)
    return dict(reliability=rel / n, resolution=res / n, uncertainty=float(ybar * (1 - ybar)),
                brier=float(((pr - y) ** 2).mean()), bins=table)


def two_way(rows, pa, pb, e, block, reps):
    ics = sorted({r["ic"] for r in rows})
    sts = sorted({r["station"] for r in rows})
    ii, si = {ic: k for k, ic in enumerate(ics)}, {s: k for k, s in enumerate(sts)}
    A, B = np.zeros((len(ics), len(sts))), np.zeros((len(ics), len(sts)))
    for r in rows:
        A[ii[r["ic"]], si[r["station"]]] += (r[pa] - r[e]) ** 2
        B[ii[r["ic"]], si[r["station"]]] += (r[pb] - r[e]) ** 2
    idx = L.bootstrap_index(len(ics), block, reps, SEED)
    rng = np.random.default_rng(SEED + 7)
    out = np.empty(reps)
    for k in range(reps):
        cs = rng.integers(0, len(sts), len(sts))
        a = A[idx[k]][:, cs].sum()
        b = B[idx[k]][:, cs].sum()
        out[k] = 1 - a / b
    lo, hi = np.percentile(out, [2.5, 97.5])
    return dict(bss=float(1 - A.sum() / B.sum()), lo=float(lo), hi=float(hi))


def station_row(rows, s):
    sub = [r for r in rows if r["station"] == s]
    if not sub:
        return None
    y = np.array([r["e"] for r in sub], float)
    po, pb = np.array([r["p_o"] for r in sub]), np.array([r["p_b"] for r in sub])
    bsb = float(((pb - y) ** 2).mean())
    return dict(n=len(sub), events=int(y.sum()), bs_o=float(((po - y) ** 2).mean()), bs_b=bsb,
                bss=float(1 - ((po - y) ** 2).mean() / bsb) if bsb > 0 else None, n_cells=sub[0]["n_cells"])


if __name__ == "__main__":
    reps = int(sys.argv[sys.argv.index("--reps") + 1]) if "--reps" in sys.argv else 9999
    main(sys.argv[1], reps)
