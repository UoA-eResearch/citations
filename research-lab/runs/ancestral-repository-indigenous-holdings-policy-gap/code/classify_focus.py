"""Focus classifier (plan section 2.3): Qwen3-32B-AWQ under vLLM, temperature 0, thinking off, JSON-schema output.

  python3 -I code/classify_focus.py pilot  [--port 8004]   -> data/focus_pilot/<n>.json, results/tables/focus_pilot.tsv
  python3 -I code/classify_focus.py main   [--port 8004]   -> data/focus/<n>.json, results/tables/focus_labels.tsv

Input: title, up to 400 words of description, subjects. No publisher, client, repository or DOI is shown, so the label
cannot depend on where the data sit. The pilot is 100 datasets drawn at random (seed 20261207); they are excluded
from the validation sample (validation.py). Invalid JSON is retried once; a second failure is a recorded drop.
"""
import hashlib
import json
import random
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
DATA, TAB = RUN / "data", RUN / "results" / "tables"
MODEL = "qwen3-32b-awq"
SEED = 20261207
PROMPT_VERSION = 3   # v3 (D5): two steps, the people named first (schema field order); v2 (D4) wording kept

SYSTEM = ("You are a careful research assistant classifying the metadata of research datasets for a study of how "
          "repositories govern data about Indigenous peoples. Answer only from the text given. Return JSON only.")
USER = """Decide whether this dataset is about Indigenous peoples. Work through the steps in order.

Step 1. Name the people. In "indigenous_people", write the specific Indigenous people, nation, tribe or community the
record is about, in the record's own words (for example "Navajo", "Hopi", "Inuit", "Māori", "Samoan", "Aboriginal and
Torres Strait Islander", "Native Hawaiian", "First Nations", "Sámi", "Indigenous peoples of Taiwan"). If the record
uses a general modern term for Indigenous peoples (such as "Indigenous children in North America" or "a survey of
Indigenous peoples"), write that term. Otherwise write "none". Rules:
- Write "none" when "indigenous", "native" or "tribe" is about plants, animals, breeds, livestock, landraces, crop
  varieties, microbes, technology, a taxonomic tribe, or home-grown ("indigenised") science or methods.
- Who counts as Indigenous: peoples who identify or are recognised as Indigenous, for example Native Americans and
  Alaska Natives, First Nations, Inuit and Métis, Native Hawaiians, Māori and other Pacific Islander peoples in their
  homelands, Aboriginal and Torres Strait Islander peoples, Sámi, Indigenous peoples of Latin America, Adivasi and
  hill tribes, Ainu, Taiwanese Indigenous peoples, and African peoples such as the San, Batwa or Maasai.
- Old photographs and documents from missions and colonies often call the local population "natives" or
  "indigenous", and catalogues often give them a subject heading such as "Indigenous populations" or "Indigenous
  peoples". That alone does not name an Indigenous people: write "none" unless the record names a people that
  counts under the rule above. The general population of a country or former colony, or one of its large ethnic
  groups, is not an Indigenous people for this study unless the record presents it as one.

Step 2. Choose the class.
- "focus": step 1 named a people, and they are the main subject: the people or communities themselves, or their
  lands, territories, languages, knowledge, cultural heritage, health, education, governance or rights. Data
  collected with or by an Indigenous community, nation, tribe, iwi or organisation counts. Archaeological or
  ethnographic data about their ancestors or heritage counts. A place (a reserve, reservation, tribal land or Māori
  land) counts only if it is presented as Indigenous land.
- "variable_only": step 1 named a people, but the dataset is about something else (a general population survey, a
  health register, a school census) and includes them only as a category or group, such as a race or ethnicity
  variable ("American Indian or Alaska Native", "Aboriginal and Torres Strait Islander", "Māori") or a subgroup.
- "not": step 1 wrote "none". Also "not" for SAMI as an instrument or survey name, or Cree, Hopi or similar as a
  personal name, a place or a software name.

Dataset:
TITLE: {title}
DESCRIPTION: {description}
SUBJECTS: {subjects}

Return {{"indigenous_people": "<people or none>", "class": "focus" | "variable_only" | "not", "reason": "<at most 25 words>"}}."""

SCHEMA = {"type": "object",
          "properties": {"indigenous_people": {"type": "string", "maxLength": 120},
                         "class": {"type": "string", "enum": ["focus", "variable_only", "not"]},
                         "reason": {"type": "string", "maxLength": 220}},
          "required": ["indigenous_people", "class", "reason"]}



def prompt_sha():
    return hashlib.sha256((SYSTEM + USER + json.dumps(SCHEMA)).encode()).hexdigest()


def clip(s, n):
    w = (s or "").split()
    return " ".join(w[:n]) + (" ..." if len(w) > n else "")


def user_text(d):
    return USER.format(title=clip(d["title"], 80) or "(none)", description=clip(d["description"], 400) or "(none)",
                       subjects=clip(d["subjects"], 60) or "(none)")


def call(port, user):
    body = {"model": MODEL, "temperature": 0, "max_tokens": 220,
            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}],
            "response_format": {"type": "json_schema", "json_schema": {"name": "out", "schema": SCHEMA}},
            "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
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


def datasets():
    return [json.loads(l) for l in open(DATA / "datasets.jsonl")]


def pilot_ids(ds):
    ids = sorted(d["dataset"] for d in ds)
    return set(random.Random(SEED).sample(ids, 100))


def run(items, outdir, port):
    outdir.mkdir(parents=True, exist_ok=True)

    def one(d):
        key = hashlib.sha1(d["dataset"].encode()).hexdigest()[:16]
        f = outdir / f"{key}.json"
        if f.exists():
            return json.loads(f.read_text())
        j, err = ask(port, user_text(d))
        rec = {"dataset": d["dataset"], "class": j["class"] if j else None, "reason": j["reason"] if j else None,
               "indigenous_people": j.get("indigenous_people") if j else None,
               "error": err, "prompt_version": PROMPT_VERSION, "prompt_sha": prompt_sha()}
        f.write_text(json.dumps(rec, ensure_ascii=False))
        return rec

    with ThreadPoolExecutor(48) as ex:
        out = list(ex.map(one, items))
    return out


def main():
    mode = sys.argv[1]
    port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8004
    ds = datasets()
    pil = pilot_ids(ds)
    if mode == "pilot":
        items = [d for d in ds if d["dataset"] in pil]
        out = run(items, DATA / f"focus_pilot_v{PROMPT_VERSION}", port)
        tsv = TAB / f"focus_pilot_v{PROMPT_VERSION}.tsv"
    else:
        items = ds
        out = run(items, DATA / "focus", port)
        tsv = TAB / "focus_labels.tsv"
    TAB.mkdir(parents=True, exist_ok=True)
    with open(tsv, "w") as fh:
        fh.write("dataset\tclass\terror\n")
        for r in sorted(out, key=lambda r: r["dataset"]):
            fh.write(f"{r['dataset']}\t{r['class'] or ''}\t{r['error'] or ''}\n")
    c = {}
    for r in out:
        c[r["class"] or "DROP"] = c.get(r["class"] or "DROP", 0) + 1
    print(mode, len(out), c, "prompt", prompt_sha()[:12], flush=True)


if __name__ == "__main__":
    main()
