"""H3 subgroup rules (plan.md section 1), frozen with the matcher. An action can be in more than one group.

  ivd(nz_action, linked_fda_events), software(nz_action, linked_fda_events), implant(nz_action, linked_overseas)
"""
import re

IVD_SPECIALTIES = {"Clinical Chemistry", "Hematology", "Immunology", "Microbiology", "Pathology", "Toxicology"}
IVD_RE = re.compile(r"\b(assay|assays|reagent|reagents|calibrator|calibrators|control material|quality control material|"
                    r"test kit|test strips?|test cassette|immunoassay|analy[sz]er|analy[sz]ers|in vitro diagnostic|ivd|"
                    r"elisa|pcr|cartridge assay|blood gas|haematology analy[sz]er|hematology analy[sz]er|urinalysis|"
                    r"coagulation|chemistry system|immunochemistry|culture media|blood culture|"
                    # analyser and assay platforms (pilot-window brand names; frozen)
                    r"advia|centaur|immulite|dimension vista|atellica|cobas|elecsys|architect|alinity|vitros|"
                    r"dxi|dxc|unicel|vitek|bact/alert|oxoid|sysmex|radiometer|abl\d+|rapidlab|rapidpoint|"
                    r"istat|i-stat|accu-chek|inratio|glucometer|glucose meter)\b", re.I)
SOFTWARE_RE = re.compile(r"\bsoftware\b", re.I)
IMPLANT_RE = re.compile(r"\b(implant|implants|implantable|prosthesis|prostheses|pacemaker|pacemakers|defibrillator lead|"
                        r"icd|crt-d|crt-p|stent|stents|stent graft|endograft|vascular graft|heart valve|valve prosthesis|"
                        r"annuloplasty|bone screw|pedicle screw|bone plate|locking plate|intramedullary nail|spinal cage|"
                        r"interbody|cochlear|breast implant|hip stem|femoral stem|femoral head|acetabular|tibial|knee system|"
                        r"knee replacement|hip replacement|shoulder system|glenoid|humeral|intraocular lens|"
                        r"neurostimulator|spinal cord stimulator|ventricular assist|lvad|occluder|embolic coil|"
                        r"bone cement|mesh implant|hernia mesh|suture anchor|"
                        r"femur|femoral|patellar|cannulated screw|locking screw|cortex screw|cancellous screw|"
                        r"spinal rod|pedicle|vertebral body|cranial plate|rib plate|pacing lead|cardiac lead|"
                        r"leadless|transcatheter valve|tavi|tavr|bioprosthesis|joint replacement)\b", re.I)


def nz_text(a):
    parts = [a.get("issue", "")]
    for p in a["products"]:
        parts += [p.get("brand", ""), p.get("model", "")]
    return " ".join(parts)


def ivd(a, fda_events=()):
    if any(s in IVD_SPECIALTIES for e in fda_events for s in e.get("specialty", [])):
        return True
    return bool(IVD_RE.search(" ".join(p.get("brand", "") + " " + p.get("model", "") for p in a["products"])))


def software(a, fda_events=()):
    if any(p.get("software", "").strip() for p in a["products"]):
        return True
    if any(rc.lower().startswith("software") for e in fda_events for rc in e.get("root_cause", [])):
        return True
    return bool(SOFTWARE_RE.search(a.get("issue", "")))


def implant(a, overseas=()):
    text = " ".join(p.get("brand", "") + " " + p.get("model", "") for p in a["products"])
    text += " " + " ".join(" ".join(o.get("products", [])[:5]) for o in overseas)
    text += " " + " ".join(" ".join(o.get("device_name", [])) for o in overseas)
    return bool(IMPLANT_RE.search(text))
