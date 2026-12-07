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
PROMPT_VERSION = 2   # v2 (D4): who counts as Indigenous; subject headings alone are not enough; breeds and landraces

SYSTEM = ("You are a careful research assistant classifying the metadata of research datasets for a study of how "
          "repositories govern data about Indigenous peoples. Answer only from the text given. Return JSON only.")
USER = """Classify this dataset by how much it is about Indigenous peoples.

- "focus": the dataset's main subject is Indigenous peoples or communities (anywhere in the world), or their lands,
  territories, languages, knowledge, cultural heritage, health, education, governance or rights. Data collected with
  or by an Indigenous community, nation, tribe, iwi or organisation counts. Archaeological or ethnographic data
  about the ancestors or heritage of present-day Indigenous peoples counts. Data whose main subject is a place
  (e.g. a reserve, reservation, tribal land or Māori land) counts only if it is presented as Indigenous land.
  Who counts as Indigenous: peoples who identify or are recognised as Indigenous, for example Native Americans and
  Alaska Natives, First Nations, Inuit and Métis, Native Hawaiians, Māori and other Pacific Islander peoples in their
  homelands, Aboriginal and Torres Strait Islander peoples, Sámi, Indigenous peoples of Latin America, Adivasi and
  hill tribes, Ainu, Taiwanese Indigenous peoples, and African peoples such as the San, Batwa or Maasai. The general
  population of a country or former colony, or a large ethnic group within it, is not an Indigenous people for this
  study just because an old record calls them "natives" or "indigenous".
  A subject heading alone is not enough: a heading such as "Indigenous populations" or "Indigenous peoples" on a
  photograph or document of local people in general (common in mission and colonial archives) counts only if the
  record itself shows that the people are Indigenous in this sense.
- "variable_only": the dataset is about something else (e.g. a general population survey, a health register, a
  school census) but includes Indigenous people as a category or group, such as a race or ethnicity variable
  ("American Indian or Alaska Native", "Aboriginal and Torres Strait Islander", "Māori") or a subgroup analysis.
- "not": no Indigenous peoples are involved. Examples: a taxonomic "tribe" of plants or animals; "native" species;
  "indigenous" meaning native or local (indigenous plants, animals, breeds, livestock, landraces or crop
  varieties, indigenous bacteria, indigenous technology, the "indigenisation" of a discipline);
  SAMI as an instrument or survey name; Cree, Hopi or similar as a personal name, a place or a software name;
  "tribal" in an unrelated sense.

Dataset:
TITLE: {title}
DESCRIPTION: {description}
SUBJECTS: {subjects}

Return {{"class": "focus" | "variable_only" | "not", "reason": "<at most 25 words>"}}."""
SCHEMA = {"type": "object", "properties": {"class": {"type": "string", "enum": ["focus", "variable_only", "not"]},
                                           "reason": {"type": "string", "maxLength": 220}},
          "required": ["class", "reason"]}


def prompt_sha():
    return hashlib.sha256((SYSTEM + USER + json.dumps(SCHEMA)).encode()).hexdigest()


def clip(s, n):
    w = (s or "").split()
    return " ".join(w[:n]) + (" ..." if len(w) > n else "")


def user_text(d):
    return USER.format(title=clip(d["title"], 80) or "(none)", description=clip(d["description"], 400) or "(none)",
                       subjects=clip(d["subjects"], 60) or "(none)")


def call(port, user):
    body = {"model": MODEL, "temperature": 0, "max_tokens": 160,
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
