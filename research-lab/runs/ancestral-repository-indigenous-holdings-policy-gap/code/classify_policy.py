"""Policy classifier (plan section 2.5): Qwen3-32B-AWQ under vLLM, temperature 0, thinking off, JSON-schema output.

  python3 -I code/classify_policy.py packets           -> data/policy_input/<key>.txt (the exact text the model sees)
  python3 -I code/classify_policy.py run [--port 8004] -> data/policy_labels/<key>.json,
                                                          results/tables/policy_labels.tsv (key, class, mechanisms,
                                                          raw class, fallback; no quotes)

Only repositories in state "classified" (crawl.py) are sent. The model never sees holdings counts or dataset text.

Input text: the repository's fetched pages (policyURL pages, then one-hop pages, then the homepage), split into
paragraphs, exact duplicates dropped; paragraphs containing a KEY_RE word come first, in page order, then the rest;
capped at 12,000 words.

Quote verification (as in the lab's PLOS inclusivity study): NFKC, lower case, quote marks and whitespace normalised;
every ellipsis-separated fragment of >= 4 characters must be in the input text, >= 15 characters in total.
Each evidence quote is tagged by the model as supporting "commitment" or "mention".
  - commitment with no verified commitment quote -> mention if a mention quote verifies, else none (fallback)
  - mention with no verified quote (of either tag) -> none (fallback)
Invalid JSON is retried once; a second failure is a recorded drop.
"""
import hashlib
import json
import re
import sys
import time
import unicodedata
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
DATA, TAB = RUN / "data", RUN / "results" / "tables"
MODEL = "qwen3-32b-awq"
MAX_WORDS = 12000
# Priority paragraphs: KEY_NO_CARE (case-insensitive) or the upper-case word CARE.
CARE_RE = re.compile(r"\bCARE\b")
KEY_NO_CARE = re.compile(r"indigenous|first nations|aboriginal|m[aā]ori|\btrib(?:al|e|es)\b|local ?contexts|"
                         r"sovereign|cultural|sacred|community consent", re.I)

SYSTEM = ("You are a careful research assistant reading the public policy pages of research data repositories for a "
          "study of Indigenous data governance. Answer only from the text given. Return JSON only.")
USER = """Below is text from the public web pages (policies, terms, deposit and collection pages) of one research
data repository. Decide whether the repository publicly commits to a mechanism for governing data about Indigenous
peoples.

- "commitment": the text states at least one of these mechanisms, as the repository's own policy or practice:
  CARE  - the repository adheres to, implements or follows the CARE Principles for Indigenous Data Governance;
  consent - access to or deposit of Indigenous data requires the consent or approval of the community or people
            concerned, or access conditions are set with them;
  protocol review - deposits or access requests involving Indigenous data are reviewed against cultural protocols or
            by an Indigenous or community advisory body;
  Local Contexts - the repository supports, displays or applies Local Contexts Traditional Knowledge or Biocultural
            Labels or Notices;
  governance policy - the repository has an Indigenous data governance or sovereignty policy that says how such
            deposits are handled.
- "mention": Indigenous peoples, Indigenous data, Indigenous data sovereignty, the CARE Principles or Local Contexts are
  mentioned, but no mechanism of the repository's own is stated (e.g. a link in a list of resources, a news item, a
  general statement of respect, or advice that depositors should consider CARE).
- "none": none of these are mentioned. A general sensitive-data or restricted-access policy that does not mention
  Indigenous peoples, cultural protocols, CARE or Local Contexts is "none".

Give up to 3 evidence quotes copied exactly from the text (each at most 60 words), each tagged "commitment" or
"mention". For "none" give an empty list.

TEXT:
{text}

Return {{"class": "commitment" | "mention" | "none", "mechanisms": [zero or more of "CARE", "consent",
"protocol review", "Local Contexts", "governance policy"], "evidence": [{{"quote": "...", "supports": "commitment" |
"mention"}}]}}."""
SCHEMA = {"type": "object", "properties": {
    "class": {"type": "string", "enum": ["commitment", "mention", "none"]},
    "mechanisms": {"type": "array", "maxItems": 5, "items": {"type": "string", "enum": [
        "CARE", "consent", "protocol review", "Local Contexts", "governance policy"]}},
    "evidence": {"type": "array", "maxItems": 3, "items": {"type": "object", "properties": {
        "quote": {"type": "string", "maxLength": 600},
        "supports": {"type": "string", "enum": ["commitment", "mention"]}}, "required": ["quote", "supports"]}}},
    "required": ["class", "mechanisms", "evidence"]}

ELLIPSIS = re.compile(r"\[\s*(?:\.\.\.|…)\s*\]|\.\.\.|…")


def prompt_sha():
    return hashlib.sha256((SYSTEM + USER + json.dumps(SCHEMA) + str(MAX_WORDS)).encode()).hexdigest()


def norm(s):
    s = unicodedata.normalize("NFKC", s).lower()
    s = re.sub(r"[‘’‚‛“”„«»'\"`´]", "", s)
    s = re.sub(r"[‐-―−]", "-", s)
    s = re.sub(r"\s+([,.;:!?])", r"\1", s)
    return re.sub(r"\s+", " ", s).strip()


def quote_ok(q, text_norm):
    frags = [norm(f).strip(" .,;:") for f in ELLIPSIS.split(q or "")]
    frags = [f for f in frags if len(f) >= 4]
    return sum(len(f) for f in frags) >= 15 and all(f in text_norm for f in frags)


def is_key(p):
    return bool(KEY_NO_CARE.search(p) or CARE_RE.search(p))


def dirname(key):
    return key.replace(":", "_").replace("/", "_")


def build_text(key):
    d = DATA / "policy" / dirname(key)
    pages = [json.loads(l) for l in open(d / "pages.jsonl")]
    order = {"policyURL": 0, "hop": 1, "homepage": 2}
    paras, seen = [], set()
    for p in sorted((p for p in pages if p["status"] == "ok"), key=lambda p: order.get(p["kind"], 3)):
        for para in re.split(r"\n\s*\n", (d / f"{p['sha256']}.txt").read_text()):
            para = " ".join(para.split())
            if len(para) < 3 or para in seen:
                continue
            seen.add(para)
            paras.append(para)
    ordered = [p for p in paras if is_key(p)] + [p for p in paras if not is_key(p)]
    out, n = [], 0
    for p in ordered:
        w = p.split()
        if n + len(w) > MAX_WORDS:
            out.append(" ".join(w[:MAX_WORDS - n]))
            break
        out.append(p)
        n += len(w)
    return "\n\n".join(out)


def classified_keys():
    keys = []
    for l in list(open(TAB / "repo_fetch_state.tsv"))[1:]:
        k, st = l.rstrip("\n").split("\t")[:2]
        if st == "classified":
            keys.append(k)
    return keys


def packets():
    out = DATA / "policy_input"
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    for k in classified_keys():
        (out / f"{dirname(k)}.txt").write_text(build_text(k))
        n += 1
    print("packets", n, flush=True)


def call(port, user):
    body = {"model": MODEL, "temperature": 0, "max_tokens": 900,
            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}],
            "response_format": {"type": "json_schema", "json_schema": {"name": "out", "schema": SCHEMA}},
            "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as r:
        return json.load(r)["choices"][0]["message"]["content"]


def ask(port, user):
    err = None
    for _ in range(2):
        try:
            return json.loads(call(port, user)), None
        except json.JSONDecodeError:
            err = "invalid JSON"
        except Exception as e:  # noqa: BLE001
            err = f"error {type(e).__name__}"
            time.sleep(10)
    return None, err


def verify(j, text):
    tn = norm(text)
    ev = [dict(e, ok=quote_ok(e["quote"], tn)) for e in j.get("evidence", [])]
    raw, cls, fb = j["class"], j["class"], ""
    if raw == "commitment" and not any(e["ok"] and e["supports"] == "commitment" for e in ev):
        cls = "mention" if any(e["ok"] for e in ev) else "none"
        fb = "commitment quote not verified"
    elif raw == "mention" and not any(e["ok"] for e in ev):
        cls, fb = "none", "mention quote not verified"
    return cls, fb, ev


def run():
    port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8004
    out = DATA / "policy_labels"
    out.mkdir(parents=True, exist_ok=True)

    def one(k):
        f = out / f"{dirname(k)}.json"
        if f.exists():
            return json.loads(f.read_text())
        text = (DATA / "policy_input" / f"{dirname(k)}.txt").read_text()
        if not text.strip():
            rec = {"key": k, "class": "none", "raw": None, "mechanisms": [], "evidence": [], "fallback": "empty text",
                   "error": None}
        else:
            j, err = ask(port, USER.format(text=text))
            if j is None:
                rec = {"key": k, "class": None, "raw": None, "mechanisms": [], "evidence": [], "fallback": "",
                       "error": err}
            else:
                cls, fb, ev = verify(j, text)
                rec = {"key": k, "class": cls, "raw": j["class"], "mechanisms": j.get("mechanisms", []),
                       "evidence": ev, "fallback": fb, "error": None}
        rec["prompt_sha"] = prompt_sha()
        f.write_text(json.dumps(rec, ensure_ascii=False))
        return rec

    with ThreadPoolExecutor(32) as ex:
        res = list(ex.map(one, classified_keys()))
    with open(TAB / "policy_labels.tsv", "w") as fh:
        fh.write("key\tclass\traw\tmechanisms\tfallback\terror\n")
        for r in sorted(res, key=lambda r: r["key"]):
            fh.write(f"{r['key']}\t{r['class'] or ''}\t{r['raw'] or ''}\t{';'.join(r['mechanisms'])}\t"
                     f"{r['fallback']}\t{r['error'] or ''}\n")
    c = {}
    for r in res:
        c[r["class"] or "DROP"] = c.get(r["class"] or "DROP", 0) + 1
    print("policy", len(res), c, "prompt", prompt_sha()[:12], flush=True)


if __name__ == "__main__":
    {"packets": packets, "run": run}[sys.argv[1]]()
