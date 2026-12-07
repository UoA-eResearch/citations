"""Slim per-record tables from the sparse DPLA part files (fetch_dpla.py output).

Usage: python -I code/extract_dpla.py MONTHDIR OUTDIR [--workers 28] [--no-classify]

For every record: id, hub (provider name), dp (first dataProvider name), has_obj (non-empty thumbnail URL),
physical (type contains "physical object"), cls (A/B/C/O, lexicon.py, from this snapshot's own text), sig, ntitle
(normalised first title), ident (first identifier). One parquet file per (part, row group) in OUTDIR, plus
OUTDIR/_summary.json with row counts that must add up to the parquet metadata row counts.
"""
import json
import multiprocessing as mp
import os
import re
import sys

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lexicon  # noqa: E402

from fetch_dpla import FULL as COLS, T1 as T1COLS  # read exactly the leaf paths that were fetched  # noqa: E402


def _terms():
    words = (lexicon.A_GENERIC + lexicon.A_STRONG + lexicon.A_WEAK + lexicon.C_ONLY + lexicon.B_LCSH +
             lexicon.B_STRONG + lexicon.B_WEAK + lexicon.B_REGION + lexicon.LATAM + ["indian", "north america"])
    alts = sorted({re.escape(w.lower()).replace(r"\ ", r"[\s\-]+") for w in words}, key=len, reverse=True)
    return r"(?i)\b(?:" + "|".join(alts) + ")"


PREFILTER = _terms()
# object records: physical objects, or records whose TITLE names an object (a photograph or scan of an object), and
# not a photograph of people or places, a natural-history specimen, or a text, sound or moving-image record
_N = (r"artifacts?|artefacts?|pottery|pots?|jars?|bowls?|vessels?|ollas?|vases?|pitchers?|mugs?|cups?|dish|dishes|"
      r"plates?|ladles?|spoons?|baskets?|basketry|trays?|mats?|bags?|pouch|pouches|purses?|belts?|sash|sashes|"
      r"blankets?|rugs?|textiles?|weavings?|cloths?|tapa|skirts?|dress|dresses|shirts?|vests?|coats?|robes?|capes?|"
      r"cloaks?|leggings|moccasins?|sandals?|shoes?|hats?|headdress|headdresses|bonnets?|masks?|figures?|figurines?|"
      r"effig(?:y|ies)|dolls?|kachinas?|katsinas?|sculptures?|carvings?|totem\s+poles?|pipes?|clubs?|spears?|"
      r"arrows?|arrowheads?|arrowpoints?|bows?|quivers?|shields?|knives|knife|axes?|axe|adzes?|awls?|scrapers?|"
      r"projectile\s+points?|tools?|implements?|ornaments?|necklaces?|bracelets?|earrings?|pendants?|beads?|"
      r"beadwork|combs?|rattles?|drums?|flutes?|whistles?|cradleboards?|cradles?|boxes|chests?|containers?|"
      r"gourds?|fetish(?:es)?|amulets?|charms?|bundles?|regalia|jewelry|jewellery|sherds?|potsherds?|"
      r"metates?|manos?|mortars?|pestles?|hammocks?|staffs?|stools?|headrests?|harpoons?|abraders?|"
      r"spades?|hoes?|canoe\s+models?|model\s+canoes?|paddles?|toys?|gaming\s+pieces|gambling\s+sticks")
OBJ_TITLE = r"(?i)\b(?:" + _N + r")\b"
PHOTO_TITLE = (r"(?i)\b(?:group|groups|portrait|portraits|view|views|women|woman|men|man|boys?|girls?|children|child|"
               r"family|families|people|dancers?|dancing|camp|village|houses?|scene|photograph|photographs|photo|"
               r"postcard|chief|wearing|ruins|landscape|street|interior|exterior|building|church|school|"
               r"ceremony|festival|procession|excavation|site|sites|maps?|atlas|chart|newspaper|vol\.)\b")
NATHIST = (r"(?i)\b(?:plantae|animalia|fungi|herbarium|dicotyledonae|monocotyledonae|pteridophyt\w*|mammalia|aves|"
           r"insecta|reptilia|amphibia|actinopterygii|mollusca|bryophyt\w*|lichen\w*)\b")
NONOBJ_TYPE = r"(?i)\b(?:text|sound|moving image)\b"


def join_list(arr, field=None, sep=" | "):
    """list<string> or list<struct> -> one string per row (empty string for a null or empty list)."""
    if pa.types.is_list(arr.type) or pa.types.is_large_list(arr.type):
        vals = arr.values
        if field is not None and pa.types.is_struct(vals.type):
            vals = pc.struct_field(vals, field)
            if pa.types.is_list(vals.type):  # e.g. collection.title as list<string>
                vals = _join_inner(vals)
        vals = pc.fill_null(pc.cast(vals, pa.string()), "")
        lst = pa.ListArray.from_arrays(arr.offsets, vals, mask=arr.is_null())
        return pc.fill_null(pc.binary_join(lst, sep), "")
    if pa.types.is_struct(arr.type):
        return pc.fill_null(pc.cast(pc.struct_field(arr, field), pa.string()), "")
    return pc.fill_null(pc.cast(arr, pa.string()), "")


def _join_inner(lst):
    vals = pc.fill_null(pc.cast(lst.values, pa.string()), "")
    return pc.fill_null(pc.binary_join(pa.ListArray.from_arrays(lst.offsets, vals, mask=lst.is_null()), " "), "")


def first_of(arr, field=None):
    if pa.types.is_list(arr.type):
        s = join_list(arr, field, sep="\x1f")
        return pc.fill_null(pc.list_element(pc.split_pattern(s, "\x1f"), 0), "")
    return join_list(arr, field)


def norm_title(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()[:200]


def task(args):
    path, rg, outdir, classify = args
    pf = pq.ParquetFile(path)
    cols = COLS if classify else T1COLS
    t = pf.read_row_group(rg, columns=cols)
    doc = t.column("doc").combine_chunks()
    f = {doc.type.field(i).name: doc.field(i) for i in range(doc.type.num_fields)}
    sr = f.get("sourceResource")
    srf = {sr.type.field(i).name: sr.field(i) for i in range(sr.type.num_fields)}
    n = len(doc)
    ids = pc.fill_null(f["id"], "")
    hub = join_list(f["provider"], "name")
    dp = first_of(f["dataProvider"], "name")
    obj = first_of(f["object"])
    has_obj = pc.greater(pc.utf8_length(pc.utf8_trim_whitespace(obj)), 0)
    types = pc.utf8_lower(join_list(srf["type"]))
    physical = pc.match_substring(types, "physical object")
    title_all = join_list(srf["title"])
    first_title = first_of(srf["title"])
    subj_names = join_list(srf["subject"], "name") if "subject" in srf else pc.cast(pa.nulls(n), pa.string())
    subj_names = pc.fill_null(subj_names, "")
    objcue = pc.and_(pc.and_(pc.match_substring_regex(first_title, OBJ_TITLE),
                             pc.invert(pc.match_substring_regex(first_title, PHOTO_TITLE))),
                     pc.and_(pc.invert(pc.match_substring_regex(subj_names, NATHIST)),
                             pc.invert(pc.match_substring_regex(types, NONOBJ_TYPE))))
    objcue = pc.or_(physical, objcue)
    ntitle = [norm_title(x) for x in first_title.to_pylist()]
    ident = first_of(srf["identifier"])
    if classify:
        subj = join_list(srf["subject"], "name")
        sp = srf["spatial"]
        place = pc.binary_join_element_wise(join_list(sp, "name"), join_list(sp, "country"),
                                            join_list(sp, "state"), " | ")
        desc = pc.utf8_slice_codeunits(join_list(srf["description"]), 0, 2000)
        coll = join_list(srf["collection"], "title")
        text = pc.binary_join_element_wise(title_all, desc, coll, " | ")
        allt = pc.binary_join_element_wise(subj, place, text, " | ")
        cand = pc.match_substring_regex(allt, PREFILTER).to_numpy(zero_copy_only=False)
        cls = ["O"] * n
        sig = [""] * n
        idx = cand.nonzero()[0]
        if len(idx):
            S = pc.take(subj, idx).to_pylist(); P = pc.take(place, idx).to_pylist(); T = pc.take(text, idx).to_pylist()
            for k, i in enumerate(idx):
                c, g = lexicon.classify("", S[k], P[k], T[k], "")
                cls[i] = c; sig[i] = g
        n_cand = int(len(idx))
    else:
        cls = [""] * n; sig = [""] * n; n_cand = 0
    out = pa.table({"id": ids, "hub": hub, "dp": dp, "has_obj": has_obj, "physical": physical, "objcue": objcue,
                    "cls": pa.array(cls), "sig": pa.array(sig), "ntitle": pa.array(ntitle), "ident": ident})
    name = os.path.basename(path).replace(".parquet", "") + f"_rg{rg:03d}.parquet"
    pq.write_table(out, os.path.join(outdir, name), compression="zstd")
    return {"file": os.path.basename(path), "rg": rg, "rows": n, "candidates": n_cand,
            "A": cls.count("A"), "B": cls.count("B"), "C": cls.count("C")}


def main():
    a = sys.argv[1:]
    monthdir, outdir = a[0], a[1]
    workers = 28
    classify = True
    if "--workers" in a:
        workers = int(a[a.index("--workers") + 1])
    if "--no-classify" in a:
        classify = False
    os.makedirs(outdir, exist_ok=True)
    man = json.load(open(os.path.join(monthdir, "manifest.json"))) if os.path.exists(
        os.path.join(monthdir, "manifest.json")) else None
    parts = sorted(x for x in os.listdir(monthdir) if x.endswith(".parquet"))
    jobs, expected = [], 0
    for p in parts:
        path = os.path.join(monthdir, p)
        md = pq.ParquetFile(path).metadata
        expected += md.num_rows
        jobs += [(path, r, outdir, classify) for r in range(md.num_row_groups)]
    with mp.Pool(workers) as pool:
        res = pool.map(task, jobs, chunksize=1)
    rows = sum(r["rows"] for r in res)
    assert rows == expected, f"row count {rows} != parquet metadata {expected}"
    summ = {"monthdir": monthdir, "manifest_complete": bool(man and man.get("complete")), "rows": rows,
            "candidates": sum(r["candidates"] for r in res), "lexicon_sha256": lexicon_hash(),
            "classified": classify, "tasks": res}
    json.dump(summ, open(os.path.join(outdir, "_summary.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in summ.items() if k != "tasks"}))


def lexicon_hash():
    import hashlib
    return hashlib.sha256(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lexicon.py"),
                               "rb").read()).hexdigest()


if __name__ == "__main__":
    main()
