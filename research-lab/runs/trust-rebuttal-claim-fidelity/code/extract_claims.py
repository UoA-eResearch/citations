"""Rule-based extraction of objectively checkable change claims from amendment notes (plan section 2.3).

    python3 -I code/extract_claims.py pilot   -> data/pilot_claims.jsonl (pilot set only; for tuning)
    python3 -I code/extract_claims.py main    -> data/claims_raw.jsonl (main set)

A claim is (version, type). Sentence-level matches are kept in the record for validation packets; they stay in the
git-ignored data/ folder.
"""
import csv
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parse  # noqa: E402

ADD = r"(?:add(?:ed|ing|s)?|included|insert(?:ed)?|incorporat(?:ed|ing)|provid(?:ed|ing)|introduc(?:ed|ing)|" \
      r"appended|supplied|attached)"
ADJ = r"(?:new|newly added|additional|extra|further|another)"   # pilot: the noun must follow within 2 tokens
REMOVE = r"(?:delet(?:ed|ing)|remov(?:ed|ing)|dropp(?:ed|ing)|eliminat(?:ed|ing)|taken out|withdrawn)"
REPLACE = r"(?:replac(?:ed|ing)|substitut(?:ed|ing)|swapp(?:ed|ing))"
CHANGE = r"(?:chang(?:ed|ing)|modif(?:ied|ying)|revis(?:ed|ing)|updat(?:ed|ing)|amend(?:ed|ing)|correct(?:ed|ing)|" \
         r"edit(?:ed|ing)|rephras(?:ed|ing)|reword(?:ed|ing)|shorten(?:ed|ing)|alter(?:ed|ing)|adjust(?:ed|ing)|" \
         r"re-?titled|renam(?:ed|ing)|simplif(?:ied|ies|ying)|chang(?:es)|updates|modifies|revises)"
LINK_ADD = r"(?:deposit(?:ed)?|uploaded|made (?:publicly |openly |freely )?available|shared|hosted|archived)"

NOUN = {
    "FIG": r"(?:fig(?:ure)?s?\.?)(?![a-z])",
    "TABLE": r"tables?(?![a-z])",
    "REF": r"(?:references?|citations?|refs?\.?|bibliography)(?![a-z])",
    "LINK": r"(?:links?|urls?|hyperlinks?|repositor(?:y|ies)|github|gitlab|zenodo|figshare|osf|dryad|dataverse|"
            r"bitbucket|code ?ocean|software heritage|dois?)(?![a-z])",
    "SECTION": r"(?:sub-?)?sections?(?![a-z])",
}
# wording the pilot showed to be ambiguous (plan 2.3): excluded before matching
AMBIG = re.compile(
    r"\b(?:reference (?:group|standard|range|ranges|value|values|genome|method|methods|interval|intervals|population|"
    r"category|categories|gene|genes|sample|samples|point|period|level|levels|material|materials|model|strain|"
    r"dataset|data set|list of genes|test|tests|condition|conditions|line|lines|frame)|"
    r"with reference to|in reference to|by reference to|reference to the|cross-?reference|"
    r"figure out|figured|configur\w*|disfigur\w*|transfigur\w*|"
    r"time-?table|title page|subtitle|"
    r"table salt|tablet\w*|in-?text citations?|citation (?:style|format\w*)|reference (?:style|format\w*)|"
    r"references? list format\w*)\b", re.I)
NEG = re.compile(r"\b(?:no|not|nor|neither|without|none|never|nothing)\b|n't\b", re.I)
MODAL = re.compile(r"\b(?:will|would|could|should|may|might|shall)\b", re.I)
QUOTED = re.compile(r"^\s*(?:reviewer|comment|q\s*\d*\s*:|point\s*\d|r\d\s*[:.]|query|concern)\b", re.I)
NUM = r"(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|\d{1,3})"
NUMVAL = {w: i + 1 for i, w in enumerate("one two three four five six seven eight nine ten eleven twelve".split())}
WIN = 4   # pilot: verb before noun, at most 4 tokens apart with no preposition between; noun before verb, only
#          auxiliaries, adverbs, labels and 'and' between
PREP = {"in", "to", "into", "within", "on", "under", "of", "for", "from", "with", "at", "onto", "inside", "about"}
AUX = {"has", "have", "had", "been", "was", "were", "is", "are", "be", "being", "now", "also", "newly", "further",
       "here", "all", "both", "the", "a", "an", "and", "also", "accordingly", "subsequently", "then", "therefore",
       "panel", "panels", "s", "et", "respectively"}
SUPP = re.compile(r"(?:supplementa(?:ry|l)|extended(?: data)?|appendix|additional files?|supporting|underlying)"
                  r"\s+(?:\w+\s+){0,1}$", re.I)


def sentences(amend_xml):
    parts = re.split(r"</?(?:p|list-item|list)\b[^>]*>|<break\s*/>", amend_xml)
    out = []
    for p in parts:
        t = parse.text(p)
        if not t:
            continue
        # bullets written inline ("-Errors were corrected -Better ...") and sentence ends
        for s in re.split(r"(?<=[.!?;])\s+(?=[A-Z0-9(\"'“])|\s+[-•●▪]\s*(?=[A-Z])|^\s*[-•]\s*", t):
            s = (s or "").strip(" -•")
            if len(s) > 3:
                out.append(s)
    return out


def tokens(s):
    return [(m.group(0), m.start(), m.end()) for m in re.finditer(r"[A-Za-z][A-Za-z.\-']*|\d+", s)]


def is_supp(s, n):
    """Supplementary or extended-data item (outside the article XML): marker just before or just after the noun."""
    return bool(SUPP.search(s[:n.start()]) or
                re.match(r"[^.;]{0,25}?(?:supplementa(?:ry|l)|extended data|appendix|additional file|supporting)",
                         s[n.end():], re.I))


def near(s, verb_rx, noun_rx, adj=False, prep=None):
    """(verb, noun) pairs in a tight construction (see WIN, PREP, AUX). adj=True: verb_rx is an adjective that must
    precede the noun within 2 tokens."""
    toks = tokens(s)
    def tok_index(ch):
        best = 0
        for i, (_, st, en) in enumerate(toks):
            if st <= ch:
                best = i
        return best
    vs = [m for m in re.finditer(r"\b" + verb_rx + r"(?![a-z])", s, re.I)]
    ns = [m for m in re.finditer(r"\b" + noun_rx, s, re.I)]
    out = []
    prep = PREP if prep is None else prep
    for v in vs:
        iv = tok_index(v.start())
        for n in ns:
            ino = tok_index(n.start())
            between = [t.lower() for t, _, _ in toks[min(iv, ino) + 1:max(iv, ino)]]
            if adj:
                if 0 < ino - iv <= 2 and not (set(between) & prep):
                    out.append((v, n))
            elif re.search(r"[,;:]", s[min(v.end(), n.end()):max(v.start(), n.start())]):
                continue   # pilot: no clause boundary between verb and noun
            elif 0 < ino - iv <= WIN and not (set(between) & prep):
                out.append((v, n))
            elif 0 < iv - ino <= WIN and set(between) & {"been", "was", "were", "is", "are"} and all(w in AUX or w.isdigit() or re.fullmatch(r"\d+[a-z]?|[a-z]", w)
                                            for w in between):
                out.append((v, n))
    return out


def negated(s, v):
    toks = tokens(s[:v.start()])
    pre = " ".join(t for t, _, _ in toks[-8:])
    return bool(NEG.search(pre))


def modal(s, v):
    toks = tokens(s[:v.start()])
    return bool(MODAL.search(" ".join(t for t, _, _ in toks[-4:])))


def number_for(s, n):
    """A stated count right before the noun ('three references', '2 new figures')."""
    m = re.search(r"\b(" + NUM + r")\s+(?:\w+\s+){0,2}$", s[:n.start()], re.I)
    if not m:
        return None
    w = m.group(1).lower()
    return NUMVAL.get(w) or (int(w) if w.isdigit() and 0 < int(w) < 200 else None)


def label_for(s, n, kind):
    m = re.match(r"\s*(?:S|\s)?(\d{1,2}[a-z]?)\b", s[n.end():])
    return m.group(1) if m and kind in ("FIG", "TABLE") else None


def sentence_claims(s):
    """List of claim dicts found in one sentence."""
    if QUOTED.search(s):
        return []
    clean = AMBIG.sub(" ", s)
    found = []
    def add(ctype, v, n, kind=None):
        found.append({"type": ctype, "negated": negated(clean, v), "modal": modal(clean, v),
                      "number": number_for(clean, n) if n is not None else None,
                      "label": label_for(clean, n, kind) if n is not None and kind else None})
    for kind in ("FIG", "TABLE", "REF", "LINK", "SECTION"):
        for v, n in near(clean, ADD, NOUN[kind]) + near(clean, ADJ, NOUN[kind], adj=True):
            if kind in ("FIG", "TABLE") and is_supp(clean, n):
                found.append({"type": "SUPP_" + kind, "negated": negated(clean, v), "modal": False,
                              "number": None, "label": None})
                continue
            add(kind + "_ADD", v, n, kind)
        if kind in ("FIG", "TABLE", "REF", "LINK"):
            for v, n in near(clean, REMOVE, NOUN[kind]):
                if kind in ("FIG", "TABLE") and is_supp(clean, n):
                    continue
                if kind != "LINK":
                    add(kind + "_REMOVE", v, n, kind)
            # 'replaced by/with a table' adds the noun; 'Figure 2 was replaced' / 'replaced Figure 2' removes it
            for v, n in near(clean, REPLACE, NOUN[kind], prep=PREP - {"with", "by"}):
                if kind not in ("FIG", "TABLE") or is_supp(clean, n):
                    continue
                if re.search(r"(?:title|tittle|caption|legend|heading|label)s?\s+of\s+(?:the\s+)?$",
                             clean[:n.start()], re.I):
                    continue
                seg = clean[min(v.end(), n.start()):max(v.start(), n.end())].lower()
                if n.start() > v.start() and re.search(r"\b(?:by|with)\b", seg):
                    add(kind + "_ADD", v, n, kind)
                else:
                    add(kind + "_REMOVE", v, n, kind)
    for v, n in near(clean, LINK_ADD, NOUN["LINK"]):   # LINK-specific verbs (deposited, made available ...)
        add("LINK_ADD", v, n)
    # REF via the verb 'cite'
    for v in re.finditer(r"\b(?:now|also|newly|additionally)\s+cit(?:e|ed|ing)\b|\b(?:have|has|had)\s+(?:now\s+|also\s+)?"
                         r"cited\b|\bcit(?:e|ed)\s+(?:the\s+|a\s+|an\s+|this\s+|these\s+|more\s+|several\s+|recent\s+|"
                         r"relevant\s+|additional\s+|new\s+)(?:\w+\s+){0,2}(?:papers?|stud(?:y|ies)|works?|articles?|"
                         r"literature|reviews?|publications?|guidelines?)\b", clean, re.I):
        found.append({"type": "REF_ADD", "negated": negated(clean, v), "modal": modal(clean, v), "number": None,
                      "label": None})
    # TITLE
    for v, n in near(clean, CHANGE + r"|" + REPLACE, r"titles?(?![a-z])"):
        pre = clean[max(0, n.start() - 30):n.start()].lower()
        if re.match(r"s?\s+(?:of|for|in)\s+(?:the\s+)?(?:\w+\s+)?(?:tables?|figures?|figs?|sections?|chapters?|"
                    r"subsections?|graphs?|charts?|columns?|panels?)\b", clean[n.end():], re.I):
            continue
        if re.search(r"(figure|fig\.|table|section|chapter|axis|column|legend|sub|running|short|journal|reference)"
                     r"\s*\w*\s*$", pre):
            continue
        add("TITLE", v, None)
    # AUTHORS: specific constructions only ('the authors added ...' is the subject, not a claim)
    au = r"(?:co-?)?authors?|authorship|author list|list of authors"
    skip = r"(?!(?:to|for|of|from|by|with|in|on|because|since|that|who|which|when|while|and|corresponding)\b)"
    for v in re.finditer(r"\b(?:added|included|introduced|inserted)\s+(?:" + skip + r"\w+\s+){0,6}?(?:as\s+)?"
                         r"(?:a\s+|an\s+|the\s+)?"
                         r"(?:new\s+|additional\s+|further\s+)?(?:co-?author|author)s?\b|\b(?:new|additional|"
                         r"further)\s+(?:co-?)?authors?\b|\b(?:co-?)?authors?\s+(?:has|have)\s+(?:now\s+)?"
                         r"been\s+(?:added|included)\b|\b(?:co-?)?authors?\s+(?:was|were|is|are)\s+(?:now\s+)?(?:added|"
                         r"included)\b|\b(?:added|included)\s+(?:\w+\s+){0,3}(?:to|in)\s+(?:the\s+)?"
                         r"(?:author list|list of authors|authorship)\b", clean, re.I):
        found.append({"type": "AUTHOR_ADD", "negated": negated(clean, v), "modal": modal(clean, v), "number": None,
                      "label": None})
    for v in re.finditer(r"\b(?:removed|deleted|dropped|withdrawn)\s+(?:\w+\s+){0,6}?(?:from|as)\s+(?:the\s+|an\s+|a\s+)?"
                         r"(?:" + au + r")\b|\b(?:co-?)?authors?\s+(?:(?:has|have)\s+(?:now\s+)?been|was|were)\s+"
                         r"(?:removed|deleted|withdrawn)\b", clean, re.I):
        found.append({"type": "AUTHOR_REMOVE", "negated": negated(clean, v), "modal": modal(clean, v),
                      "number": None, "label": None})
    return found


def version_claims(amend_xml):
    """Collapse to one claim per type (plan 1); keep the sentences and flags."""
    by = {}
    for s in sentences(amend_xml):
        for c in sentence_claims(s):
            if c["negated"]:
                continue
            d = by.setdefault(c["type"], {"type": c["type"], "sentences": [], "modal_all": True,
                                          "numbers": [], "labels": []})
            if s not in d["sentences"]:
                d["sentences"].append(s)
            d["modal_all"] = d["modal_all"] and c["modal"]
            if c["number"]:
                d["numbers"].append(c["number"])
            if c["label"]:
                d["labels"].append(c["label"])
    return list(by.values())


SEEN = {"10.12688/f1000research.2-243"}   # read during scoping (plan section 0)


def main(which):
    rows = list(csv.DictReader(open(os.path.join(parse.F1000, "versions.tsv")), delimiter="\t"))
    have = {r["doi"] for r in rows if os.path.exists(parse.xml_path(r["doi"]))}
    by_base = {}
    for r in rows:
        by_base.setdefault(parse.base_doi(r["doi"]), {})[parse.version_no(r["doi"])] = r["doi"]
    out_path = os.path.join(parse.RUN, "data", "pilot_claims.jsonl" if which == "pilot" else "claims_raw.jsonl")
    cov = {"versions_listed": len(rows), "v2plus_listed": 0, "v2plus_with_xml": 0, "in_set": 0,
           "excluded_seen": 0, "with_amendments": 0, "with_previous_xml": 0, "with_claim": 0, "claims": 0}
    with open(out_path, "w") as fh:
        for r in rows:
            doi = r["doi"]
            v = parse.version_no(doi)
            if v < 2:
                continue
            cov["v2plus_listed"] += 1
            if doi not in have:
                continue
            cov["v2plus_with_xml"] += 1
            if parse.is_pilot(doi) != (which == "pilot"):
                continue
            if parse.base_doi(doi) in SEEN:
                cov["excluded_seen"] += 1
                continue
            cov["in_set"] += 1
            x = parse.read_xml(doi)
            am = parse.amendments(x)
            if am is None:
                continue
            cov["with_amendments"] += 1
            prev = by_base[parse.base_doi(doi)].get(v - 1)
            if not prev or prev not in have:
                continue
            cov["with_previous_xml"] += 1
            cl = version_claims(am)
            if cl:
                cov["with_claim"] += 1
                cov["claims"] += len(cl)
            for c in cl:
                c.update({"doi": doi, "prev": prev, "base": parse.base_doi(doi), "venue": r["venue"],
                          "published": r["published"], "version": v})
                fh.write(json.dumps(c, ensure_ascii=False) + "\n")
    json.dump(cov, open(os.path.join(parse.RUN, "data", f"extract_{which}_coverage.json"), "w"), indent=1)
    print(json.dumps(cov))


if __name__ == "__main__":
    main(sys.argv[1])
