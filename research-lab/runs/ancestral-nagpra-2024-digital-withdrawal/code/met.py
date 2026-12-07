"""S3, the Met (plan section 3): record removal, Is Public Domain True -> False, Gallery Number cleared, A against B.

Usage:
  python -I code/met.py versions REPO.git          # list MetObjects.csv versions, choose test and placebo pairs
  python -I code/met.py fetch REPO.git OUTDIR      # download the four chosen versions (Git LFS media URLs)
  python -I code/met.py analyse OUTDIR             # write results/tables/met_s3.json

Test pair: the June 2023 version and the first version from October 2026. Placebo pair: among pre-2023 versions,
pairs whose length is within 30 days of the test length; the one ending latest (ties: closest length).
"""
import csv
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lexicon  # noqa: E402

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "research-lab (open-data study)"
OUT_DEPT = re.compile(r"^(photographs|drawings and prints)$", re.I)


def versions(repo):
    out = subprocess.run(["git", "--git-dir", repo, "log", "--format=%H %cs", "--", "MetObjects.csv"],
                         capture_output=True, check=True, text=True).stdout.split("\n")
    vs = sorted([(d, h) for h, d in (l.split() for l in out if l.strip())])
    test0 = max((v for v in vs if v[0].startswith("2023-06")), default=None)
    test1 = min((v for v in vs if v[0] >= "2026-10-01"), default=None)
    L = (dt.date.fromisoformat(test1[0]) - dt.date.fromisoformat(test0[0])).days
    pre = [v for v in vs if v[0] < "2023-01-01"]
    cands = []
    for i, a in enumerate(pre):
        for b in pre[i + 1:]:
            ln = (dt.date.fromisoformat(b[0]) - dt.date.fromisoformat(a[0])).days
            if abs(ln - L) <= 30:
                cands.append((b[0], -abs(ln - L), a, b, ln))
    cands.sort()
    plac = cands[-1] if cands else None
    return {"test": [test0, test1], "test_days": L,
            "placebo": [plac[2], plac[3]] if plac else None, "placebo_days": plac[4] if plac else None,
            "n_versions": len(vs)}


def fetch(repo, outdir):
    v = versions(repo)
    os.makedirs(outdir, exist_ok=True)
    got = {}
    for d, h in v["test"] + (v["placebo"] or []):
        path = os.path.join(outdir, f"MetObjects_{d}.csv")
        if not os.path.exists(path):
            url = f"https://media.githubusercontent.com/media/metmuseum/openaccess/{h}/MetObjects.csv"
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=600) as r, open(path + ".part", "wb") as f:
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
            os.replace(path + ".part", path)
        ptr = subprocess.run(["git", "--git-dir", repo, "show", f"{h}:MetObjects.csv"], capture_output=True,
                             check=True, text=True).stdout
        oid = re.search(r"oid sha256:([0-9a-f]{64})", ptr)
        sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
        if oid and oid.group(1) != sha:
            raise SystemExit(f"LFS oid mismatch for {d}")
        got[d] = {"commit": h, "sha256": sha, "lfs_oid_matches": bool(oid)}
    json.dump({"versions": v, "files": got}, open(os.path.join(outdir, "met_versions.json"), "w"), indent=1)
    print(json.dumps(got, indent=1))


def load(path):
    csv.field_size_limit(1 << 27)
    out = {}
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as f:
        for r in csv.DictReader(f):
            g = lambda k: (r.get(k) or "").strip()  # noqa: E731
            oid = g("Object ID")
            if not oid:
                continue
            out[oid] = {"pd": g("Is Public Domain").lower() == "true", "gallery": g("Gallery Number") != "",
                        "dept": g("Department"),
                        "culture": " | ".join(x for x in (g("Culture"), g("Artist Display Name"), g("Artist Nationality")) if x),
                        "place": " | ".join(x for x in (g("Country"), g("Region"), g("Subregion"), g("State"), g("County"), g("City")) if x),
                        "text": " | ".join(x for x in (g("Title"), g("Object Name"), g("Classification"), g("Period")) if x)}
    return out


def window(p0, p1):
    a, b = load(p0), load(p1)
    res = {k: {"n": 0, "removed": 0, "pd_flip_n": 0, "pd_flip": 0, "gal_n": 0, "gal_cleared": 0} for k in "AB"}
    for oid, r in a.items():
        if OUT_DEPT.match(r["dept"]):
            continue
        c, _ = lexicon.classify(r["culture"], "", r["place"], r["text"], r["dept"])
        if c not in ("A", "B"):
            continue
        s = res[c]; s["n"] += 1
        r1 = b.get(oid)
        if r1 is None:
            s["removed"] += 1
            continue
        if r["pd"]:
            s["pd_flip_n"] += 1; s["pd_flip"] += int(not r1["pd"])
        if r["gallery"]:
            s["gal_n"] += 1; s["gal_cleared"] += int(not r1["gallery"])
    return res


def analyse(outdir):
    meta = json.load(open(os.path.join(outdir, "met_versions.json")))
    v = meta["versions"]
    p = lambda d: os.path.join(outdir, f"MetObjects_{d}.csv")  # noqa: E731
    T = window(p(v["test"][0][0]), p(v["test"][1][0]))
    P = window(p(v["placebo"][0][0]), p(v["placebo"][1][0])) if v["placebo"] else None
    def rates(w):
        return {k: {"removed": w[k]["removed"] / w[k]["n"] if w[k]["n"] else None,
                    "pd_flip": w[k]["pd_flip"] / w[k]["pd_flip_n"] if w[k]["pd_flip_n"] else None,
                    "gallery_cleared": w[k]["gal_cleared"] / w[k]["gal_n"] if w[k]["gal_n"] else None} for k in "AB"}
    out = {"versions": v, "counts": {"T": T, "P": P}, "rates": {"T": rates(T), "P": rates(P) if P else None}}
    dd = {}
    for o in ("removed", "pd_flip", "gallery_cleared"):
        rt, rp = out["rates"]["T"], out["rates"]["P"]
        try:
            dd[o] = (rt["A"][o] - rt["B"][o]) - ((rp["A"][o] - rp["B"][o]) if rp else 0)
        except TypeError:
            dd[o] = None
    out["DD_A_minus_B_net_of_placebo"] = dd
    json.dump(out, open(os.path.join(RUN, "results", "tables", "met_s3.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "versions":
        print(json.dumps(versions(sys.argv[2]), indent=1))
    elif cmd == "fetch":
        fetch(sys.argv[2], sys.argv[3])
    elif cmd == "analyse":
        analyse(sys.argv[2])
