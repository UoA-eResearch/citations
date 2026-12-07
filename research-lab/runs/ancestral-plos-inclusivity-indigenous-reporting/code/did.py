"""Shared estimators for the difference-in-differences (plan section 4): OLS with fixed effects, CR1 cluster-robust
standard errors, t reference on G - 1 df, and a wild cluster bootstrap-t (Webb six-point weights)."""
import numpy as np
from scipy import stats

WEBB = np.array([-np.sqrt(1.5), -1.0, -np.sqrt(0.5), np.sqrt(0.5), 1.0, np.sqrt(1.5)])


def design(rows, fe, treat_key="treat", extra=None):
    """rows: list of dicts. fe: list of column names for fixed effects (first level of each dropped).
    Returns X (n x k) with the treatment column(s) first, and column names."""
    cols, names = [], []
    tk = [treat_key] if isinstance(treat_key, str) else list(treat_key)
    for t in tk:
        cols.append(np.array([float(r[t]) for r in rows])); names.append(t)
    cols.append(np.ones(len(rows))); names.append("const")
    for f in fe:
        levels = sorted({str(r[f]) for r in rows})
        for lv in levels[1:]:
            cols.append(np.array([1.0 if str(r[f]) == lv else 0.0 for r in rows])); names.append(f"{f}={lv}")
    X = np.column_stack(cols)
    # drop columns that are all zero or collinear (e.g. a level absent after filtering)
    keep, Q = [], None
    for j in range(X.shape[1]):
        cand = X[:, keep + [j]]
        if np.linalg.matrix_rank(cand) == len(keep) + 1:
            keep.append(j)
    return X[:, keep], [names[j] for j in keep]


def ols(X, y):
    XtX_inv = np.linalg.pinv(X.T @ X)
    b = XtX_inv @ X.T @ y
    return b, XtX_inv, y - X @ b


def cr1(X, u, XtX_inv, clusters):
    n, k = X.shape
    G = len(set(clusters))
    meat = np.zeros((k, k))
    cl = np.asarray(clusters)
    for g in np.unique(cl):
        s = X[cl == g].T @ u[cl == g]
        meat += np.outer(s, s)
    V = XtX_inv @ meat @ XtX_inv * (G / (G - 1)) * ((n - 1) / (n - k))
    return V, G


def fit(X, y, clusters, j=0, levels=(0.90, 0.95)):
    b, XtX_inv, u = ols(X, y)
    V, G = cr1(X, u, XtX_inv, clusters)
    se = float(np.sqrt(V[j, j]))
    out = {"beta": float(b[j]), "se": se, "clusters": int(G), "n": int(len(y))}
    for lv in levels:
        t = stats.t.ppf(0.5 + lv / 2, G - 1)
        out[f"ci{int(lv * 100)}"] = [float(b[j] - t * se), float(b[j] + t * se)]
    return out


def hc1(X, y, j=0):
    b, XtX_inv, u = ols(X, y)
    n, k = X.shape
    meat = (X * u[:, None]).T @ (X * u[:, None])
    V = XtX_inv @ meat @ XtX_inv * n / (n - k)
    se = float(np.sqrt(V[j, j]))
    z95, z90 = stats.norm.ppf(0.975), stats.norm.ppf(0.95)
    return {"beta": float(b[j]), "se": se, "ci90": [float(b[j] - z90 * se), float(b[j] + z90 * se)],
            "ci95": [float(b[j] - z95 * se), float(b[j] + z95 * se)]}


def wild_cluster(X, y, clusters, j=0, B=9999, seed=20261207, levels=(0.90, 0.95)):
    """Unrestricted wild cluster bootstrap-t, Webb weights, CR1 by the given clusters; percentile-t CIs."""
    rng = np.random.default_rng(seed)
    b, XtX_inv, u = ols(X, y)
    V, G = cr1(X, u, XtX_inv, clusters)
    se = float(np.sqrt(V[j, j]))
    cl = np.asarray(clusters)
    ug = np.unique(cl)
    idx = {g: np.flatnonzero(cl == g) for g in ug}
    yhat = X @ b
    ts = np.empty(B)
    for i in range(B):
        w = rng.choice(WEBB, size=len(ug))
        ystar = yhat.copy()
        for g, wg in zip(ug, w):
            ystar[idx[g]] += wg * u[idx[g]]
        bs, _, us = ols(X, ystar)
        Vs, _ = cr1(X, us, XtX_inv, clusters)
        ts[i] = (bs[j] - b[j]) / np.sqrt(Vs[j, j])
    out = {"beta": float(b[j]), "se": se, "clusters": int(G), "B": B}
    for lv in levels:
        lo_q, hi_q = np.quantile(ts, [0.5 - lv / 2, 0.5 + lv / 2])
        out[f"ci{int(lv * 100)}"] = [float(b[j] - hi_q * se), float(b[j] - lo_q * se)]
    return out


def verdict_h1(ci90, ci95, margin=0.05):
    if ci90[0] > -margin and ci90[1] < margin:
        return "Supported"
    if ci95[0] > margin or ci95[1] < -margin:
        return "Refuted"
    return "Inconclusive"


def wilson(k, n, z=1.959964):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [float(c - h), float(c + h)]
