"""G3 invariants for the ICU study (asserted; exits non-zero on any failure). Changes no result.

  python3 -I code/invariants.py   -> prints each check
"""
import collections
import csv
import hashlib
import math
import re
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
DATA = RUN / "data"


def main():
    plan = (RUN / "plan.md").read_text()
    sha = re.search(r"outlooks_final.csv` SHA-256 ([0-9a-f]{64})", plan).group(1)
    got = hashlib.sha256((DATA / "outlooks_final.csv").read_bytes()).hexdigest()
    assert got == sha, "frozen table changed since plan section 9"
    print("1. frozen table SHA matches plan section 9:", sha[:12])
    final = list(csv.DictReader(open(DATA / "outlooks_final.csv")))
    fk = {(r["issue"], r["group"]) for r in final}
    assert len(fk) == len(final), "duplicate (issue, group) in frozen table"
    for r in final:
        s = float(r["p_below"]) + float(r["p_normal"]) + float(r["p_above"])
        assert abs(s - 1) < 2e-6, (r["issue"], r["group"], s)  # stored to 6 decimals
    print(f"2. {len(final)} frozen rows, unique keys, probabilities sum to 1")
    for truth in ("gpcp", "cmap"):
        sr = list(csv.DictReader(open(DATA / f"scored_rows_{truth}.csv")))
        sk = [(r["issue"], r["group"]) for r in sr]
        assert len(sk) == len(set(sk)) and set(sk) == fk, f"{truth}: scored keys differ from frozen keys"
        for r in sr:
            for c in ("rps_icu", "rps_clim", "rps_enso"):
                v = float(r[c])
                assert not math.isnan(v) and 0 <= v <= 2, (truth, r["issue"], r["group"], c, v)
            assert r["cat"] in ("0", "1", "2")
        cats = collections.Counter(r["cat"] for r in sr)
        print(f"3. {truth}: scored keys == frozen keys ({len(sr)}), no NaN, RPS in [0, 2]; categories {dict(cats)}")
    # Terciles: in 1991-2020 each group x start month has 10/10/10 seasons per category (ties aside)
    for truth in ("gpcp", "cmap"):
        t = list(csv.DictReader(open(DATA / f"truth_{truth}.csv")))
        cols = list(t[0])
        by = collections.defaultdict(list)
        for r in t:
            y = int(r[cols[1]])
            if 1991 <= y <= 2020:
                by[(r[cols[0]], r[cols[2]])].append(float(r[cols[3]]))
        off = 0
        for k, v in by.items():
            v = sorted(v)
            assert len(v) == 30, (truth, k, len(v))
            lo, hi = (v[9] + v[10]) / 2, (v[19] + v[20]) / 2
            n = collections.Counter(0 if x <= lo else 2 if x >= hi else 1 for x in v)
            off += n[0] != 10 or n[2] != 10
        print(f"4. {truth}: {len(by)} group x start-month climatologies with 30 seasons in 1991-2020; "
              f"{off} without an exact 10/10/10 split (ties)")


if __name__ == "__main__":
    main()
