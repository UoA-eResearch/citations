"""Local-LLM classification (plan 2.4) against a vLLM OpenAI-compatible server.

  venv/bin/python -I code/classify.py [--pilot] [--port 8003] [--limit N] [--tag SUFFIX]
      -> data/labels[_pilot]/<PMCID>.json (model JSON, quotes, verification; git-ignored)
         results/tables/labels[_pilot].tsv (ids and labels only, no quotes)

Prompt 1 (eligibility) on every research article; prompt 2 (outcomes) on indigenous_focus and variable_only articles.
Temperature 0, thinking off, JSON schema output. Invalid JSON is retried once; a second failure drops the article.
A "yes" counts only if its quote is found in the outcome text after normalisation (plan 2.4; D1, D2); otherwise it
becomes "no" with fallback reason "quote not found". A community_approval "yes" also needs an approval-type word in
its quote (APPROVAL_RE, D2); otherwise it becomes "no" with fallback reason "no approval word in quote".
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
DATA = RUN / "data"
TAB = RUN / "results" / "tables"
MODEL = "qwen3-32b-awq"

SYSTEM = ("You are a careful research assistant classifying published research articles for a study about how "
          "research with Indigenous peoples is reported. Some words in the text are replaced by [MASKED]; ignore "
          "them. Answer only from the text given. Return JSON only.")

P1 = """Classify this article.

focus: choose one
- "indigenous_focus": Indigenous people are the study population, a community partner, or a main comparison group;
  or the research is conducted on Indigenous lands or territories; or it uses Indigenous knowledge or Indigenous
  data as a main subject. (Indigenous peoples include, for example, Aboriginal and Torres Strait Islander peoples,
  Maori, First Nations, Inuit, Metis, American Indian and Alaska Native peoples, Native Hawaiians, Sami, Adivasi,
  Orang Asli, and Indigenous peoples of Latin America, Africa and Asia.)
- "variable_only": Indigenous status appears only as one demographic variable or one subgroup among others, in a
  study that is not about Indigenous peoples.
- "not_indigenous": the word "indigenous" (or a similar term) does not refer to Indigenous peoples, for example
  indigenous species, plants, microbes, breeds or "local" populations in a non-ethnic sense; or Indigenous peoples
  are only mentioned in passing (background, citations).

region: the region of the Indigenous population(s) studied, one of "Australia", "New Zealand", "Canada",
"United States", "Latin America and Caribbean", "Nordic and Arctic Europe", "Asia", "Africa", "Pacific (other)",
"Multiple", "Unclear". Use the country where the Indigenous people live (for example Inuit in Canada -> "Canada";
Alaska Native peoples -> "United States"; Sami and Greenlandic Inuit -> "Nordic and Arctic Europe"). Use "Unclear"
if focus is "not_indigenous".

reason: one short sentence.

TEXT:
"""

P2 = """This article reports research involving Indigenous peoples. Read the text and answer in four steps.

Step 1. approving_bodies: list every body that the text says approved, permitted, licensed, endorsed or formally
supported this research or its publication: ethics committees, review boards, research committees, councils,
governments, organisations, communities or their leaders. Use the name as written. For each, set indigenous_body to
true if it is an Indigenous community, organisation or governance body, and false otherwise.
- true, for example: tribal councils, tribal IRBs and research review boards, tribal health organisations and their
  boards or research committees (such as the Alaska Native Tribal Health Consortium, Southcentral Foundation, or the
  Yukon-Kuskokwim Health Corporation), Nations and band councils, chief and council, elders' councils, a named
  Indigenous community or its leadership, Aboriginal Community Controlled Health Organisations, Aboriginal or Torres
  Strait Islander human research ethics committees (such as AH&MRC), iwi, hapu and Maori ethics or governance
  bodies, Inuit, First Nations or Metis governments and organisations (such as Inuit Tapiriit Kanatami or the
  Nunatsiavut Government), and ethics committees for Sami or other Indigenous health research.
- false, for example: universities, hospitals, national or regional ethics committees, government departments, and
  territorial research-licensing bodies (such as the Nunavut Research Institute or the Aurora Research Institute).
Do not list bodies that were only consulted, partnered with, involved as advisers, thanked or acknowledged for help,
or whose guidelines were followed. Do not list individual participants' consent.

Step 2. community_approval: "yes" if at least one body in approving_bodies has indigenous_body true; otherwise "no".

Step 3. data_sovereignty: does the article state adherence to CARE principles, OCAP, Maori data sovereignty or
similar Indigenous data-governance principles, or describe an Indigenous data-governance arrangement (for example an
Indigenous organisation owning or controlling the data)?

Step 4. engagement: does the article describe Indigenous community engagement or partnership in designing or
conducting the research (for example community advisory groups, co-design, Indigenous researchers or organisations
as partners)?

For each "yes", copy into the matching quote field one passage that supports it, exactly as it appears in the text:
a single continuous span of at most 60 words, with no ellipses or omissions, keeping citation numbers and
punctuation as they are. For community_approval, the passage must name the Indigenous body. For each "no", leave the
quote empty.

TEXT:
"""

S1 = {"type": "object", "properties": {
    "focus": {"type": "string", "enum": ["indigenous_focus", "variable_only", "not_indigenous"]},
    "region": {"type": "string", "enum": ["Australia", "New Zealand", "Canada", "United States",
                                          "Latin America and Caribbean", "Nordic and Arctic Europe", "Asia", "Africa",
                                          "Pacific (other)", "Multiple", "Unclear"]},
    "reason": {"type": "string"}}, "required": ["focus", "region", "reason"]}
S2 = {"type": "object", "properties": {
    "approving_bodies": {"type": "array", "items": {"type": "object", "properties": {
        "body": {"type": "string"}, "indigenous_body": {"type": "boolean"}}, "required": ["body", "indigenous_body"]}},
    "community_approval": {"type": "string", "enum": ["yes", "no"]}, "community_approval_quote": {"type": "string"},
    "data_sovereignty": {"type": "string", "enum": ["yes", "no"]}, "data_sovereignty_quote": {"type": "string"},
    "engagement": {"type": "string", "enum": ["yes", "no"]}, "engagement_quote": {"type": "string"}},
    "required": ["approving_bodies", "community_approval", "community_approval_quote", "data_sovereignty", "data_sovereignty_quote",
                 "engagement", "engagement_quote"]}


def prompt_sha():
    return hashlib.sha256((SYSTEM + P1 + P2 + json.dumps(S1) + json.dumps(S2)).encode()).hexdigest()


CITE = re.compile(r"\[\s*\d+(?:\s*[,\u2013\u2014-]\s*\d+)*\s*\]")
ELLIPSIS = re.compile(r"\[\s*(?:\.\.\.|\u2026)\s*\]|\.\.\.|\u2026")


def norm(s):
    s = unicodedata.normalize("NFKC", s).lower()
    s = CITE.sub(" ", s)
    s = re.sub(r"[\u2018\u2019\u201a\u201b\u201c\u201d\u201e\u00ab\u00bb'\"`\u00b4]", "", s)
    s = re.sub(r"[\u2010-\u2015\u2212]", "-", s)
    s = re.sub(r"[()]", " ", s)
    s = re.sub(r"\s+([,.;:!?])", r"\1", s)
    return re.sub(r"\s+", " ", s).strip()


APPROVAL_RE = re.compile(
    r"approv|permission|permit|licen[cs]|endors|letters? of support|resolution|authori[sz]|sanction|\breviewed\b|"
    r"review (?:board|committee)|\bagreed\b|agreement|memorandum of understanding|"
    r"support(?:ed)? (?:from|by) (?:the )?[^.]{0,60}(?:council|nation|government|band|tribe|tribal|parliament|iwi|hap[u\u016b])",
    re.I)


def quote_ok(q, text_norm):
    """True if every ellipsis-separated fragment of the quote (>= 4 characters after normalisation) is in the text,
    and the fragments together have at least 15 characters."""
    frags = [norm(f).strip(" .,;:") for f in ELLIPSIS.split(q or "")]
    frags = [f for f in frags if len(f) >= 4]
    return sum(len(f) for f in frags) >= 15 and all(f in text_norm for f in frags)


def call(port, user, schema, max_tokens):
    body = {"model": MODEL, "temperature": 0, "max_tokens": max_tokens,
            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}],
            "response_format": {"type": "json_schema", "json_schema": {"name": "out", "schema": schema}},
            "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        j = json.load(r)
    return j["choices"][0]["message"]["content"]


def ask(port, user, schema, max_tokens):
    for k in range(2):
        try:
            return json.loads(call(port, user, schema, max_tokens)), None
        except json.JSONDecodeError:
            err = "invalid JSON"
        except Exception as e:  # noqa: BLE001  (server errors: wait and retry once)
            err = f"error {type(e).__name__}"
            time.sleep(10)
    return None, err


def one(args):
    pmcid, port, outdir = args
    out = outdir / f"{pmcid}.json"
    if out.exists():
        return json.loads(out.read_text())
    x = json.loads((DATA / "extract" / f"{pmcid}.json").read_text())
    rec = {"pmcid": pmcid}
    a1, e1 = ask(port, P1 + x["eligibility_text"], S1, 200)
    if a1 is None:
        rec["status"] = f"drop: prompt1 {e1}"
    else:
        rec.update({"focus": a1["focus"], "region": a1["region"], "reason": a1.get("reason", "")})
        rec["status"] = "ok"
        if a1["focus"] in ("indigenous_focus", "variable_only"):
            a2, e2 = ask(port, P2 + x["outcome_text"], S2, 900)
            if a2 is None:
                rec["status"] = f"drop: prompt2 {e2}"
            else:
                t = norm(x["outcome_text"])
                rec["approving_bodies"] = a2.get("approving_bodies", [])
                for k in ("community_approval", "data_sovereignty", "engagement"):
                    q = a2.get(f"{k}_quote", "") or ""
                    raw = a2.get(k)
                    found = raw == "yes" and quote_ok(q, t)
                    # D2: an approval "yes" also needs an approval-type word in its quote
                    worded = k != "community_approval" or bool(APPROVAL_RE.search(q))
                    rec[f"{k}_raw"] = raw
                    rec[f"{k}_quote"] = q
                    rec[k] = "yes" if found and worded else "no"
                    rec[f"{k}_fallback"] = ("" if raw != "yes" else "quote not found" if not found else
                                            "no approval word in quote" if not worded else "")
    out.write_text(json.dumps(rec))
    return rec


def main():
    pilot = "--pilot" in sys.argv
    port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8003
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    tab = TAB / ("articles_pilot.tsv" if pilot else "articles.tsv")
    lines = tab.read_text(encoding="utf-8").splitlines()
    cols = lines[0].split("\t")
    rows = [dict(zip(cols, l.split("\t"))) for l in lines[1:]]
    ids = [r["pmcid"] for r in rows if r["status"] == "ok"][:limit]
    tag = sys.argv[sys.argv.index("--tag") + 1] if "--tag" in sys.argv else ""
    outdir = DATA / (("labels_pilot" if pilot else "labels") + tag)
    outdir.mkdir(parents=True, exist_ok=True)
    print("prompt sha256", prompt_sha(), "articles", len(ids), flush=True)
    recs = []
    t0 = time.time()
    with ThreadPoolExecutor(48) as ex:
        for i, rec in enumerate(ex.map(one, [(p, port, outdir) for p in ids])):
            recs.append(rec)
            if i % 200 == 0:
                print(i, round(time.time() - t0), "s", flush=True)
    oc = ["pmcid", "status", "focus", "region", "community_approval", "community_approval_raw",
          "community_approval_fallback", "data_sovereignty", "data_sovereignty_raw", "data_sovereignty_fallback",
          "engagement", "engagement_raw", "engagement_fallback"]
    with open(TAB / (("labels_pilot" if pilot else "labels") + tag + ".tsv"), "w", encoding="utf-8") as fh:
        fh.write("\t".join(oc) + "\n")
        for r in recs:
            fh.write("\t".join(str(r.get(c, "")) for c in oc) + "\n")
    from collections import Counter
    print(Counter(r.get("status") for r in recs), Counter(r.get("focus") for r in recs),
          Counter(r.get("community_approval") for r in recs), flush=True)


if __name__ == "__main__":
    main()
