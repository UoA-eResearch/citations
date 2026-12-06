"""Unit tests for the detector on constructed series (plan section 2.3). python3 -I code/test_detect.py"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import detect as D  # noqa: E402

N = 20 * D.DAY
AT = 12 * D.DAY + 30   # well after the 7-day baseline


def base(gtr=True, ping=10.0):
    a = {"bgp": np.full(N, 10.0), "ping-slash24": np.full(N, ping)}
    a["gtr"] = np.full(N, 1000.0) if gtr else np.full(N, np.nan)
    return a


def drop(a, sigs, start, slots, val=0.0):
    for s in sigs:
        a[s][start:start + slots] = val
    return a


def ev(a):
    return D.detect(a, t0=0)


def test():
    r = {}
    e = ev(drop(base(), D.SIGNALS, AT, 18))
    r["3 h drop, all signals -> 1 event of 18 slots"] = len(e) == 1 and e[0]["slots"] == 18
    r["90 min drop -> none"] = len(ev(drop(base(), D.SIGNALS, AT, 9))) == 0
    a = drop(drop(base(), D.SIGNALS, AT, 9), D.SIGNALS, AT + 12, 9)
    e = ev(a)
    r["two 1.5 h drops 30 min apart -> merged, 21 slots"] = len(e) == 1 and e[0]["slots"] == 21
    a = drop(drop(base(), D.SIGNALS, AT, 9), D.SIGNALS, AT + 15, 9)
    r["two 1.5 h drops 60 min apart -> not merged, none kept"] = len(ev(a)) == 0
    r["one signal only -> none"] = len(ev(drop(base(), ["bgp"], AT, 30))) == 0
    r["null gap in all signals -> none"] = len(ev(drop(base(), D.SIGNALS, AT, 30, np.nan))) == 0
    r["two signals down, third missing -> event"] = len(ev(drop(base(gtr=False), ["bgp", "ping-slash24"], AT, 18))) == 1
    r["ping baseline below floor 3 -> not usable -> none"] = len(ev(drop(base(gtr=False, ping=2.0),
                                                                        ["bgp", "ping-slash24"], AT, 18))) == 0
    r["50% exactly counts as down"] = len(ev(drop(drop(base(), ["bgp"], AT, 18, 5.0), ["gtr"], AT, 18, 500.0))) == 1
    r["51% is not down"] = len(ev(drop(drop(base(), ["bgp"], AT, 18, 5.1), ["gtr"], AT, 18, 510.0))) == 0
    g = D.to_grid([(0, 4, 300), (300, 6, 300), (600, None, 300), (1800, 7, 1800)], t0=0, nslot=8)
    r["grid: bgp mean of 5-min values; gtr fills 3 slots"] = (g[0] == 5 and np.isnan(g[1]) and
                                                              list(g[3:6]) == [7, 7, 7] and np.isnan(g[6]))
    for k, v in r.items():
        print("PASS" if v else "FAIL", k)
    return all(r.values())


if __name__ == "__main__":
    sys.exit(0 if test() else 1)
