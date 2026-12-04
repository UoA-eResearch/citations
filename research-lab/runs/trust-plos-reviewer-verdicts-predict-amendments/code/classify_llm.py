"""Candidate classifier (a): the local LLM (vLLM, nemotron_3_nano_omni on localhost:8000), temperature 0.

  python3 -I code/classify_llm.py IN.jsonl OUT.json     (IN: notice records; OUT: {notice_doi: label})
"""
import json
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CODE = Path(__file__).resolve().parent
DEFS = (CODE / "class_definitions.txt").read_text()
PROMPT = (CODE / "classify_prompt.txt").read_text()
URL, MODEL = "http://localhost:8000/v1/chat/completions", "nemotron_3_nano_omni"


def ask(rec):
    msg = PROMPT.replace("{DEFINITIONS}", DEFS).replace("{TITLE}", rec["title"]).replace("{BODY}", rec["body"][:6000])
    body = {"model": MODEL, "temperature": 0, "max_tokens": 16, "messages": [{"role": "user", "content": msg}],
            "chat_template_kwargs": {"enable_thinking": False}}
    for _ in range(3):
        try:
            req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=120) as r:
                out = json.loads(r.read())["choices"][0]["message"]["content"] or ""
            m = re.search(r"\b(SUBSTANTIVE|MINOR|UNCLEAR)\b", out.upper())
            return rec["notice_doi"], (m.group(1).lower() if m else "error:unparsed")
        except Exception as e:  # noqa: BLE001
            err = f"error:{type(e).__name__}"
    return rec["notice_doi"], err


def main(inp, outp):
    recs = [json.loads(l) for l in open(inp)]
    with ThreadPoolExecutor(6) as ex:
        res = dict(ex.map(ask, recs))
    Path(outp).write_text(json.dumps(res, indent=0))
    from collections import Counter
    print(len(res), dict(Counter(res.values())))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
