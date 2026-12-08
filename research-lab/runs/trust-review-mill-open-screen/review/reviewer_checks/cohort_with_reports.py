"""Reviewer check: H1 restricted to PLOS articles with at least one report of 100+ words (the only articles that can
be exposed). Aggregates only."""
import sys, csv
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, cox_refit as C
arts, ex, out = C.load()
T = np.array([float(out[a["article_id"]]["t_primary"]) for a in arts]); E = np.array([int(out[a["article_id"]]["e_primary"]) for a in arts], float)
keep = np.array([i for i, a in enumerate(arts) if a["article_id"] in ex])
r = C.fit_h1(arts, ex, T, E, rows=keep); C.show(f"articles with a 100+ word report only (n={len(keep)})", r)
