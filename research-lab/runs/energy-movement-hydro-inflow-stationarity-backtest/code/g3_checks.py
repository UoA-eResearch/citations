"""G3 checks beyond the three traces. Standard library only, written apart from bt_lib.py / backtest.py.

  python3 -I code/g3_checks.py   -> results/g3_checks.txt

1. Mean flow of each lake series (whole record) against the mean flow printed in HMD Report 2's site table.
2. Daily flow range per lake (min, max, zero days).
3. Invariants on backtest_origins.csv: member counts = Y - 1932; E1 counts = 40; the last member window ends before
   the origin; no NaN in losses.
4. Full recomputation of the primary R (NZ, h = 364, tau 0.10) and H3's R (tau 0.04) over all 2,548 origins:
   own window sums, own Theil-Sen (nested loops), own type-7 quantile.
5. Recomputation of H2's delta from daily SI energy.
"""
import csv
import json
import math
from datetime import date, timedelta
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
FLOWS = RUN / "data" / "raw" / "2_Flows_20251231"
REPORT2_MEAN = {"TPO": 125.99, "WKA": 17.78, "TEK": 83.95, "PKI": 127.02, "OHU": 80.20, "HWE": 64.70,
                "WAN": 198.83, "TAU": 285.21, "MAN": 122.69}
PREFIX = {"TPO": "NI_TPO_", "WKA": "NI_WKA_", "TEK": "SI_TEK_", "PKI": "SI_PKI_", "OHU": "SI_OHU_",
          "HWE": "SI_HWE_", "WAN": "SI_WAN_", "TAU": "SI_TAU_", "MAN": "SI_MAN_"}
out = []

# 1-2
out.append("1-2. Mean flow (m3/s) against HMD Report 2, and daily range")
for k, p in PREFIX.items():
    f = next(FLOWS.glob(p + "*.csv"))
    v = [float(r["Flow (m³/s)"]) for r in csv.DictReader(open(f, newline="", encoding="utf-8-sig"))]
    m = sum(v) / len(v)
    out.append(f"  {k}: mean {m:.2f} vs Report 2 {REPORT2_MEAN[k]:.2f} (diff {100 * (m / REPORT2_MEAN[k] - 1):+.1f}%); "
               f"min {min(v):.2f} max {max(v):.1f}; zero days {sum(1 for x in v if x == 0)}; n {len(v)}")

# 3
bto = list(csv.DictReader(open(RUN / "results/tables/backtest_origins.csv")))
bad = []
for r in bto:
    if r["dropped"]:
        continue
    Y, m, d, h = int(r["Y"]), int(r["m"]), int(r["d"]), int(r["h"])
    if int(r["n0"]) != Y - 1932 or int(r["n1"]) != 40:
        bad.append(("count", r["region"], h, Y, m, d))
    if date(Y - 1, m, d) + timedelta(h - 1) >= date(Y, m, d):
        bad.append(("window", r["region"], h, Y, m, d))
    if any(math.isnan(float(r[c])) for c in r if c.startswith("L_") or c.startswith("crps_")):
        bad.append(("nan", r["region"], h, Y, m, d))
out.append(f"3. Invariants over {len(bto)} origin records: {len(bad)} violations {bad[:5]}")

# 4
rows = list(csv.DictReader(open(RUN / "data" / "energy_daily.csv", newline="")))
d0 = date.fromisoformat(rows[0]["date"])
cum = [0.0]
for r in rows:
    cum.append(cum[-1] + float(r["NZ"]))


def wsum(day, h=364):
    i = (day - d0).days
    return cum[i + h] - cum[i]


def q7(xs, tau):
    s = sorted(xs)
    pos = (len(s) - 1) * tau
    lo = int(pos)
    return s[lo] + (pos - lo) * (s[min(lo + 1, len(s) - 1)] - s[lo])


def ts(ys, vs):
    sl = sorted((vs[j] - vs[i]) / (ys[j] - ys[i]) for i in range(len(ys)) for j in range(i + 1, len(ys)))
    n = len(sl)
    return sl[n // 2] if n % 2 else 0.5 * (sl[n // 2 - 1] + sl[n // 2])


def pin(q, x, tau):
    return max(tau * (x - q), (tau - 1) * (x - q))


ref = date(2025, 1, 1)
mds = [((ref + timedelta(7 * k)).month, (ref + timedelta(7 * k)).day) for k in range(52)]
tot = {0.1: [0.0, 0.0], 0.04: [0.0, 0.0]}
for Y in range(1976, 2025):
    for (m, d) in mds:
        ys = list(range(1932, Y))
        vs = [wsum(date(y, m, d)) for y in ys]
        x = wsum(date(Y, m, d))
        b = ts(ys, vs)
        e2 = [v + b * (Y - y) for y, v in zip(ys, vs)]
        for tau in tot:
            tot[tau][0] += pin(q7(vs, tau), x, tau)
            tot[tau][1] += pin(q7(e2, tau), x, tau)
res = json.load(open(RUN / "results/tables/backtest_results.json"))
for tau, key in ((0.1, "H1_NZ_h364_tau0.10_E2_vs_E0"), (0.04, "H3_NZ_h364_tau0.04_E2_vs_E0")):
    r_own = 1 - tot[tau][1] / tot[tau][0]
    out.append(f"4. R at tau {tau}: recomputed {r_own:.6f} vs backtest {res[key]['R']:.6f} -> "
               f"{'MATCH' if abs(r_own - res[key]['R']) < 1e-9 else 'MISMATCH'}")

# 5
si = {}
for r in rows:
    dd = date.fromisoformat(r["date"])
    if 1932 <= dd.year <= 2025:
        a = si.setdefault(dd.year, [0.0, 0.0])
        a[0] += float(r["SI"])
        if 5 <= dd.month <= 9:
            a[1] += float(r["SI"])
share = {y: 100 * a[1] / a[0] for y, a in si.items()}
early = [share[y] for y in range(1932, 1977)]
late = [share[y] for y in range(1981, 2026)]
delta = sum(late) / len(late) - sum(early) / len(early)
h2 = res["H2_SI_winter_share_diff"]["delta_points"]
out.append(f"5. H2 delta: recomputed {delta:.6f} vs backtest {h2:.6f} -> {'MATCH' if abs(delta - h2) < 1e-9 else 'MISMATCH'}; "
           f"years {len(early)} + {len(late)}; share range {min(share.values()):.1f}-{max(share.values()):.1f}%")
(RUN / "results" / "g3_checks.txt").write_text("\n".join(out) + "\n")
print("\n".join(out))
