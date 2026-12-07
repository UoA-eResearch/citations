"""Lenient structural verifier (plan section 2.4).

    python3 -I code/verify.py pilot   -> data/pilot_claims_verified.jsonl
    python3 -I code/verify.py main    -> data/claims.tsv (one row per claim; git-ignored) + data/claims_verified.jsonl

A claim is fulfilled (F) if the new version differs from the previous one in the claimed way; otherwise U.
"""
import csv
import difflib
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parse  # noqa: E402

CAP_SIM = 0.8     # figure/table caption similarity on the first 200 characters (plan 2.4)
REF_SIM = 0.9     # reference title similarity (plan 2.4)
PRIMARY = ("TITLE", "AUTHOR_ADD", "AUTHOR_REMOVE", "FIG_ADD", "FIG_REMOVE", "TABLE_ADD", "TABLE_REMOVE",
           "REF_ADD", "REF_REMOVE", "LINK_ADD")


def sim(a, b):
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def cap_key(f):
    return parse.norm((f["label"] + " " + f["caption"]))[:200]


def unmatched_caps(xs, ys):
    """Items of xs whose caption matches no item of ys at >= CAP_SIM."""
    yk = [cap_key(y) for y in ys]
    out = []
    for x in xs:
        k = cap_key(x)
        if not any(k == y or sim(k, y) >= CAP_SIM for y in yk):
            out.append(x)
    return out


def ref_match(r, others):
    if r["doi"]:
        if any(o["doi"] == r["doi"] for o in others):
            return True
    t = r["title"] or r["text"]
    if not t:
        return True   # an empty reference cannot be told apart; count as matched (lenient for ADD, strict-free)
    for o in others:
        ot = o["title"] or o["text"]
        if ot and (t == ot or (abs(len(t) - len(ot)) < 0.3 * max(len(t), len(ot)) and sim(t, ot) >= REF_SIM)):
            return True
    return False


def check(ctype, old, new):
    """Return (call, detail) with call in {'F', 'U'}."""
    if ctype == "TITLE":
        return ("F" if parse.norm(old["title"]) != parse.norm(new["title"]) else "U"), {}
    if ctype in ("AUTHOR_ADD", "AUTHOR_REMOVE"):
        a, b = set(map(tuple, old["authors"])), set(map(tuple, new["authors"]))
        d = len(b - a) if ctype == "AUTHOR_ADD" else len(a - b)
        return ("F" if d > 0 else "U"), {"n_old": len(a), "n_new": len(b), "changed": d}
    if ctype in ("FIG_ADD", "FIG_REMOVE", "TABLE_ADD", "TABLE_REMOVE"):
        key = "figs" if ctype.startswith("FIG") else "tables"
        o, n = old[key], new[key]
        if ctype.endswith("ADD"):
            ok = len(n) > len(o) or bool(unmatched_caps(n, o))
            ch = len(unmatched_caps(n, o))
        else:
            ok = len(n) < len(o) or bool(unmatched_caps(o, n))
            ch = len(unmatched_caps(o, n))
        return ("F" if ok else "U"), {"n_old": len(o), "n_new": len(n), "changed": ch}
    if ctype in ("REF_ADD", "REF_REMOVE"):
        o, n = old["refs"], new["refs"]
        if ctype == "REF_ADD":
            ch = sum(1 for r in n if not ref_match(r, o))
            ok = len(n) > len(o) or ch > 0
        else:
            ch = sum(1 for r in o if not ref_match(r, n))
            ok = len(n) < len(o) or ch > 0
        return ("F" if ok else "U"), {"n_old": len(o), "n_new": len(n), "changed": ch}
    if ctype == "LINK_ADD":
        d = len(set(new["links"]) - set(old["links"]))
        return ("F" if d > 0 else "U"), {"n_old": len(old["links"]), "n_new": len(new["links"]), "changed": d}
    if ctype == "SECTION_ADD":   # S8
        d = len(set(new["headings"]) - set(old["headings"]))
        return ("F" if d > 0 else "U"), {"changed": d}
    return None, {}


def strict(c, old, new, detail):
    """S9: a labelled figure/table claim ('Figure 3 has been added') needs that label with a new caption."""
    if c["type"] not in ("FIG_ADD", "TABLE_ADD") or not c.get("labels"):
        return None
    key = "figs" if c["type"] == "FIG_ADD" else "tables"
    newcaps = unmatched_caps(new[key], old[key])
    import re
    ok = 0
    for lab in c["labels"]:
        rx = re.compile(r"\b" + re.escape(lab.lower()) + r"\b")
        if any(rx.search(parse.norm(f["label"])) for f in newcaps):
            ok += 1
    return "F" if ok == len(set(c["labels"])) else "U"


def main(which):
    src = os.path.join(parse.RUN, "data", "pilot_claims.jsonl" if which == "pilot" else "claims_raw.jsonl")
    claims = [json.loads(line) for line in open(src)]
    cache = {}
    def st(doi):
        if doi not in cache:
            cache.clear() if len(cache) > 200 else None
            cache[doi] = parse.structure(parse.read_xml(doi))
        return cache[doi]
    out = []
    for c in claims:
        if c["type"].startswith("SUPP_"):
            c["call"] = None
            out.append(c)
            continue
        old, new = st(c["prev"]), st(c["doi"])
        call, det = check(c["type"], old, new)
        c["call"], c["detail"] = call, det
        c["strict"] = strict(c, old, new, det)
        if c.get("numbers") and det.get("n_old") is not None:
            net = (det["n_new"] - det["n_old"]) if c["type"].endswith("ADD") else (det["n_old"] - det["n_new"])
            c["count_ok"] = max(net, det.get("changed", 0)) >= max(c["numbers"])
        out.append(c)
    dst = os.path.join(parse.RUN, "data", "pilot_claims_verified.jsonl" if which == "pilot" else "claims_verified.jsonl")
    with open(dst, "w") as fh:
        for c in out:
            fh.write(json.dumps(c, ensure_ascii=False) + "\n")
    if which == "main":
        tsv = os.path.join(parse.RUN, "data", "claims.tsv")
        with open(tsv, "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t")
            w.writerow(["claim_id", "base", "doi", "prev", "venue", "published", "version", "type", "call", "strict",
                        "modal_all", "count_ok", "n_sentences"])
            for i, c in enumerate(out):
                w.writerow([i, c["base"], c["doi"], c["prev"], c["venue"], c["published"], c["version"], c["type"],
                            c.get("call") or "", c.get("strict") or "", int(c["modal_all"]),
                            "" if c.get("count_ok") is None else int(c["count_ok"]), len(c["sentences"])])
        h = hashlib.sha256(open(tsv, "rb").read()).hexdigest()
        json.dump({"claims_tsv_sha256": h, "n": len(out)}, open(os.path.join(parse.RUN, "data", "claims_seal.json"), "w"))
        print("claims.tsv sha256", h)
    import collections
    cnt = collections.Counter((c["type"], c.get("call")) for c in out)
    print(json.dumps({f"{k[0]}:{k[1]}": v for k, v in sorted(cnt.items(), key=lambda x: (x[0][0], str(x[0][1])))}))


if __name__ == "__main__":
    main(sys.argv[1])
