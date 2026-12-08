"""G4/G7 validation of the check states (plan section 5; leakage rules in section 4).

  venv/bin/python -I code/validation.py sample                  -> data/validation/sample.tsv (300 pointers, seeded)
  /mnt/citations/impact/.venv/bin/python -I code/validation.py capture   -> data/validation/evidence/<vid>.json
  venv/bin/python -I code/validation.py packets                 -> data/validation/packet_{A,B}_<n>.md, key.tsv
  venv/bin/python -I code/validation.py score                   -> results/tables/g7_validation.json

Sample: confirmatory in-scope pointers from the RO and DOI groups, in four strata (RO-OK, RO-FAIL, DOI-OK, DOI-FAIL;
FAIL = F1 state before the successor search), 75 each, or all if fewer. Seed 20261206.
Capture: an independent route, a headless browser visit to the pointer as printed (keys used but redacted in what is
stored), not the API calls the checker used; records the final URL, HTTP status, visible text (first 2,500
characters) and the visible download links. DOI pointers are visited at https://doi.org/<doi>.
Labellers see the evidence only: no pipeline state, no group. Options are shuffled per item and per labeller; 10% of
items are repeated at the end of the packet with the option order reversed (order-swap probe).
"""
import csv
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
D = RUN / "data"
V = D / "validation"
SEED = 20261206
PER = 75
OPTIONS = {
    "A": "A public record: at least one data file can be downloaded by anyone",
    "B": "Files can be seen or downloaded through this link, but the record is private / not publicly listed",
    "C": "Not found: the page or record does not exist, was deleted, or the identifier does not resolve",
    "D": "The record exists, but it offers no downloadable file (metadata only, embargoed, restricted)",
    "E": "Only a login page or an access-denied message is shown",
    "F": "Cannot tell from this evidence",
}
STATE2OPT = {"OK_PUBLIC": "A", "OK_KEY_ONLY": "B", "FAIL_GONE": "C", "FAIL_EMPTY": "D", "FAIL_AUTH": "E"}
FAILS = ("FAIL_GONE", "FAIL_EMPTY", "FAIL_AUTH")


def sample():
    priv = {(r["pmcid"], r["repo"], r["form"], r["target"], r["key_sha"]): r
            for r in csv.DictReader(open(D / "pointers_private.tsv", encoding="utf-8"), delimiter="\t")}
    rows = list(csv.DictReader(open(RUN / "results" / "tables" / "pointers_checked.csv", encoding="utf-8")))
    arts = {r["pmcid"]: r for r in csv.DictReader(open(D / "articles.tsv", encoding="utf-8"), delimiter="\t")}
    pool = {"RO-OK": [], "RO-FAIL": [], "DOI-OK": [], "DOI-FAIL": []}
    for r in rows:
        if r["in_scope"] != "1" or r["state"] in ("NOT_REACHED", "UNVERIFIABLE"):
            continue
        if r["group"] == "RO" and r["form"] == "RO":
            g = "RO"
        elif r["group"] == "DOI" and r["form"] == "DOI" and r["repo"] in arts[r["pmcid"]]["repos"].split(","):
            g = "DOI"
        else:
            continue
        pool[f"{g}-{'FAIL' if r['state'] in FAILS else 'OK'}"].append(r)
    rng = random.Random(SEED)
    V.mkdir(parents=True, exist_ok=True)
    out = []
    for k in sorted(pool):
        ps = sorted(pool[k], key=lambda r: (r["pmcid"], r["target"], r["key_sha"]))
        rng.shuffle(ps)
        for r in ps[:PER]:
            p = priv[(r["pmcid"], r["repo"], r["form"], r["target"], r["key_sha"])]
            out.append(dict(stratum=k, pmcid=r["pmcid"], repo=r["repo"], form=r["form"], target=r["target"],
                            key_sha=r["key_sha"], state=r["state"], pool=len(ps), raw_url=p["raw_url"], key=p["key"]))
    rng.shuffle(out)
    with open(V / "sample.tsv", "w", encoding="utf-8") as fh:
        keys = list(out[0].keys())
        fh.write("vid\t" + "\t".join(keys) + "\n")
        for i, r in enumerate(out, 1):
            fh.write(f"v{i:03d}\t" + "\t".join(str(r[k]) for k in keys) + "\n")
    print(Counter(r["stratum"] for r in out), {k: len(v) for k, v in pool.items()})


def visit_url(r):
    if r["form"] == "DOI":
        t = r["target"].split(":", 1)[1]
        doi = {"zenodo": f"10.5281/zenodo.{t}", "figshare": f"10.6084/m9.figshare.{t}", "dryad": t,
               "osf": f"10.17605/OSF.IO/{t.upper()}", "mendeley": f"10.17632/{t}"}[r["repo"]]
        return "https://doi.org/" + doi
    u = r["raw_url"]
    return u if u.startswith("http") else "https://" + u


def capture():
    """D10: load to DOMContentLoaded, then wait up to 20 s for network idle (pages that keep a connection open never
    reach it) and capture what loaded. CAPTURE_SHARD="i/n" visits every n-th item from i (parallel shards)."""
    import os
    from playwright.sync_api import sync_playwright
    rows = list(csv.DictReader(open(V / "sample.tsv", encoding="utf-8"), delimiter="\t"))
    if os.environ.get("CAPTURE_SHARD"):
        i, n = map(int, os.environ["CAPTURE_SHARD"].split("/"))
        rows = [r for j, r in enumerate(rows) if j % n == i]
    ev_dir = V / "evidence"
    ev_dir.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        pg = b.new_page(user_agent="Mozilla/5.0 (X11; Linux x86_64) research-lab (open-data study)")
        for r in rows:
            f = ev_dir / f"{r['vid']}.json"
            if f.exists():
                continue
            url, key = visit_url(r), r["key"]
            red = (lambda s: s.replace(key, "<key>") if key and s else s)
            try:
                resp = pg.goto(url, wait_until="domcontentloaded", timeout=60000)
                try:
                    pg.wait_for_load_state("networkidle", timeout=20000)
                except Exception:  # noqa: BLE001  (D10: capture what loaded)
                    pass
                pg.wait_for_timeout(4000)
                text = " ".join(pg.inner_text("body").split())[:2500]
                links = pg.eval_on_selector_all("a", "els => els.map(e => [e.innerText.trim().slice(0,60), e.href])")
                dl = [(t, h) for t, h in links if re.search(r"download|ndownloader|/files/|file_stream|\.zip|\.csv", (t + " " + h), re.I)][:15]
                ev = dict(visited=red(url).split("?")[0] + ("?<query>" if "?" in url else ""), status=resp.status if resp else None,
                          final_url=red(pg.url), title=red(pg.title()), text=red(text),
                          download_links=[[red(t), red(h)] for t, h in dl])
            except Exception as e:  # noqa: BLE001
                ev = dict(visited=red(url).split("?")[0], error=f"{type(e).__name__}: {str(e)[:150]}")
            f.write_text(json.dumps(ev, ensure_ascii=False))
            print(r["vid"], ev.get("status"), flush=True)
        b.close()


def packets():
    rows = list(csv.DictReader(open(V / "sample.tsv", encoding="utf-8"), delimiter="\t"))
    for lab, seed in (("A", SEED + 1), ("B", SEED + 2)):
        rng = random.Random(seed)
        items = rows[:]
        rng.shuffle(items)
        swap = rng.sample(items, max(1, len(items) // 10))
        orders = {}
        chunks = [items[i:i + 75] for i in range(0, len(items), 75)]
        for ci, ch in enumerate(chunks, 1):
            lines = [f"# Validation packet {lab}-{ci}",
                     "",
                     "Each item shows what a web browser saw when it followed a link printed in a research article's "
                     "data-availability statement (keys are shown as <key>). Choose the ONE option that best "
                     "describes it. Answer as `item_id<TAB>letter`, one line per item, nothing else.",
                     ""]
            reps = [r for r in swap if r in ch]
            for rr, r in enumerate(ch + reps):
                ev = json.loads((V / "evidence" / f"{r['vid']}.json").read_text())
                letters = sorted(OPTIONS)
                if rr >= len(ch):   # order-swap probe: the same item with options reversed
                    iid = f"{r['vid']}r"
                    order = list(reversed(orders[r["vid"]]))
                else:
                    iid = r["vid"]
                    order = letters[:-1]
                    rng.shuffle(order)
                    order += ["F"]
                    orders[r["vid"]] = order
                shown = {chr(97 + i): o for i, o in enumerate(order)}
                lines.append(f"## {iid}")
                lines.append("```")
                lines.append(json.dumps(ev, ensure_ascii=False, indent=0)[:3200])
                lines.append("```")
                for k, o in shown.items():
                    lines.append(f"- ({k}) {OPTIONS[o]}")
                lines.append("")
                with open(V / f"key_{lab}.tsv", "a", encoding="utf-8") as fh:
                    fh.write(f"{iid}\t" + "".join(shown[k] for k in sorted(shown)) + "\n")
            (V / f"packet_{lab}_{ci}.md").write_text("\n".join(lines))
    print("packets written")


def score():
    import math
    rows = {r["vid"]: r for r in csv.DictReader(open(V / "sample.tsv", encoding="utf-8"), delimiter="\t")}
    labs = {}
    for lab in ("A", "B"):
        key = {}
        for l in open(V / f"key_{lab}.tsv"):
            iid, order = l.rstrip("\n").split("\t")
            key[iid] = {chr(97 + i): o for i, o in enumerate(order)}
        ans = {}
        for f in sorted(V.glob(f"labels_{lab}_*.tsv")):
            for l in open(f):
                if "\t" in l:
                    iid, a = l.strip().split("\t")[:2]
                    a = a.strip().strip("()").lower()
                    if iid in key and a in key[iid]:
                        ans[iid] = key[iid][a]
        labs[lab] = ans
    out = {}
    for lab, ans in labs.items():
        sw = [i for i in ans if i.endswith("r")]
        out[f"order_swap_agreement_{lab}"] = (sum(ans[i] == ans.get(i[:-1]) for i in sw), len(sw))
    agree, final = 0, {}
    both = [v for v in rows if v in labs["A"] and v in labs["B"]]
    for v in both:
        a, b = labs["A"][v], labs["B"][v]
        ok_a = labs["A"].get(v + "r", a) == a
        ok_b = labs["B"].get(v + "r", b) == b
        if a == b and ok_a and ok_b and a != "F":
            final[v] = a
            agree += 1
    cats = sorted(OPTIONS)
    po = sum(labs["A"][v] == labs["B"][v] for v in both) / len(both) if both else None
    pa = Counter(labs["A"][v] for v in both)
    pb = Counter(labs["B"][v] for v in both)
    pe = sum(pa[c] * pb[c] for c in cats) / len(both) ** 2 if both else None
    out["labeller_agreement"] = po
    out["kappa"] = (po - pe) / (1 - pe) if both and pe < 1 else None
    out["usable_items"] = len(final)
    conf = Counter((STATE2OPT[rows[v]["state"]], final[v]) for v in final)
    out["confusion_pipeline_vs_label"] = {f"{a}->{b}": n for (a, b), n in sorted(conf.items())}

    def prec(sel):
        n = len(sel)
        k = sum(1 for v in sel if (rows[v]["state"] in FAILS) == (final[v] in ("C", "D", "E")))
        if not n:
            return None
        z, p = 1.96, k / n
        d = 1 + z * z / n
        c = (p + z * z / (2 * n)) / d
        h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
        return dict(k=k, n=n, precision=p, lo=c - h, hi=c + h)
    for s in ("RO-FAIL", "RO-OK", "DOI-FAIL", "DOI-OK"):
        out[f"agreement_fail_vs_ok_{s}"] = prec([v for v in final if rows[v]["stratum"] == s])
    out["exact_state_agreement"] = sum(STATE2OPT[rows[v]["state"]] == final[v] for v in final)
    (RUN / "results" / "tables" / "g7_validation.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"sample": sample, "capture": capture, "packets": packets, "score": score}[sys.argv[1]]()
