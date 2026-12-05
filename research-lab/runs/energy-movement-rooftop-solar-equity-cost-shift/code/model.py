"""H1 model shared by synthetic_check.py and analyse.py (plan.md section 0, H1 model).

NB2 negative binomial: count ~ NZDep quintile (reference Q5) + TA fixed effects + urban-rural class,
offset log(households), TA-clustered Wald CI. Newton, then BFGS; Poisson QMLE fallback.
"""
import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import warnings  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import statsmodels.api as sm  # noqa: E402

warnings.filterwarnings("ignore")
Z = 1.959963984540054


def analysis_set(t):
    """SA2s with an NZDep decile and at least one household (plan.md); TA and urban-rural class present."""
    a = t[t.decile.notna() & (t.households >= 1) & t.ta.notna() & t.ur_class.notna()].copy()
    return a.reset_index(drop=True)


def design(a, factor="quintile", ref=5, extra=()):
    """Intercept + factor dummies (reference `ref`) + TA dummies + urban-rural dummies (+ extra numeric columns)."""
    cols = [pd.Series(1.0, index=a.index, name="const")]
    if factor is not None:
        lv = sorted(int(x) for x in a[factor].unique() if int(x) != ref)
        for v in lv:
            cols.append(pd.Series((a[factor] == v).astype(float), name=f"{factor}_{v}"))
    for c in extra:
        cols.append(a[c].astype(float).rename(c))
    ta = pd.get_dummies(a.ta, prefix="ta", drop_first=True, dtype=float)
    ur = pd.get_dummies(a.ur_class, prefix="ur", drop_first=True, dtype=float)
    return pd.concat(cols + [ta, ur], axis=1)


def fit(y, X, exposure, groups, poisson=False):
    """Returns (params, cluster covariance, method, converged, llf, aic)."""
    y = np.asarray(y, float)
    off = np.log(np.asarray(exposure, float))
    g = pd.factorize(np.asarray(groups))[0]
    if not poisson:
        for method in ("newton", "bfgs"):
            try:
                m = sm.NegativeBinomial(y, X, loglike_method="nb2", offset=off)
                r = m.fit(method=method, maxiter=200 if method == "newton" else 2000, disp=0,
                          cov_type="cluster", cov_kwds={"groups": g})
                if r.mle_retvals.get("converged", False) and np.all(np.isfinite(r.bse)):
                    return r.params, r.cov_params(), f"nb2-{method}", True, r.llf, r.aic
            except Exception:  # noqa: BLE001
                pass
    m = sm.GLM(y, X, family=sm.families.Poisson(), offset=off)
    r = m.fit(cov_type="cluster", cov_kwds={"groups": g}, maxiter=200)
    return r.params, r.cov_params(), "poisson-qmle", bool(r.converged), r.llf, r.aic


def rr(params, cov, name):
    b, se = float(params[name]), float(np.sqrt(cov.loc[name, name]))
    return dict(rr=float(np.exp(b)), lo=float(np.exp(b - Z * se)), hi=float(np.exp(b + Z * se)), beta=b, se=se)


def h1(a, y, poisson=False, factor="quintile", ref=5, extra=(), exposure="households"):
    X = design(a, factor, ref, extra)
    p, c, method, conv, llf, aic = fit(y, X, a[exposure], a.ta, poisson)
    return p, c, method, conv, llf, aic


def cluster_bootstrap(a, y, name="quintile_1", B=999, seed=0, poisson=False):
    """Percentile interval of exp(beta[name]) from resampling TAs with replacement (plan.md section 3)."""
    rng = np.random.default_rng(seed)
    tas = a.ta.unique()
    idx = {t: np.flatnonzero(a.ta.values == t) for t in tas}
    y = np.asarray(y, float)
    out = []
    for _ in range(B):
        pick = rng.choice(tas, size=len(tas), replace=True)
        rows, newta = [], []
        for k, t in enumerate(pick):
            rows.append(idx[t])
            newta.append(np.full(len(idx[t]), f"b{k}"))
        rows = np.concatenate(rows)
        b = a.iloc[rows].reset_index(drop=True).assign(ta=np.concatenate(newta))
        try:
            X = design(b)
            if name not in X:
                continue
            p, _, _, _, _, _ = fit(y[rows], X, b.households, b.ta, poisson)
            out.append(float(np.exp(p[name])))
        except Exception:  # noqa: BLE001
            continue
    out = np.array(out)
    return dict(lo=float(np.quantile(out, 0.025)), hi=float(np.quantile(out, 0.975)), n_ok=int(len(out)))
