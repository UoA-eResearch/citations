"""G3 hand traces (plan.md section 5), written apart from bt_lib.py. Standard library only.

  python3 -I code/g3_traces.py   -> results/g3_traces.txt

For three origins (seed 20261205; NZ, h = 364): raw daily flow of one lake on the origin day -> its energy; member
window sums recomputed by direct summation; E0 and E2 quantiles (own Theil-Sen with nested loops, own type-7
quantile); pinball losses at tau = 0.10; compared with results/tables/backtest_origins.csv.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
H, TAU = 364, 0.10
rows = list(csv.DictReader(open(RUN / "data" / "energy_daily.csv", newline="")))
nz = {date.fromisoformat(r["date"]): float(r["NZ"]) for r in rows}
se = {r["lake"]: float(r["gwh_per_mm3"]) for r in csv.DictReader(open(RUN / "results/tables/specific_energy.csv"))}
bto = [r for r in csv.DictReader(open(RUN / "results/tables/backtest_origins.csv"))
       if r["region"] == "NZ" and r["h"] == "364" and not r["dropped"]]
raw_pki = {}
for r in csv.DictReader(open(next((RUN / "data/raw/2_Flows_20251231").glob("SI_PKI_*.csv")), newline="",
                              encoding="utf-8-sig")):
    raw_pki[date.fromisoformat(r["Date"])] = float(r["Flow (m³/s)"])
pki_energy = {date.fromisoformat(r["date"]): float(r["PKI"]) for r in rows}


def wsum(d0):
    return sum(nz[d0 + timedelta(i)] for i in range(H))


def q7(xs, tau):
    s = sorted(xs)
    pos = (len(s) - 1) * tau
    lo = int(pos)
    return s[lo] + (pos - lo) * (s[min(lo + 1, len(s) - 1)] - s[lo])


def ts(ys, vs):
    sl = []
    for i in range(len(ys)):
        for j in range(i + 1, len(ys)):
            sl.append((vs[j] - vs[i]) / (ys[j] - ys[i]))
    sl.sort()
    n = len(sl)
    return sl[n // 2] if n % 2 else 0.5 * (sl[n // 2 - 1] + sl[n // 2])


def pin(q, x, tau):
    u = x - q
    return max(tau * u, (tau - 1) * u)


out = []
for r in random.Random(20261205).sample(bto, 3):
    Y, m, d = int(r["Y"]), int(r["m"]), int(r["d"])
    o = date(Y, m, d)
    e_pki = raw_pki[o] * 0.0864 * se["PKI"]
    ys = list(range(1932, Y))
    vs = [wsum(date(y, m, d)) for y in ys]
    x = wsum(o)
    b = ts(ys, vs)
    q0, q2 = q7(vs, TAU), q7([v + b * (Y - y) for y, v in zip(ys, vs)], TAU)
    l0, l2 = pin(q0, x, TAU), pin(q2, x, TAU)
    chk = [abs(q0 - float(r["q_E0_0.1"])), abs(q2 - float(r["q_E2_0.1"])), abs(l0 - float(r["L_E0_0.1"])),
           abs(l2 - float(r["L_E2_0.1"])), abs(x - float(r["x"])), abs(e_pki - pki_energy[o])]
    ok = all(c < 1e-6 * max(1.0, abs(x)) for c in chk)
    out.append(f"origin {o}: Pukaki raw flow {raw_pki[o]:.3f} m3/s x 0.0864 x {se['PKI']:.6f} = {e_pki:.4f} GWh "
               f"(series {pki_energy[o]:.4f}); members {len(vs)} ({ys[0]}-{ys[-1]}); outcome x = {x:.1f} GWh; "
               f"slope {b:.3f} GWh/yr; q0.10 E0 {q0:.1f} E2 {q2:.1f}; loss E0 {l0:.2f} E2 {l2:.2f} -> "
               f"{'MATCH' if ok else 'MISMATCH ' + str(chk)}")
(RUN / "results" / "g3_traces.txt").write_text("\n".join(out) + "\n")
print("\n".join(out))
