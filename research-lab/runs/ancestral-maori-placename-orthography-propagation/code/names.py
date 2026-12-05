"""Name folding and fidelity classes (plan.md section 0). Standard library only."""
import re
import unicodedata

MACRON = "̄"
_VOWELS = "aeiouAEIOU"


def nfc(s):
    return unicodedata.normalize("NFC", s or "")


def strip_macrons(s):
    """Remove macrons only, keep everything else (NFC result)."""
    d = unicodedata.normalize("NFD", s or "")
    return unicodedata.normalize("NFC", d.replace(MACRON, ""))


def double_vowel(s):
    """Write each macronised vowel as a doubled plain vowel: Taupō -> Taupoo, Ōtaki -> Ootaki."""
    out = []
    for ch in unicodedata.normalize("NFD", s or ""):
        if ch == MACRON and out and out[-1] in _VOWELS:
            out.append(out[-1].lower())
        else:
            out.append(ch)
    return unicodedata.normalize("NFC", "".join(out))


def fold(s):
    """Matching key: drop all combining marks, case-fold, collapse doubled vowels, drop non-alphanumerics."""
    d = unicodedata.normalize("NFD", s or "")
    d = "".join(ch for ch in d if not unicodedata.combining(ch)).casefold()
    d = re.sub(r"([aeiou])\1", r"\1", d)
    return re.sub(r"[^0-9a-z]", "", d)


def classify(name, ref):
    """exact / double-vowel / unmacronised / other / absent, for an OSM (or other platform) name against ref."""
    if name is None or str(name).strip() == "":
        return "absent"
    n, r = nfc(name).strip(), nfc(ref).strip()
    if n == r:
        return "exact"
    if n == double_vowel(r):
        return "double-vowel"
    if n == strip_macrons(r):
        return "unmacronised"
    return "other"


def has_macron(s):
    return MACRON in unicodedata.normalize("NFD", s or "")
