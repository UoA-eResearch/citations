"""Matcher (plan.md section 0): firm cores, blocking on firm + a +-365-day window, features P, I, T, and the decision rule.
Dates are used only for blocking. Nothing here computes a lag.

Library module; used by code/pilot_pairs.py, code/run_matcher.py.
"""
import json
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from rapidfuzz import fuzz

RUN = Path(__file__).resolve().parents[1]
DATA = RUN / "data"

STOP = set("""inc incorporated llc l.l.c ltd limited pty pte co company corp corporation gmbh mbh ag sa sas sarl spa s.p.a srl sl slu bv b.v nv
plc kk oy oyj ab as a/s aps ulc lp llp holdings holding group intl international global worldwide the and of de du la le et
new zealand nz australia australian aust australasia australasian asia pacific usa us u.s america american americas canada uk europe
european ireland japan germany france inc. ltd. co. corp. nzl aus
healthcare health medical medicals medicine diagnostics diagnostic surgical surgicals systems system technologies technology tech
products product devices device laboratories laboratory labs lab pharmaceuticals pharmaceutical pharma scientific sciences science
solutions services instruments instrument industries industry manufacturing care life lifesciences biomedical bio biosciences
orthopaedics orthopedics orthopaedic orthopedic dental vision imaging division operations distribution sales trading""".split())

LEGAL = set("inc incorporated llc ltd limited pty pte co company corp corporation gmbh mbh ag sa sas sarl spa srl sl slu bv nv plc kk oy oyj ab as aps ulc lp llp the and of".split())
ID_PAT = re.compile(r"^(rc\d{4}rn\d+|z\d{4}\d{4}|\d{4}rn\d+)$")
UNIT_PAT = re.compile(r"^\d+(\.\d+)?(ml|mm|cm|mg|mcg|g|l|kg|fr|ga|ch|in|um|nm|mmhg|cc|v|w|hz|x\d+)$")


def fold(s):
    return unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()


def load_aliases():
    p = RUN / "code" / "firm_aliases.tsv"
    out = {}
    if p.exists():
        for line in p.read_text().splitlines():
            if line.strip() and not line.startswith("#"):
                a, b = line.split("\t")[:2]
                out[a.strip()] = b.strip()
    return out


ALIASES = load_aliases()


def firm_core(name):
    """First distinctive token of a firm name, after alias mapping. '' if none."""
    s = fold(name)
    s = re.sub(r"\(.*?\)", " ", s)
    s = s.replace("&", " and ").replace("-", "").replace("'", "")
    s = re.split(r"\b(?:t/a|trading as|c/o|level \d+|unit \d+|p ?o box|po box)\b", s)[0]  # NZ org strings carry addresses
    s = re.split(r"\s\d+[a-z]?[\s,]", s + " ")[0]  # ... starting at the first standalone street number
    raw = [t for t in re.split(r"[^a-z0-9]+", s) if t and not t.isdigit()]
    toks = [t for t in raw if t not in STOP and len(t) >= 2]
    if not toks:
        # an all-generic name (e.g. "American Medical Systems Inc"): join its first two non-legal words, both sides alike
        rest = [t for t in raw if t not in LEGAL]
        return "".join(rest[:2])
    two = " ".join(toks[:2])
    if two in ALIASES:
        return ALIASES[two]
    return ALIASES.get(toks[0], toks[0])


def norm_text(s):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", fold(s))).strip()


def id_tokens(*texts):
    out = set()
    for t in texts:
        for tok in re.findall(r"[A-Za-z0-9][A-Za-z0-9\-/\.]*[A-Za-z0-9]|[0-9]+", fold(t or "")):
            k = re.sub(r"[\-/\.]", "", tok)
            if len(k) < 4 or not re.search(r"\d", k):
                continue
            if re.fullmatch(r"(19|20)\d\d", k) or ID_PAT.match(k) or UNIT_PAT.match(k):
                continue
            out.add(k)
    return out


def d(s):
    return date.fromisoformat(s)


# ---- per-source views (what the matcher, the LLM and labellers may see: no dates, no IDs) -------------------------

def nz_view(a):
    prods = a["products"]
    firms = sorted({p.get("manufacturer", "") for p in prods} | {p.get("org", "") for p in prods})
    names = [" ".join(x for x in (p.get("brand", ""), p.get("model", "")) if x) for p in prods]
    ids = id_tokens(*[p.get("model", "") for p in prods], *[p.get("affected", "") for p in prods], *[p.get("brand", "") for p in prods])
    return dict(firms=[f for f in firms if f], names=names, ids=ids, issue=a["issue"],
                cores={c for c in (firm_core(f) for f in firms) if c})


def os_view(a, src):
    if src == "tga":
        text = " ; ".join(a["products"])
        ids = id_tokens(*a["products"], *a.get("artg", []), *a.get("udi", []))
    else:
        text = " ; ".join(p[:400] for p in a["products"][:20])
        ids = id_tokens(*[p[:2000] for p in a["products"][:50]], *[c[:2000] for c in a.get("code_info", [])[:50]])
    firms = a["firm"]
    cores = {c for c in (firm_core(f) for f in firms) if c}
    return dict(firms=firms, text=text, ids=ids, reason=a["reason"], cores=cores, text_tokens=set(norm_text(text).split()))


# ---- blocking and features ------------------------------------------------------------------------------------------

def block(nz, overseas, window=365):
    """Yield (nz_index, src, os_index) for firm-core matches within the window. Uses dates only here."""
    by_core = defaultdict(list)
    for src, acts, views in overseas:
        for j, (a, v) in enumerate(zip(acts, views)):
            for c in v["cores"]:
                by_core[c].append((src, j, d(a["date"])))
    token_index = defaultdict(list)
    for src, acts, views in overseas:
        for j, (a, v) in enumerate(zip(acts, views)):
            for t in v["text_tokens"]:
                if len(t) >= 4:
                    token_index[t].append((src, j, d(a["date"])))
    for i, (a, v) in enumerate(nz):
        t0 = d(a["date"])
        seen = set()
        for c in v["cores"]:
            for src, j, t in by_core.get(c, []) + token_index.get(c, []):
                if abs((t - t0).days) <= window and (src, j) not in seen:
                    seen.add((src, j))
                    yield i, src, j


def features(nzv, osv, tfidf=None):
    a = norm_text(osv["text"])[:1500]
    P = max((fuzz.token_set_ratio(norm_text(n), a) for n in nzv["names"] if n), default=0.0)
    shared = nzv["ids"] & osv["ids"]
    T = float(tfidf(nzv["issue"], osv["reason"])) if tfidf else 0.0
    return dict(P=round(P, 1), I=len(shared), T=round(T, 3), shared_ids=sorted(shared)[:10])


def decide(f, cfg):
    if (f["I"] >= 1 and f["P"] >= cfg["p1"]) or (f["P"] >= cfg["p2"] and f["T"] >= cfg["t1"]):
        return "rule_link"
    if f["P"] >= cfg["p0"] or f["T"] >= cfg["t0"] or f["I"] >= cfg["i0"]:
        return "band"
    return "no_link"


def load(name):
    return [json.loads(line) for line in open(DATA / f"actions_{name}.jsonl")]
