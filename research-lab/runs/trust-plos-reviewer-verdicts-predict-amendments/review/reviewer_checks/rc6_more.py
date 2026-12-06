"""Reviewer check 6: (a) what the last decision letter holds when the 'final round' answers are in an earlier letter;
(b) primary with every retraction/EoC that cites peer review censored (broader than S9's keywords); (c) report numbers.
usage: venv/bin/python -I rc6_more.py RUN_DIR"""
import sys, json, re, zipfile, html, numpy as np, pandas as pd
sys.path.insert(0, ".")
from rc2_cox import prep, design, summarize   # the reviewer's own functions
RUN = sys.argv[1]
df = pd.read_csv(RUN + "/data/analysis.csv", keep_default_na=False)
for c in ("exposure", "n_rounds_q", "final_n_reviewers", "n_authors", "e_primary"): df[c] = df[c].astype(int)
df = df.merge(pd.read_csv("cache/struct.csv"), on="doi")
# (a)
z = zipfile.ZipFile(RUN + "/data/raw/allofplos.zip")
s = df[(df.exposure == 1) & (df.final_is_last_dl == 0)].sample(400, random_state=5)
from collections import Counter
c = Counter()
for d in s.doi:
    x = z.read(d.split("/")[1] + ".xml").decode("utf-8", "replace")
    parts = [p for p in re.split(r"(?=<sub-article)", x)[1:]]
    dl = [html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p))) for p in parts
          if re.search(r"<article-title>\s*Decision Letter", p)]
    last = dl[-1]
    c[("has 'Reviewer #' text" if re.search(r"Reviewer\s*#\s*\d", last) else "no reviewer text",
       "Q1 text present" if "technically sound" in last else "no Q1 text",
       "accept wording" if re.search(r"pleased to inform you|has been judged scientifically suitable|accepted for publication", last) else "no accept wording")] += 1
print("(a) last decision letter of 400 exposed articles whose final answers are in an earlier letter:")
for k, v in c.most_common(): print("   ", v, k)
# (b)
pr = json.load(open("cache/pr_first.json"))
ev = pd.read_csv(RUN + "/data/events.csv", keep_default_na=False)
nd = {}
for l in open(RUN + "/data/notices.jsonl"):
    n = json.loads(l); nd[n["notice_doi"]] = n["body"]
PR = re.compile(r"peer[- ]review", re.I)
ev["pr"] = [(k in ("retraction", "eoc")) and bool(PR.search(nd.get(n, ""))) for k, n in zip(ev.kind, ev.notice)]
pub = dict(zip(df.doi, pd.to_datetime(df.pub_date)))
cut = pd.Timestamp("2026-12-05")
t, e = {}, {}
for d, g in ev[ev.kind.isin(["retraction", "eoc", "corr_substantive"])].sort_values("date").groupby("doi"):
    f = g.iloc[0]; t[d] = (pd.Timestamp(f.date) - pub[d]).days + 0.5; e[d] = 0 if f.pr else 1
tt = np.array([t.get(d, (cut - pub[d]).days + 0.5) for d in df.doi]); ee = np.array([e.get(d, 0) for d in df.doi])
strata = (df.journal + "_" + df.pub_date.str[:4]).values
X = design(df, ["exposure"])
print("(b) censor every first retraction/EoC citing peer review: events", ee.sum(), "exposed", ee[df.exposure == 1].sum(), summarize(X.values, prep(tt, ee, strata)))
# S1 with the same censoring
t, e = {}, {}
for d, g in ev[ev.kind.isin(["retraction", "eoc"])].sort_values("date").groupby("doi"):
    f = g.iloc[0]; t[d] = (pd.Timestamp(f.date) - pub[d]).days + 0.5; e[d] = 0 if f.pr else 1
tt = np.array([t.get(d, (cut - pub[d]).days + 0.5) for d in df.doi]); ee = np.array([e.get(d, 0) for d in df.doi])
ok = [c for c in X.columns if c == "exposure" or not (set(np.unique(X[c])) <= {0., 1.} and ((X[c].values * ee).sum() == 0 or ((1 - X[c].values) * ee).sum() == 0))]
print("    S1 same censoring: events", ee.sum(), summarize(X[ok].values, prep(tt, ee, strata)))
# (c)
print("(c) single questionnaire round, exposed vs not:", df.groupby("exposure").n_rounds_q.apply(lambda v: round((v == 1).mean() * 100, 1)).to_dict())
d = (pd.to_datetime(df.accepted, errors="coerce") - pd.to_datetime(df.received, errors="coerce")).dt.days
print("    median review days:", d.groupby(df.exposure).median().to_dict(), "missing/negative", int((d.isna() | (d < 0)).sum()))
print("    2025 pub months in cohort:", df[df.pub_date.str[:4] == "2025"].pub_date.str[:7].value_counts().sort_index().to_dict())
print("    primary events by pub year x exposure:", df.groupby([df.pub_date.str[:4], "exposure"]).e_primary.sum().unstack().to_dict())
print("    exposure prevalence by year:", df.groupby(df.pub_date.str[:4]).exposure.mean().round(3).to_dict())
print("    share final_is_last_dl by year:", df.groupby(df.pub_date.str[:4]).final_is_last_dl.mean().round(3).to_dict())
