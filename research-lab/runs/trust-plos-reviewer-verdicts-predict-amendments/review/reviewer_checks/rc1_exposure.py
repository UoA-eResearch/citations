"""Reviewer check 1: independent re-derivation of exposure for the whole cohort, plus structure of the 'final round'.
Own logic: split sub-articles, keep decision letters (not author responses), order by position in the file
(not by title number), split letter text into question blocks on the numbered-question pattern, read
'Reviewer #k: <answer>' lines inside the Q1/Q2 block only.
usage: python3 -I rc1_exposure.py RUN_DIR OUT.csv
"""
import csv, re, sys, zipfile, html
from multiprocessing import Pool
RUN, OUT = sys.argv[1], sys.argv[2]
Z = None
def init():
    global Z; Z = zipfile.ZipFile(RUN + "/data/raw/allofplos.zip")
Q1 = "Is the manuscript technically sound, and do the data support the conclusions?"
Q2 = "Has the statistical analysis been performed appropriately and rigorously?"
def block(txt, q):
    i = txt.find(q)
    if i < 0: return None
    rest = txt[i + len(q):]
    # block ends at next numbered question "N. " followed by capital, found via the row of asterisks
    j = rest.find("*****")
    return rest if j < 0 else rest[:j]
def ans(b):
    out = {}; nores = 0
    for m in re.finditer(r"Reviewer\s*#\s*(\d+)\s*:\s*(\(No Response\)|Yes|No|Partly|I Don[’']t Know|N/A)", b, re.I):
        k, a = m.group(1), m.group(2)
        if a.lower().startswith("(no"): nores += 1; continue
        out.setdefault(k, a.capitalize() if a.lower() in ("yes", "no", "partly") else a)
    return out, nores
def one(doi):
    x = Z.read(doi.split("/")[1] + ".xml").decode("utf-8", "replace")
    parts = re.split(r"(?=<sub-article)", x)[1:]
    L = []
    for p in parts:
        t = re.search(r'article-type="([^"]+)"', p[:400]).group(1)
        title = re.sub(r"<[^>]+>", " ", (re.search(r"<article-title>(.*?)</article-title>", p, re.S) or [0, ""])[1])
        txt = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p)))
        L.append((t, " ".join(title.split()), txt))
    dec = [(t, ti, tx) for t, ti, tx in L if t != "author-comment"]
    rounds = []
    for idx, (t, ti, tx) in enumerate(dec):
        b1 = block(tx, Q1)
        if b1 is None: rounds.append((idx, ti, None, None, 0, 0)); continue
        a1, nr = ans(b1)
        b2 = block(tx, Q2); a2 = ans(b2)[0] if b2 is not None else {}
        rounds.append((idx, ti, a1, a2, nr, tx.count(Q1)))
    withq = [r for r in rounds if r[2]]
    if not withq: return dict(doi=doi, rc_exposure="")
    f = withq[-1]
    exp = int(any(v in ("No", "Partly") for v in f[2].values()) or any(v == "No" for v in f[3].values()))
    dl = [r for r in rounds if re.search(r"decision letter", r[1], re.I)]
    last_dl = dl[-1] if dl else None
    later_q1text = [r for r in rounds if r[0] > f[0] and r[2] is not None]   # later letters with Q1 text but no parsed answer
    n_author = sum(1 for t, _, _ in L if t == "author-comment")
    # author responses after the final-answer letter?
    pos_f = [i for i, (t, ti, tx) in enumerate(L) if t != "author-comment"][f[0]]
    resp_after = sum(1 for i, (t, _, _) in enumerate(L) if i > pos_f and t == "author-comment")
    return dict(doi=doi, rc_exposure=exp, rc_q1="|".join(f"{k}:{v}" for k, v in sorted(f[2].items(), key=lambda kv: int(kv[0]))),
                rc_q2="|".join(f"{k}:{v}" for k, v in sorted(f[3].items(), key=lambda kv: int(kv[0]))),
                final_title=f[1], n_dec_letters=len(dl), final_is_last_dl=int(last_dl is not None and last_dl[0] == f[0]),
                later_q1text_noanswer=len(later_q1text), noresp_in_final=f[4], q1_occurrences=f[5],
                author_resp_after_final=resp_after, n_author_resp=n_author, titles=";".join(t[:1] + ":" + ti for t, ti, _ in L))
if __name__ == "__main__":
    dois = [r["doi"] for r in csv.DictReader(open(RUN + "/data/cohort.csv")) if int(r["final_round"]) >= 0]
    with Pool(16, initializer=init) as p:
        rows = p.map(one, dois, chunksize=200)
    keys = ["doi", "rc_exposure", "rc_q1", "rc_q2", "final_title", "n_dec_letters", "final_is_last_dl", "later_q1text_noanswer",
            "noresp_in_final", "q1_occurrences", "author_resp_after_final", "n_author_resp", "titles"]
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
