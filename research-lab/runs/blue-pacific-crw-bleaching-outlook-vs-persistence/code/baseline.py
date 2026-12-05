"""Persistence-plus-ENSO baseline (plan.md section 0): pseudo-issue panel, annual refit, prediction.

The panel has one row per (station, Sunday t0) with features 1-6 and the event in the pseudo-window. The primary
pseudo-window follows the CRW composite rule (D4): it starts at t0 + 8 days and ends on the last Sunday of the fourth
calendar month (98-126 days). Features 7-9 depend on the window start and on the training set, so they are added
when a model is fit or used.
"""
from datetime import date, timedelta

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

import crw_lib as L

def build_panel(stations, roni, thr=3, start_off=None, length=None, first=date(1985, 1, 1), last=None):
    """start_off=None: the CRW composite window rule (crw_lib.crw_window, D4). Otherwise a fixed window
    [t0 + start_off, t0 + start_off + length) (lead months, S5)."""
    rows, n_missing = [], 0
    for s in stations:
        st = stations[s]
        end = last or st.last
        for t0 in L.sundays(first, end):
            f = st.features(t0)
            r = L.roni_at(roni, t0)
            if f is None or r is None:
                n_missing += 1
                continue
            if start_off is None:
                start, stop = L.crw_window(t0)
            else:
                start = t0 + timedelta(start_off)
                stop = start + timedelta(length)
            e = st.event(start, stop, thr)
            if e is None:
                n_missing += 1
                continue
            rows.append(dict(station=s, t0=t0, start=start, stop=stop, f=f + [r], e=e))
    return rows


def _season_feats(start):
    a = 2 * np.pi * start.timetuple().tm_yday / 365.25
    return [np.sin(a), np.cos(a)]


def design(items, counts):
    X = []
    for r in items:
        br, _ = L.season_base_rate(counts, r["station"], r["start"].month)
        X.append(r["f"] + _season_feats(r["start"]) + [br])
    return np.array(X, float)


class Baseline:
    """Fit on panel rows of `fit_stations` whose pseudo-window ends on or before `cutoff` (plan: 1 January of the
    issue year). The base-rate table (feature 9) uses every station's training rows, so stations outside the fit
    (the Hawai'i stratum, S8) still get their own base rate."""

    def __init__(self, panel, cutoff, kind="logistic", fit_stations=None):
        train_all = [r for r in panel if r["stop"] <= cutoff]
        self.counts = L.season_counts(train_all)
        fs = set(fit_stations) if fit_stations is not None else None
        self.train = [r for r in train_all if fs is None or r["station"] in fs]
        X = design(self.train, self.counts)
        y = np.array([r["e"] for r in self.train])
        self.kind = kind
        if kind == "logistic":
            self.scaler = StandardScaler().fit(X)
            self.model = LogisticRegression(C=1.0, solver="lbfgs", max_iter=2000).fit(self.scaler.transform(X), y)
        elif kind == "hgb":
            from sklearn.ensemble import HistGradientBoostingClassifier
            self.scaler = None
            self.model = HistGradientBoostingClassifier(random_state=0).fit(X, y)
        else:
            raise ValueError(kind)
        self.n_train = len(y)
        self.train_rate = float(y.mean())

    def predict(self, items):
        """items: dicts with station, start, f (features 1-6)."""
        X = design(items, self.counts)
        if self.scaler is not None:
            X = self.scaler.transform(X)
        return self.model.predict_proba(X)[:, 1]

    def climatology(self, items):
        return np.array([L.season_base_rate(self.counts, r["station"], r["start"].month)[1] for r in items])
