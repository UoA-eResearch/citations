"""Reviewer check: Retraction Watch reason tokens among qualifying events, exposed vs unexposed. Aggregates only."""
import json, sys
from collections import Counter
from pathlib import Path
rows = json.load(open(Path(sys.argv[1]) / "data/review_notes/outcome_rederive.json"))
for lab, sel in (("exposed", 1), ("unexposed", 0)):
    q = [r for r in rows if r["qualifies"] and r["exp050"] == sel]
    c = Counter(t.strip("+ ") for r in q for t in set(r["rw_reasons"].split(";")) if t.strip("+ "))
    keys = [k for k in c if any(w in k.lower() for w in ("mill", "rogue", "referenc", "citation", "third", "manipulat", "investigation", "fake", "compromis", "duplicat"))]
    print(lab, len(q), {k: c[k] for k in sorted(keys)})
