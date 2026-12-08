"""Reviewer check: leave any two exposed events out (each becomes censored at its date). Aggregates only."""
import sys, itertools
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cox_refit as C
arts, ex, out = C.load()
T = np.array([float(out[a["article_id"]]["t_primary"]) for a in arts])
E = np.array([int(out[a["article_id"]]["e_primary"]) for a in arts], dtype=float)
idx = [i for i, a in enumerate(arts) if E[i] == 1 and int(ex.get(a["article_id"], {}).get("exp050", 0) or 0)]
res = []
for i, j in itertools.combinations(idx, 2):
    E2 = E.copy(); E2[i] = 0; E2[j] = 0
    r = C.fit_h1(arts, ex, T, E2)
    res.append((r["HR"], r["lo"], r["hi"], C.verdict(r["HR"], r["lo"], r["hi"])))
from collections import Counter
print("leave-two-out verdicts", Counter(v for *_, v in res))
print("HR range %.2f-%.2f, lower bounds %.2f-%.2f" % (min(r[0] for r in res), max(r[0] for r in res),
      min(r[1] for r in res), max(r[1] for r in res)))
