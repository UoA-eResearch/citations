"""G7 validation (plan section 2.5).

    python3 -I code/validation.py sample   -> data/validation/{key.tsv, packets_role1.jsonl, packets_role2.jsonl}
    python3 -I code/validation.py sample_d2 -> data/validation/{key_d2.tsv, packets_d2_role1.jsonl, packets_d2_role2.jsonl}
    python3 -I code/validation.py score    -> results/tables/validation.json, data/validation/final.tsv

D2: the 15 LINK_ADD claims whose call changed from F to U when the platform's own DOIs and image files were dropped
from the link lists (stratum "UL") are labelled in full (a census), and the other LINK_ADD items of the F sample are
relabelled from corrected packets; their first labels are kept in the role files but not used.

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


def sample_d2():
    v1 = [json.loads(line) for line in open(os.path.join(RUN, "data", "claims_verified_v1.jsonl"))]
    v2 = [json.loads(line) for line in open(os.path.join(RUN, "data", "claims_verified.jsonl"))]
    flip = [i for i, (a, b) in enumerate(zip(v1, v2)) if a["call"] != b["call"]]
    assert all(v1[i]["type"] == "LINK_ADD" and v1[i]["call"] == "F" and v2[i]["call"] == "U" for i in flip)
    key = list(csv.DictReader(open(os.path.join(VD, "key.tsv")), delimiter="\t"))
    used = {int(r["item"]) for r in key}
    relabel = [int(r["claim_id"]) for r in key if r["type"] == "LINK_ADD" and int(r["claim_id"]) not in flip]
    rng = random.Random(SEED + 2)
    todo = [(i, "UL") for i in flip] + [(i, "F") for i in relabel]
    ids = [x for x in rng.sample(range(10000, 99999), len(todo) + len(used)) if x not in used][:len(todo)]
    items = []
    with open(os.path.join(VD, "key_d2.tsv"), "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["item", "claim_id", "stratum", "type", "base"])
        for iid, (cid, stratum) in zip(ids, todo):
            c = v2[cid]
            w.writerow([iid, cid, stratum, c["type"], c["base"]])
            old = parse.structure(parse.read_xml(c["prev"]))
            new = parse.structure(parse.read_xml(c["doi"]))
            items.append({"item": iid, "claim_type": TYPE_TEXT[c["type"]], "amendment_sentences": c["sentences"][:4],
                          "previous_version": evidence(c["type"], old), "new_version": evidence(c["type"], new)})
    for role in (1, 2):
        r = random.Random(SEED + 10 + role)
        xs = items[:]
        r.shuffle(xs)
        with open(os.path.join(VD, f"packets_d2_role{role}.jsonl"), "w") as fh:
            for x in xs:
                fh.write(json.dumps(x, ensure_ascii=False) + "\n")
    print("D2 items", len(todo), {"UL": len(flip), "F relabel": len(relabel)})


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
    adj = read_labels(os.path.join(VD, "adjudicated.tsv")) if os.path.exists(os.path.join(VD, "adjudicated.tsv")) else {}
    items = sorted(key)
    res = {"n": len(items), "kappa_q1": kappa([l1[i][0] for i in items], [l2[i][0] for i in items]),
           "kappa_q2": kappa([l1[i][1] for i in items], [l2[i][1] for i in items]),
           "disagreements": sum(l1[i] != l2[i] for i in items), "adjudicated": len(adj)}
    final = {}
    for i in items:
        if l1[i] == l2[i]:
            final[i] = l1[i]
        else:
            assert i in adj, f"disagreement {i} not adjudicated"
            final[i] = adj[i]
    with open(os.path.join(VD, "final_first_run.tsv"), "w", newline="") as fh:   # D3: labels before the D2 batch
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["item", "claim_id", "stratum", "type", "base", "q1", "q2"])
        for i in items:
            w.writerow([i, key[i]["claim_id"], key[i]["stratum"], key[i]["type"], key[i]["base"], *final[i]])
    # D2 batch
    kd = os.path.join(VD, "key_d2.tsv")
    if os.path.exists(kd):
        key2 = {int(r["item"]): r for r in csv.DictReader(open(kd), delimiter="\t")}
        m1 = read_labels(os.path.join(VD, "labels_d2_role1.tsv"))
        m2 = read_labels(os.path.join(VD, "labels_d2_role2.tsv"))
        assert set(m1) == set(m2) == set(key2), "D2 labeller files do not cover the batch exactly"
        ap2 = os.path.join(VD, "adjudicated_d2.tsv")
        adj2 = read_labels(ap2) if os.path.exists(ap2) else {}
        it2 = sorted(key2)
        res["d2_batch"] = {"n": len(it2), "kappa_q1": kappa([m1[i][0] for i in it2], [m2[i][0] for i in it2]),
                           "kappa_q2": kappa([m1[i][1] for i in it2], [m2[i][1] for i in it2]),
                           "disagreements": sum(m1[i] != m2[i] for i in it2), "adjudicated": len(adj2)}
        d2_claims = {int(r["claim_id"]) for r in key2.values()}
        replaced = [i for i in items if int(key[i]["claim_id"]) in d2_claims]
        res["d2_batch"]["first_labels_replaced"] = len(replaced)
        for i in replaced:
            del final[i], key[i]
        for i in it2:
            if m1[i] == m2[i]:
                final[i] = m1[i]
            else:
                assert i in adj2, f"D2 disagreement {i} not adjudicated"
                final[i] = adj2[i]
            key[i] = key2[i]
        items = sorted(key)
    conf, by_type = {}, {}
    for i in items:
        s_, t = key[i]["stratum"], key[i]["type"]
        q1, q2 = final[i]
        lab = "not_claim" if q1 == "N" else q2.lower()
        conf.setdefault(s_, {}).setdefault(lab, 0)
        conf[s_][lab] += 1
        bt = by_type.setdefault(t, {}).setdefault(s_, {})
        bt[lab] = bt.get(lab, 0) + 1
    with open(os.path.join(VD, "final.tsv"), "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["item", "claim_id", "stratum", "type", "base", "q1", "q2"])
        for i in items:
            w.writerow([i, key[i]["claim_id"], key[i]["stratum"], key[i]["type"], key[i]["base"], *final[i]])
    res["n_final"] = len(items)
    res["confusion_by_stratum"] = conf
    res["by_type"] = by_type
    json.dump(res, open(os.path.join(RUN, "results", "tables", "validation.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "by_type"}, indent=1))


if __name__ == "__main__":
    {"sample": sample, "sample_d2": sample_d2, "score": score}[sys.argv[1]]()
