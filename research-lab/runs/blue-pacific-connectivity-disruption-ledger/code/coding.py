"""Cause coding (plan section 2.4): event selection, blind coder packets, merge and adjudication.

  python3 -I code/coding.py select            -> data/coding/selected.json (event ids, seed 20261207)
  python3 -I code/coding.py packets N         -> data/coding/packet_{L1,L2}_{k}.json, batches of N events, token keys
  python3 -I code/coding.py merge             -> results/tables/coding_agreement.json, data/coding/packet_ADJ_*.json
  python3 -I code/coding.py final             -> results/tables/cause_codes.csv (one row per coded event)

Coders see only: country, start and end (UTC and local), duration, and the signals that dropped. Never the cable
status, the hypotheses, the other coder's work, or the event id (tokens are random and differ between coders).
Coder output (one file per batch, data/coding/codes_{L1,L2}_{k}.json):
  {"<token>": {"category": 1-8, "confidence": "high|medium|low", "outage_confirmed": "yes|no",
               "sources": ["url", ...], "note": "one line"}, ...}
The adjudicator sees both codings for a disagreement, in random order, unlabelled as to coder, and returns the same
fields (category 8 allowed) in data/coding/codes_ADJ_{k}.json.
"""
import csv
import json
import random
import secrets
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

RUN = Path(__file__).resolve().parents[1]
TAB, COD = RUN / "results" / "tables", RUN / "data" / "coding"
SEED, CAP, SINGLE_CAP = 20261207, 200, 150
NAMES = {"AS": "American Samoa", "CK": "Cook Islands", "FM": "Federated States of Micronesia", "FJ": "Fiji",
         "PF": "French Polynesia", "GU": "Guam", "KI": "Kiribati", "MH": "Marshall Islands", "NR": "Nauru",
         "NC": "New Caledonia", "NU": "Niue", "MP": "Northern Mariana Islands", "PW": "Palau",
         "PG": "Papua New Guinea", "PN": "Pitcairn Islands", "WS": "Samoa", "SB": "Solomon Islands",
         "TK": "Tokelau", "TO": "Tonga", "TV": "Tuvalu", "VU": "Vanuatu", "WF": "Wallis and Futuna"}
TZ = {"AS": "Pacific/Pago_Pago", "CK": "Pacific/Rarotonga", "FM": "Pacific/Pohnpei", "FJ": "Pacific/Fiji",
      "PF": "Pacific/Tahiti", "GU": "Pacific/Guam", "KI": "Pacific/Tarawa", "MH": "Pacific/Majuro",
      "NR": "Pacific/Nauru", "NC": "Pacific/Noumea", "NU": "Pacific/Niue", "MP": "Pacific/Saipan",
      "PW": "Pacific/Palau", "PG": "Pacific/Port_Moresby", "PN": "Pacific/Pitcairn", "WS": "Pacific/Apia",
      "SB": "Pacific/Guadalcanal", "TK": "Pacific/Fakaofo", "TO": "Pacific/Tongatapu", "TV": "Pacific/Funafuti",
      "VU": "Pacific/Efate", "WF": "Pacific/Wallis"}
SIGNAL_TEXT = {"bgp": "BGP routes (visible address prefixes)", "ping-slash24": "responsive address blocks (active probing)",
               "gtr": "Google traffic"}
FIELDS = ("category", "confidence", "outage_confirmed", "sources", "note")


def events():
    return list(csv.DictReader(open(TAB / "events.csv")))


def select():
    ev = [e for e in events() if e["artefact"] == "0"]
    rng = random.Random(SEED)
    single = [e["event_id"] for e in ev if e["status"] == "single"]
    other = [e["event_id"] for e in ev if e["status"] != "single"]
    if len(single) > SINGLE_CAP and len(ev) > CAP:
        single = sorted(rng.sample(single, SINGLE_CAP))
    room = CAP - len(single)
    if len(other) > room:
        other = sorted(rng.sample(other, room))
    out = {"seed": SEED, "non_artefact_events": len(ev),
           "single_available": sum(e["status"] == "single" for e in ev), "single_selected": len(single),
           "other_available": sum(e["status"] != "single" for e in ev), "other_selected": len(other),
           "selected": sorted(single + other)}
    COD.mkdir(parents=True, exist_ok=True)
    (COD / "selected.json").write_text(json.dumps(out, indent=1))
    print({k: v for k, v in out.items() if k != "selected"})


def brief(e):
    s = datetime.strptime(e["start_utc"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
    t = datetime.strptime(e["end_utc"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
    z = ZoneInfo(TZ[e["iso"]])
    sig = [SIGNAL_TEXT[ds] for ds in ("bgp", "ping-slash24", "gtr") if int(e[f"down_slots_{ds}"]) > 0]
    return {"country": NAMES[e["iso"]],
            "start_utc": s.strftime("%Y-%m-%d %H:%M"), "end_utc": t.strftime("%Y-%m-%d %H:%M"),
            "start_local": s.astimezone(z).strftime("%Y-%m-%d %H:%M") + f" ({TZ[e['iso']]})",
            "end_local": t.astimezone(z).strftime("%Y-%m-%d %H:%M"),
            "duration_hours": float(e["duration_h"]), "signals_down": sig}


def packets(n):
    sel = set(json.loads((COD / "selected.json").read_text())["selected"])
    ev = [e for e in events() if e["event_id"] in sel]
    for coder, k_seed in (("L1", 1), ("L2", 2)):
        order = ev[:]
        random.Random(SEED + k_seed).shuffle(order)
        key = {}
        for b in range(0, len(order), n):
            pk = {}
            for e in order[b:b + n]:
                tok = "c" + secrets.token_hex(4)
                key[tok] = e["event_id"]
                pk[tok] = brief(e)
            (COD / f"packet_{coder}_{b // n + 1}.json").write_text(json.dumps(pk, indent=1))
        (COD / f"key_{coder}.json").write_text(json.dumps(key, indent=1))
        print(coder, len(key), "events in", -(-len(order) // n), "packets")


def load_codes(coder):
    key = json.loads((COD / f"key_{coder}.json").read_text())
    out = {}
    for f in sorted(COD.glob(f"codes_{coder}_*.json")):
        for tok, c in json.loads(f.read_text()).items():
            out[key[tok]] = c
    return out


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return po, ((po - pe) / (1 - pe) if pe < 1 else None)


def merge():
    sel = json.loads((COD / "selected.json").read_text())["selected"]
    a, b = load_codes("L1"), load_codes("L2")
    missing = [i for i in sel if i not in a or i not in b]
    assert not missing, f"uncoded events: {missing}"
    ca = [int(a[i]["category"]) for i in sel]
    cb = [int(b[i]["category"]) for i in sel]
    po, k = kappa(ca, cb)
    land = lambda c: "land" if 2 <= c <= 5 else ("sea" if c == 1 else "other")  # noqa: E731
    po3, k3 = kappa([land(c) for c in ca], [land(c) for c in cb])
    dis = [i for i, x, y in zip(sel, ca, cb) if x != y]
    (TAB / "coding_agreement.json").write_text(json.dumps(
        {"events": len(sel), "percent_agreement": round(po, 4), "cohen_kappa": None if k is None else round(k, 4),
         "land_sea_other_agreement": round(po3, 4), "land_sea_other_kappa": None if k3 is None else round(k3, 4),
         "disagreements": len(dis), "by_pair": Counter(f"{x}-{y}" for x, y in zip(ca, cb) if x != y)}, indent=1))
    rng = random.Random(SEED + 3)
    ev = {e["event_id"]: e for e in events()}
    key, pk = {}, {}
    for i in dis:
        tok = "j" + secrets.token_hex(4)
        key[tok] = i
        pair = [{f: a[i].get(f) for f in FIELDS}, {f: b[i].get(f) for f in FIELDS}]
        rng.shuffle(pair)
        pk[tok] = {"event": brief(ev[i]), "coding_X": pair[0], "coding_Y": pair[1]}
    items = list(pk.items())
    for n, start in enumerate(range(0, len(items), 15), 1):
        (COD / f"packet_ADJ_{n}.json").write_text(json.dumps(dict(items[start:start + 15]), indent=1))
    (COD / "key_ADJ.json").write_text(json.dumps(key, indent=1))
    print(f"agreement {po:.3f} kappa {k}; disagreements {len(dis)}")


def final():
    sel = json.loads((COD / "selected.json").read_text())["selected"]
    a, b = load_codes("L1"), load_codes("L2")
    adj = load_codes("ADJ") if (COD / "key_ADJ.json").exists() else {}
    ev = {e["event_id"]: e for e in events()}
    rows = []
    for i in sel:
        x, y = a[i], b[i]
        if int(x["category"]) == int(y["category"]):
            c, how = x, "agreed"
            src = sorted(set(x.get("sources", [])) | set(y.get("sources", [])))
            conf = "yes" if "yes" in (x.get("outage_confirmed"), y.get("outage_confirmed")) else "no"
        else:
            assert i in adj, f"disagreement not adjudicated: {i}"
            c, how = adj[i], "adjudicated"
            src, conf = c.get("sources", []), c.get("outage_confirmed", "no")
        rows.append({"event_id": i, "iso": ev[i]["iso"], "status": ev[i]["status"], "start_utc": ev[i]["start_utc"],
                     "duration_h": ev[i]["duration_h"], "category": int(c["category"]),
                     "category_L1": int(x["category"]), "category_L2": int(y["category"]), "decided": how,
                     "confidence": c.get("confidence", ""), "outage_confirmed": conf,
                     "sources": " ".join(src), "note": c.get("note", "")})
    with open(TAB / "cause_codes.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("coded", len(rows), Counter(r["category"] for r in rows))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "packets":
        packets(int(sys.argv[2]))
    else:
        {"select": select, "merge": merge, "final": final}[cmd]()
