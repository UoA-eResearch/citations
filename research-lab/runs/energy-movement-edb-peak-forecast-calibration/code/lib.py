"""Shared helpers for the EDB peak-forecast calibration (plan.md). Used by build_pairs.py, analyse.py and
synthetic_checks.py."""
import re
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
DATA, TAB, RAW = RUN / "data", RUN / "results" / "tables", RUN / "data" / "raw"
PARQUET = RAW / "EDB_ID_Full.parquet"
SEED, B = 20261205, 2000
LN3 = float(np.log(3.0))
H1_THR, H2_THR, H3_THR = float(np.log(1.05)), float(np.log(1.08)), 0.05

_ABBR = {"st": "street", "rd": "road", "ave": "avenue", "mt": "mount", "nth": "north", "sth": "south"}
_DROP = {"zone", "substation", "sub", "zs"}


def norm_name(s):
    """plan.md section 0: lower-case, strip punctuation and generic words, expand abbreviations, collapse spaces."""
    s = re.sub(r"[^\w\s]", " ", (s or "").lower())
    toks = [_ABBR.get(t, t) for t in s.split() if t not in _DROP]
    return " ".join(toks)


def cluster_boot_median(groups, b=B, seed=SEED):
    """groups: dict cluster -> np.array of values. Pooled median of resampled clusters (with replacement)."""
    rng = np.random.default_rng(seed)
    keys = list(groups)
    arrs = [np.asarray(groups[k], dtype=float) for k in keys]
    out = np.empty(b)
    for i in range(b):
        pick = rng.integers(0, len(keys), len(keys))
        out[i] = np.median(np.concatenate([arrs[j] for j in pick]))
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))


def cluster_boot_diff(groups_a, groups_b, b=B, seed=SEED):
    """Difference of pooled medians (a - b); clusters (EDBs) resampled jointly, both medians recomputed each time."""
    rng = np.random.default_rng(seed)
    keys = sorted(set(groups_a) | set(groups_b))
    out = []
    for _ in range(b):
        pick = [keys[j] for j in rng.integers(0, len(keys), len(keys))]
        a = [groups_a[k] for k in pick if k in groups_a and len(groups_a[k])]
        c = [groups_b[k] for k in pick if k in groups_b and len(groups_b[k])]
        if not a or not c:
            continue
        out.append(np.median(np.concatenate(a)) - np.median(np.concatenate(c)))
    out = np.array(out)
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5)), int(len(out))


def verdict_ge(point, lo, hi, thr, need_lo_gt=0.0):
    """Supported if point >= thr and lo > need_lo_gt; Refuted if hi < thr; else Inconclusive (plan.md section 1)."""
    if point >= thr and lo > need_lo_gt:
        return "Supported"
    if hi < thr:
        return "Refuted"
    return "Inconclusive"
