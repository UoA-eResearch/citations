"""G3 recall check of the candidate step (plan section 2), before any outcome is linked.

  venv/bin/python -I code/recall_check.py [--pilot] [--cap 500]  -> results/tables/recall[_pilot]_cap<cap>.json

Plants 2,000 synthetic duplicates into a copy of the cleaned corpus (seed 20261208). Each copies a random real report
(>= 100 words) onto a new synthetic article, then perturbs it: a fraction f ~ U(0, 0.4) of its sentence-sized chunks
(20-word windows) is deleted, shuffled in order, or replaced with chunks from a third report. Shingles are rebuilt
from the perturbed words. Recall = share of planted pairs with true containment C(plant|source) >= 0.50 that the
candidate rule (>= 3 shared shingles of document frequency <= cap, computed on the corpus plus plants) proposes.
Plan: recall must be >= 0.99, otherwise the cap is raised to 1,000, then 2,000.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clean as C  # noqa: E402
import detect as D  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
TAB = RUN / "results" / "tables"


def main():
    pilot = "--pilot" in sys.argv
    cap = int(sys.argv[sys.argv.index("--cap") + 1]) if "--cap" in sys.argv else 500
    suf = "_pilot" if pilot else ""
    indptr, hashes, meta = D.load(suf)
    words = load_words(suf, meta)
    rng = np.random.default_rng(20261208)
    n = len(meta)
    src = rng.choice(n, 2000, replace=False)
    plants, truth = [], []
    for s in src:
        w = words[s]
        chunks = [w[i:i + 20] for i in range(0, len(w), 20)]
        f = rng.uniform(0, 0.4)
        k = int(round(f * len(chunks)))
        idx = rng.choice(len(chunks), k, replace=False) if k else []
        op = rng.integers(0, 3)
        if op == 0:       # delete
            chunks = [c for i, c in enumerate(chunks) if i not in set(idx)]
        elif op == 1:     # replace with a third report's chunks
            third = words[rng.integers(0, n)]
            for i in idx:
                st = rng.integers(0, max(1, len(third) - 20))
                chunks[i] = third[st:st + 20]
        else:             # shuffle the order of the chosen chunks
            sel = list(idx)
            perm = rng.permutation(sel) if sel else []
            new = list(chunks)
            for a, b in zip(sel, perm):
                new[a] = chunks[b]
            chunks = new
        pw = [x for c in chunks for x in c]
        sh = C.shingles(pw) if len(pw) >= 5 else np.array([], dtype=np.uint64)
        if not len(sh):
            continue
        s_sh = hashes[indptr[s]:indptr[s + 1]]
        c_true = len(np.intersect1d(sh, s_sh, assume_unique=True)) / len(sh)
        plants.append(sh)
        truth.append((int(s), c_true, int(op), float(f)))
    # corpus plus plants: plants are on new articles
    all_h = np.concatenate([hashes] + plants)
    ip = np.concatenate([indptr, indptr[-1] + np.cumsum([len(p) for p in plants])])
    u, ptr, post, _, _ = D.build_postings(ip, all_h, cap)
    res = []
    for k, (s, c_true, op, f) in enumerate(truth):
        i = n + k
        sh = all_h[ip[i]:ip[i + 1]]
        pos = np.searchsorted(u, sh)
        ok = pos < len(u)
        ok[ok] = u[pos[ok]] == sh[ok]
        cnt = sum(int(s in post[ptr[p]:ptr[p + 1]]) for p in pos[ok])
        res.append((c_true, cnt >= D.MIN_SHARED, op))
    hi = [r for r in res if r[0] >= 0.50]
    out = {"cap": cap, "planted": len(res), "planted_c050": len(hi),
           "recall_c050": sum(r[1] for r in hi) / len(hi) if hi else None,
           "recall_c030_050": (lambda m: sum(r[1] for r in m) / len(m) if m else None)(
               [r for r in res if 0.30 <= r[0] < 0.50]),
           "by_op_c050": {str(o): sum(r[1] for r in hi if r[2] == o) / max(1, sum(1 for r in hi if r[2] == o))
                          for o in (0, 1, 2)},
           "passes_0.99": bool(hi) and sum(r[1] for r in hi) / len(hi) >= 0.99}
    TAB.mkdir(parents=True, exist_ok=True)
    (TAB / f"recall{suf}_cap{cap}.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


def load_words(suf, meta):
    import gzip
    want = {m["report_id"]: i for i, m in enumerate(meta)}
    words = [None] * len(meta)
    B = C.load_boiler()
    files = [RUN / "data" / f"reports_plos{suf}.jsonl.gz"] + [RUN / "data" / f"reports_{c}.jsonl.gz"
                                                               for c in ("f1000", "elife")]
    for f in files:
        if not f.exists():
            continue
        for line in gzip.open(f, "rt"):
            r = json.loads(line)
            i = want.get(r["report_id"])
            if i is not None and words[i] is None:
                words[i] = C.clean(r["text"], B)[0].split()
    assert all(w is not None for w in words), "cleaned text missing for some reports"
    return words


if __name__ == "__main__":
    main()
