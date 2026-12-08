"""Reviewer check: the drop rule for zero-event country indicators. Removing those rows is the limit of keeping the
indicator (coefficient -> -inf); compare with the study's drop (rows kept, merged into 'other'). Aggregates only."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, cox_refit as C
arts, ex, out = C.load()
T = np.array([float(out[a["article_id"]]["t_primary"]) for a in arts]); E = np.array([int(out[a["article_id"]]["e_primary"]) for a in arts], float)
drop = {"Brazil", "Canada", "France", "United Kingdom"}
keep = np.array([i for i, a in enumerate(arts) if a["country"].strip() not in drop])
r = C.fit_h1(arts, ex, T, E, rows=keep); C.show("zero-event-country rows removed (-inf limit)", r)
print("rows removed", len(arts) - len(keep))
