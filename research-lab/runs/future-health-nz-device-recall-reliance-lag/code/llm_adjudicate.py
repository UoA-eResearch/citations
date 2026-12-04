"""LLM adjudication of candidate pairs (plan.md section 0, step 5). Each pair is judged in both orders (order-swap
probe); the record shown first is NZ in one order and overseas in the other. No dates, IDs or file names are shown.

  venv/bin/python -I code/llm_adjudicate.py IN_PAIRS.jsonl OUT.jsonl   (IN rows: nz, src, os)
"""
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import match as M  # noqa: E402

PROMPT = (Path(__file__).resolve().parent / "adjudicate_prompt.txt").read_text()
URL = "http://localhost:8000/v1/chat/completions"


def clip(s, n):
    s = " ".join((s or "").split())
    return s if len(s) <= n else s[:n] + " ..."


def nz_block(a):
    lines = [f"Firm(s): {clip('; '.join(sorted({p.get('manufacturer', '') for p in a['products']} - {''})), 200)}"]
    for p in a["products"][:6]:
        lines.append("Product: " + clip(" | ".join(x for x in (p.get("brand", ""), p.get("model", ""),
                                                             ("affected: " + p["affected"]) if p.get("affected") else "",
                                                             ("software: " + p["software"]) if p.get("software") else "") if x), 300))
    lines.append("Problem: " + clip(a["issue"], 900))
    return "\n".join(lines)


def os_block(a, src):
    lines = [f"Firm(s): {clip('; '.join(a['firm']), 200)}"]
    for p in a["products"][:6]:
        lines.append("Product: " + clip(p, 300))
    if src == "fda" and a.get("code_info"):
        lines.append("Codes: " + clip(" ; ".join(a["code_info"][:3]), 300))
    lines.append("Problem: " + clip(a["reason"], 900))
    return "\n".join(lines)


def ask(prompt, tries=3):
    body = json.dumps({"model": "nemotron_3_nano_omni", "messages": [{"role": "user", "content": prompt}], "temperature": 0,
                       "max_tokens": 4, "chat_template_kwargs": {"enable_thinking": False}}).encode()
    for k in range(tries):
        try:
            req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=120) as r:
                t = json.loads(r.read())["choices"][0]["message"]["content"].strip().upper()
            if t.startswith("SAME"):
                return "SAME"
            if t.startswith("DIFF"):
                return "DIFFERENT"
        except Exception:  # noqa: BLE001
            time.sleep(2 * (k + 1))
    return "ERROR"


def main(inp, out):
    nz = {a["id"]: a for a in M.load("nz")}
    os_ = {"tga": {a["id"]: a for a in M.load("tga")}, "fda": {a["id"]: a for a in M.load("fda")}}
    rows = [json.loads(line) for line in open(inp)]
    done = {}
    if Path(out).exists():
        for line in open(out):
            r = json.loads(line)
            done[(r["nz"], r["src"], r["os"])] = r
    todo = [r for r in rows if (r["nz"], r["src"], r["os"]) not in done]

    def job(r):
        A, B = nz_block(nz[r["nz"]]), os_block(os_[r["src"]][r["os"]], r["src"])
        a1 = ask(PROMPT.replace("{A}", A).replace("{B}", B))
        a2 = ask(PROMPT.replace("{A}", B).replace("{B}", A))
        return dict(nz=r["nz"], src=r["src"], os=r["os"], nz_first=a1, os_first=a2)

    t0 = time.time()
    with open(out, "a") as fh, ThreadPoolExecutor(12) as ex:
        for k, res in enumerate(ex.map(job, todo), 1):
            fh.write(json.dumps(res) + "\n")
            if k % 500 == 0:
                fh.flush()
                print(f"{k}/{len(todo)} pairs, {k / (time.time() - t0):.1f} pairs/s", flush=True)
    print(f"done {len(todo)} pairs in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
