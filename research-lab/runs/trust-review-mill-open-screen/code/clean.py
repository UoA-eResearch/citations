"""Cleaning and shingling (plan section 2, steps 1-3). Reads data/reports_<corpus>[_pilot].jsonl.gz.

  python3 -I code/clean.py [--pilot]   -> data/clean[_pilot].npz   (report index, shingle hashes in CSR form)
                                          data/clean_meta[_pilot].tsv (report_id, corpus, venue, article_id, round,
                                          words, cite_requests, signed_hash)
Prints counts; writes results/tables/clean[_pilot].json.

Steps, in order: NFKC; remove publisher text (questionnaires, code/boilerplate.txt); remove quoted passages of 8 or
more words; record then remove reference sentences; lower-case, digits to 0, drop punctuation, collapse whitespace.
Reports of at least 100 words are kept. Shingles are word 5-grams hashed to 64 bits with blake2b (key b"0").
The whitespace collapse at extraction loses line structure, so the plan's "lines beginning with >" rule has nothing to
act on (D1). Signed names are hashed (blake2b, 8 bytes) in memory; the raw name is never written outside data/.
"""
import csv
import gzip
import hashlib
import json
import re
import sys
import unicodedata
from multiprocessing import Pool
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
DATA, TAB = RUN / "data", RUN / "results" / "tables"
MIN_WORDS = 100

PUBLISHER = [
    # PLOS questionnaire prompts that can survive segmentation (prompt text and policy explanations)
    r"Is the manuscript technically sound, and do the data support the conclusions\?.*?(?=Reviewer\s*#|$)",
    r"Please use the space provided to explain your answers to the questions above\..*?20,000 characters\)",
    r"Please note here if the review is uploaded as an attachment\.?",
    # F1000 report questionnaire (question text; the answers are one word)
    r"Is the work clearly and accurately presented and does it cite the current literature\?\s*\w*",
    r"Is the study design appropriate and is the work technically sound\?\s*\w*",
    r"Are sufficient details of methods and analysis provided to allow replication by others\?\s*\w*",
    r"If applicable, is the statistical analysis and its interpretation appropriate\?\s*[\w ]{0,20}",
    r"Are all the source data underlying the results available to ensure full reproducibility\?\s*[\w ]{0,20}",
    r"Are the conclusions drawn adequately supported by the results\?\s*\w*",
    r"Competing [Ii]nterests\s*:\s*[^.]*\.",
    r"Reviewer Expertise\s*:.*$",
    r"(?:I|We) confirm that (?:I|we) ha(?:ve|s) read this submission.*$",
]
BOILER_FILE = RUN / "code" / "boilerplate.txt"
QUOTE = re.compile(r'["“”]([^"“”]{1,3000})["“”]')
REFSENT = re.compile(r"10\.\d{4,9}/\S+|https?://\S+|www\.\S+|\b[A-Z][A-Za-z'\-]+ et al\.?,? \(?(?:19|20)\d\d")
CITEWORD = re.compile(r"\bcit(?:e|es|ed|ing|ation|ations)\b|\breferences?\b|\badd(?:ing|ed)?\b", re.I)
SENT = re.compile(r"(?<=[.!?])\s+")


def norm_text(t):
    """Lower case, digits to 0, punctuation to space, whitespace collapsed (the last cleaning step)."""
    t = re.sub(r"\d", "0", t.lower())
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]|_", " ", t)).strip()


def load_boiler():
    """Raw-text publisher patterns, plus code/boilerplate.txt: publisher-authored template passages in normalised
    form (lower case, digits as 0, no punctuation), removed from the normalised text."""
    pats = [re.compile(p, re.S) for p in PUBLISHER]
    phrases = []
    if BOILER_FILE.exists():
        for line in BOILER_FILE.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                phrases.append(norm_text(line))
    phrases.sort(key=len, reverse=True)
    norm = re.compile(r"(?<!\w)(?:" + "|".join(re.escape(x) for x in phrases) + r")(?!\w)") if phrases else None
    return pats, norm


_PATS = None


def _init():
    global _PATS
    _PATS = load_boiler()


def clean(text, boiler):
    pats, norm = boiler
    t = unicodedata.normalize("NFKC", text)
    for p in pats:
        t = p.sub(" ", t)
    t = QUOTE.sub(lambda m: " " if len(m.group(1).split()) >= 8 else m.group(0), t)
    keep, cite = [], 0
    for s in SENT.split(t):
        if REFSENT.search(s):
            if CITEWORD.search(s):
                cite += max(1, len(re.findall(r"10\.\d{4,9}/|et al", s)))
            continue
        keep.append(s)
    t = " ".join(keep).lower()
    t = re.sub(r"\d", "0", t)
    t = re.sub(r"[^\w\s]|_", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    if norm is not None:
        t = re.sub(r"\s+", " ", norm.sub(" ", t)).strip()
    return t, cite


def shingles(words):
    out = {int.from_bytes(hashlib.blake2b(" ".join(words[i:i + 5]).encode(), digest_size=8, key=b"0").digest(),
                          "little") for i in range(len(words) - 4)}
    return np.array(sorted(out), dtype=np.uint64)


def work(line):
    r = json.loads(line)
    t, cite = clean(r["text"], _PATS)
    words = t.split()
    sh = shingles(words) if len(words) >= MIN_WORDS else None
    sig = hashlib.blake2b(r["signed_name"].lower().encode(), digest_size=8).hexdigest() if r["signed_name"] else ""
    return (r["report_id"], r["corpus"], r["venue"], r["article_id"], r["round"], len(words), cite, sig), sh


def main(pilot):
    suf = "_pilot" if pilot else ""
    files = [DATA / f"reports_plos{suf}.jsonl.gz"] + \
        [DATA / f"reports_{c}.jsonl.gz" for c in ("f1000", "elife") if (DATA / f"reports_{c}.jsonl.gz").exists()]
    metas, arrs, n_all = [], [], 0
    with Pool(30, initializer=_init) as pool:
        for f in files:
            lines = gzip.open(f, "rt").readlines()
            if pilot and "plos" not in f.name:
                lines = lines[:2000]
            n_all += len(lines)
            for meta, sh in pool.imap(work, lines, chunksize=100):
                if sh is not None and len(sh):
                    metas.append(meta)
                    arrs.append(sh)
    indptr = np.zeros(len(arrs) + 1, dtype=np.int64)
    indptr[1:] = np.cumsum([len(a) for a in arrs])
    np.savez(DATA / f"clean{suf}.npz", indptr=indptr, hashes=np.concatenate(arrs))
    with open(DATA / f"clean_meta{suf}.tsv", "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["idx", "report_id", "corpus", "venue", "article_id", "round", "words", "cite_requests",
                    "signed_hash"])
        for i, m in enumerate(metas):
            w.writerow([i, *m])
    by = {}
    for m in metas:
        by[m[1]] = by.get(m[1], 0) + 1
    summary = {"reports_read": n_all, "kept_100_words": len(metas), "kept_by_corpus": by,
               "shingles": int(indptr[-1]), "boilerplate_lines": sum(1 for l in BOILER_FILE.read_text().splitlines()
                                                                     if l.strip() and not l.startswith("#"))
               if BOILER_FILE.exists() else 0}
    (TAB / f"clean{suf}.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary))


if __name__ == "__main__":
    main("--pilot" in sys.argv)
