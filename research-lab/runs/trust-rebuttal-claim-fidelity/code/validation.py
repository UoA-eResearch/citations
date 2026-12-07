"""G7 validation (plan section 2.5).

    python3 -I code/validation.py sample   -> data/validation/{key.tsv, packets_role1.jsonl, packets_role2.jsonl}
    python3 -I code/validation.py score    -> results/tables/validation.json, data/validation/final.tsv

Labeller files: data/validation/labels_role{1,2}.tsv with header item<TAB>q1<TAB>q2 (q1 Y/N; q2 FULFILLED, NOT,
UNCLEAR, or NA when q1 = N). Adjudication: data/validation/adjudicated.tsv, same columns, for disagreements only.
"""
import csv
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parse  # noqa: E402
from verify import PRIMARY  # noqa: E402

RUN = parse.RUN
VD = os.path.join(RUN, "data", "validation")
SEED = 20261208
N_PER = 160
TYPE_TEXT = {"TITLE": "the article title was changed", "AUTHOR_ADD": "an author was added",
             "AUTHOR_REMOVE": "an author was removed", "FIG_ADD": "a figure was added",
             "FIG_REMOVE": "a figure was removed", "TABLE_ADD": "a table was added",
             "TABLE_REMOVE": "a table was removed", "REF_ADD": "a reference was added",
             "REF_REMOVE": "a reference was removed", "LINK_ADD": "an external link, URL or DOI (data, code, "
                                                                  "repository) was added"}


def evidence(ctype, st):
    if ctype == "TITLE":
        return [st["title"]]
    if ctype.startswith("AUTHOR"):
        return [f"{a[0]} {a[1]}".strip() for a in st["authors"]]
    if ctype.startswith("FIG") or ctype.startswith("TABLE"):
        key = "figs" if ctype.startswith("FIG") else "tables"
        return [(f["label"] + " " + f["caption"])[:300] for f in st[key]]
    if ctype.startswith("REF"):
        return [((r["doi"] + " | ") if r["doi"] else "") + (r["title"] or r["text"])[:150] for r in st["refs"]]
    if ctype == "LINK_ADD":
        return st["links"]
    return []


def raw_title(doi):
    return parse.structure(parse.read_xml(doi))["title"]


def sample():
    os.makedirs(VD, exist_ok=True)
    claims = [json.loads(line) for line in open(os.path.join(RUN, "data", "claims_verified.jsonl"))]
    for i, c in enumerate(claims):
        c["claim_id"] = i
    rng = random.Random(SEED)
    picked = []
    for stratum in ("U", "F"):
        pool = [c for c in claims if c["type"] in PRIMARY and c.get("call") == stratum]
        rng.shuffle(pool)
        seen, take = set(), []
        for c in pool:
            if c["base"] in seen:
                continue
            seen.add(c["base"])
            take.append(c)
            if len(take) == N_PER:
                break
        picked += [(stratum, c) for c in take]
    items = []
    ids = rng.sample(range(10000, 99999), len(picked))
    with open(os.path.join(VD, "key.tsv"), "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["item", "claim_id", "stratum", "type", "base"])
        for iid, (stratum, c) in zip(ids, picked):
            w.writerow([iid, c["claim_id"], stratum, c["type"], c["base"]])
            old = parse.structure(parse.read_xml(c["prev"]))
            new = parse.structure(parse.read_xml(c["doi"]))
            items.append({"item": iid, "claim_type": TYPE_TEXT[c["type"]],
                          "amendment_sentences": c["sentences"][:4],
                          "previous_version": evidence(c["type"], old), "new_version": evidence(c["type"], new)})
    for role in (1, 2):
        r = random.Random(SEED + role)
        xs = items[:]
        r.shuffle(xs)
        with open(os.path.join(VD, f"packets_role{role}.jsonl"), "w") as fh:
            for x in xs:
                fh.write(json.dumps(x, ensure_ascii=False) + "\n")
    print("sampled", {s: sum(1 for t, _ in picked if t == s) for s in ("U", "F")})


def read_labels(path):
    rows = [ln.rstrip("\n").split("\t") for ln in open(path) if ln.strip()]
    assert rows[0][:3] == ["item", "q1", "q2"], f"{path}: header item\tq1\tq2 missing"
    out = {}
    for r in rows[1:]:
        q1, q2 = r[1].strip().upper(), r[2].strip().upper()
        assert q1 in ("Y", "N"), f"{path}: q1 {q1}"
        assert q2 in ("FULFILLED", "NOT", "UNCLEAR", "NA"), f"{path}: q2 {q2}"
        if q1 == "N":
            q2 = "NA"
        out[int(r[0])] = (q1, q2)
    return out


def kappa(a, b):
    cats = sorted(set(a) | set(b))
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def score():
    key = {int(r["item"]): r for r in csv.DictReader(open(os.path.join(VD, "key.tsv")), delimiter="\t")}
    l1 = read_labels(os.path.join(VD, "labels_role1.tsv"))
    l2 = read_labels(os.path.join(VD, "labels_role2.tsv"))
    assert set(l1) == set(l2) == set(key), "labeller files do not cover the sample exactly"
    adj = {}
    ap = os.path.join(VD, "adjudicated.tsv")
    if os.path.exists(ap):
        adj = read_labels(ap)
    items = sorted(key)
    k1 = kappa([l1[i][0] for i in items], [l2[i][0] for i in items])
    k2 = kappa([l1[i][1] for i in items], [l2[i][1] for i in items])
    final = {}
    for i in items:
        if l1[i] == l2[i]:
            final[i] = l1[i]
        else:
            assert i in adj, f"disagreement {i} not adjudicated"
            final[i] = adj[i]
    conf = {}
    by_type = {}
    for i in items:
        s, t = key[i]["stratum"], key[i]["type"]
        q1, q2 = final[i]
        lab = "not_claim" if q1 == "N" else q2.lower()
        conf.setdefault(s, {}).setdefault(lab, 0)
        conf[s][lab] += 1
        bt = by_type.setdefault(t, {}).setdefault(s, {})
        bt[lab] = bt.get(lab, 0) + 1
    with open(os.path.join(VD, "final.tsv"), "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["item", "claim_id", "stratum", "type", "base", "q1", "q2"])
        for i in items:
            w.writerow([i, key[i]["claim_id"], key[i]["stratum"], key[i]["type"], key[i]["base"], *final[i]])
    res = {"n": len(items), "kappa_q1": k1, "kappa_q2": k2,
           "disagreements": sum(l1[i] != l2[i] for i in items), "adjudicated": len(adj),
           "confusion_by_stratum": conf, "by_type": by_type}
    json.dump(res, open(os.path.join(RUN, "results", "tables", "validation.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"sample": sample, "score": score}[sys.argv[1]]()
