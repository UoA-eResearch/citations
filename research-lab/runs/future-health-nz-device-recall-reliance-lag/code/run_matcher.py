"""Run the frozen matcher on a window of NZ actions (plan.md section 0). Writes features and decisions, never a date or lag.

  venv/bin/python -I code/run_matcher.py primary   -> data/primary/candidates.jsonl, data/primary/links.jsonl,
                                                       results/tables/coverage_matcher.json, results/tables/matcher_run.json
  (window "pilot" is accepted too, writing to data/pilot_frozen/)
"""
import hashlib
import json
import pickle
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import match as M  # noqa: E402
from llm_adjudicate import PROMPT, ask, nz_block, os_block  # noqa: E402

sys.path.insert(0, str(M.RUN.parents[1] / "tools"))
from coverage import Coverage  # noqa: E402

WINDOWS = {"primary": ("2016-01-01", "2025-12-31", "primary"), "pilot": ("2012-07-01", "2015-12-31", "pilot_frozen")}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main(window):
    lo, hi, outdir = WINDOWS[window]
    cfg = json.loads((M.RUN / "code" / "matcher_config.json").read_text())
    tf = M.DATA / "pilot" / "tfidf.pkl"
    assert sha(tf) == cfg["tfidf_sha256"], "TF-IDF model differs from the frozen one"
    assert sha(M.RUN / "code" / "firm_aliases.tsv") == cfg["aliases_sha256"], "alias table differs from the frozen one"
    vec = pickle.load(open(tf, "rb"))
    OUT = M.DATA / outdir
    OUT.mkdir(parents=True, exist_ok=True)
    nz = [a for a in M.load("nz") if lo <= a["date"] <= hi]
    tga, fda = M.load("tga"), M.load("fda")
    nzv = [M.nz_view(a) for a in nz]
    tv = [M.os_view(a, "tga") for a in tga]
    fv = [M.os_view(a, "fda") for a in fda]
    pairs = list(M.block(list(zip(nz, nzv)), [("tga", tga, tv), ("fda", fda, fv)], window=cfg["window_days"]))
    NZM = vec.transform([v["issue"] or "" for v in nzv])
    OSM = {"tga": vec.transform([v["reason"] or "" for v in tv]), "fda": vec.transform([v["reason"] or "" for v in fv])}
    rows = []
    for i, s, j in pairs:
        o = (tv if s == "tga" else fv)[j]
        t = float(NZM[i].multiply(OSM[s][j]).sum())
        f = M.features(nzv[i], o, lambda a, b, t=t: t)
        rows.append(dict(nz=nz[i]["id"], src=s, os=(tga if s == "tga" else fda)[j]["id"], **f, decision=M.decide(f, cfg)))
    band = [r for r in rows if r["decision"] == "band"]
    cap_pairs = cfg["llm_call_cap"] // 2
    if len(band) > cap_pairs:  # plan: top 3 band pairs per NZ action per regulator by P go to the LLM; the rest no link
        band.sort(key=lambda r: (r["nz"], r["src"], -r["P"]))
        keep, seen = [], Counter()
        for r in band:
            if seen[(r["nz"], r["src"])] < 3:
                keep.append(r)
                seen[(r["nz"], r["src"])] += 1
        kept = {(r["nz"], r["src"], r["os"]) for r in keep}
        for r in band:
            r["capped"] = (r["nz"], r["src"], r["os"]) not in kept
        band = keep
    nzd = {a["id"]: a for a in nz}
    osd = {"tga": {a["id"]: a for a in tga}, "fda": {a["id"]: a for a in fda}}

    def job(r):
        A, B = nz_block(nzd[r["nz"]]), os_block(osd[r["src"]][r["os"]], r["src"])
        return ask(PROMPT.replace("{A}", A).replace("{B}", B)), ask(PROMPT.replace("{A}", B).replace("{B}", A))

    cov_path = M.RUN / "results" / "tables" / f"coverage_matcher_{window}.json"
    if cov_path.exists():
        cov_path.unlink()
    cov = Coverage(f"matcher LLM band ({window})", cov_path, allowed=())
    with ThreadPoolExecutor(12) as ex:
        answers = list(ex.map(job, band))
    for r, (a1, a2) in zip(band, answers):
        u = f"{r['nz']}|{r['src']}|{r['os']}"
        cov.attempt(u)
        r["llm_nz_first"], r["llm_os_first"] = a1, a2
        if "ERROR" in (a1, a2):
            cov.drop(u, "LLM call failed after 3 tries (treated as no link)")
        else:
            cov.ok(u)
    cov.save()
    floor = cfg["llm_evidence_floor"]
    for r in rows:
        if r["decision"] == "rule_link":
            r["link"], r["link_kind"] = 1, "rule"
        elif r["decision"] == "band" and r.get("llm_nz_first") == "SAME" and r.get("llm_os_first") == "SAME":
            ok = r["T"] >= floor["T"] or r["P"] >= floor["P"] or r["I"] >= floor["I"]
            r["link"], r["link_kind"] = (1, "llm") if ok else (0, "llm_same_below_floor")
        else:
            r["link"], r["link_kind"] = 0, ("capped" if r.get("capped") else r["decision"])
    with open(OUT / "candidates.jsonl", "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    with open(OUT / "links.jsonl", "w") as fh:
        for r in rows:
            if r["link"]:
                fh.write(json.dumps(dict(nz=r["nz"], src=r["src"], os=r["os"], kind=r["link_kind"])) + "\n")
    linked = {r["nz"] for r in rows if r["link"]}
    summ = dict(window=window, nz_actions=len(nz), candidate_pairs=len(rows), nz_with_candidates=len({r["nz"] for r in rows}),
                decisions=dict(Counter(r["decision"] for r in rows)), band_sent_to_llm=len(band),
                band_capped=sum(1 for r in rows if r.get("capped")),
                llm_answers=dict(Counter(f"{r.get('llm_nz_first')}/{r.get('llm_os_first')}" for r in rows if r["decision"] == "band" and not r.get("capped"))),
                link_kinds=dict(Counter(r["link_kind"] for r in rows)), links=sum(r["link"] for r in rows),
                nz_actions_linked=len(linked), config=cfg)
    (M.RUN / "results" / "tables" / f"matcher_run_{window}.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps({k: v for k, v in summ.items() if k != "config"}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
