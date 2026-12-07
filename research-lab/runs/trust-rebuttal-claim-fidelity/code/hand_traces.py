"""G3: independent re-implementation of the structural comparison (plain regex on the raw XML, no parse.py
structure code, exact matching only), invariants over all primary claims, and hand-trace cases.

    python3 -I code/hand_traces.py   -> results/tables/hand_traces.json (counts and sha256 prefixes only)
"""
import collections, gzip, hashlib, html, json, os, re, sys
RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XML = os.path.join(RUN, "data", "f1000", "xml")

def raw(doi):
    for p in (os.path.join(XML, doi.replace("/", "_") + ".xml"), os.path.join(XML, doi.replace("/", "_") + ".xml.gz")):
        if os.path.exists(p):
            return (gzip.open(p, "rt", encoding="utf-8", errors="replace") if p.endswith(".gz") else open(p, encoding="utf-8")).read()
    raise FileNotFoundError(doi)

def content(x):
    i = x.find("<sub-article")
    x = x if i < 0 else x[:i]
    return re.sub(r'<sec[^>]*sec-type="version-changes".*?</sec>', "", x, flags=re.S)

def plain(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip().lower()

def items(x, ctype):
    if ctype == "TITLE":
        m = re.search(r"<title-group>.*?<article-title[^>]*>(.*?)</article-title>", x, re.S)
        return [plain(m.group(1))] if m else []
    if ctype.startswith("AUTHOR"):
        out = []
        for c in re.findall(r'<contrib[^>]*contrib-type="author"[^>]*>(.*?)</contrib>', x, re.S):
            s = re.search(r"<surname>(.*?)</surname>", c, re.S)
            out.append(plain(s.group(1)) if s else plain(c)[:40])
        return out
    if ctype.startswith("FIG"):
        body = x[x.find("<body"):] if "<body" in x else x
        return [plain(f)[:80] for f in re.findall(r"<fig[\s>].*?</fig>", body, re.S)]
    if ctype.startswith("TABLE"):
        body = x[x.find("<body"):] if "<body" in x else x
        return [plain(re.sub(r"<table[\s>].*?</table>", "", t, flags=re.S))[:80]
                for t in re.findall(r"<table-wrap[\s>].*?</table-wrap>", body, re.S)]
    if ctype.startswith("REF"):
        return [plain(r)[:120] for r in re.findall(r"<ref[\s>].*?</ref>", x, re.S)]
    if ctype == "LINK_ADD":
        return sorted(set(re.findall(r'xlink:href="(https?://[^"]+)"', x)))
    return []

def indep(ctype, old, new):
    a, b = items(old, ctype), items(new, ctype)
    if ctype == "TITLE":
        return {"any_diff": a != b, "count_dir": None, "n_old": len(a), "n_new": len(b)}
    add = ctype.endswith("ADD")
    new_only = len(set(b) - set(a)) if add else len(set(a) - set(b))
    count_dir = (len(b) > len(a)) if add else (len(b) < len(a))
    return {"any_diff": count_dir or new_only > 0, "count_dir": count_dir, "n_old": len(a), "n_new": len(b),
            "exact_new_items": new_only}

def h(s):
    return hashlib.sha256(s.encode()).hexdigest()[:10]

def main():
    sys.path.insert(0, os.path.join(RUN, "code"))
    from verify import PRIMARY
    claims = [json.loads(l) for l in open(os.path.join(RUN, "data", "claims_verified.jsonl"))]
    prim = [c for c in claims if c["type"] in PRIMARY]
    inv = collections.Counter()
    viol = {"F_but_no_difference": [], "U_but_count_in_direction": []}
    for c in prim:
        r = indep(c["type"], content(raw(c["prev"])), content(raw(c["doi"])))
        if c["call"] == "F" and not r["any_diff"]:
            inv["F_no_diff"] += 1; viol["F_but_no_difference"].append((c["type"], h(c["doi"])))
        elif c["call"] == "U" and r["count_dir"]:
            inv["U_count_dir"] += 1; viol["U_but_count_in_direction"].append((c["type"], h(c["doi"])))
        else:
            inv["agree"] += 1
        inv[f'{c["call"]}_exact_any_diff={r["any_diff"]}'] += 1
    res = {"n_primary": len(prim), "invariants": dict(inv),
           "violations": {k: v[:40] for k, v in viol.items()},
           "violations_by_type": {k: dict(collections.Counter(t for t, _ in v)) for k, v in viol.items()}}
    json.dump(res, open(os.path.join(RUN, "results", "tables", "hand_traces.json"), "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("n_primary", "invariants", "violations_by_type")}, indent=1))

if __name__ == "__main__":
    main()
