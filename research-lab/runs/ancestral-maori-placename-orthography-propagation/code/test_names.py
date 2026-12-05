"""Constructed cases for the fidelity classifier and folding key (plan.md section 3). Run: python3 -I code/test_names.py"""
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from names import classify, double_vowel, fold, strip_macrons  # noqa: E402

D = lambda s: unicodedata.normalize("NFD", s)  # noqa: E731
CASES = [
    # (platform name, reference, expected class)
    ("Taupō", "Taupō", "exact"),
    (D("Taupō"), "Taupō", "exact"),                       # decomposed macron is still exact (NFC)
    ("Taupo", "Taupō", "unmacronised"),
    ("Taupoo", "Taupō", "double-vowel"),
    ("Taupõ", "Taupō", "other"),                          # tilde, not macron
    ("Taupô", "Taupō", "other"),                          # circumflex
    ("taupō", "Taupō", "other"),                          # case differs
    ("Lake Taupō", "Taupō", "other"),
    ("", "Taupō", "absent"),
    (None, "Taupō", "absent"),
    ("   ", "Taupō", "absent"),
    ("Ōtaki", "Ōtaki", "exact"),
    ("Otaki", "Ōtaki", "unmacronised"),
    ("Ootaki", "Ōtaki", "double-vowel"),
    ("OOtaki", "Ōtaki", "other"),
    ("Castle Island / Ngātūturu", "Castle Island / Ngātūturu", "exact"),
    ("Castle Island / Ngatuturu", "Castle Island / Ngātūturu", "unmacronised"),
    ("Castle Island", "Castle Island / Ngātūturu", "other"),
    ("Ngātūturu", "Castle Island / Ngātūturu", "other"),
    ("Castle Island/Ngātūturu", "Castle Island / Ngātūturu", "other"),   # spacing differs
    ("Āpiti Stream", "Āpiti Stream", "exact"),
    ("Apiti Stream", "Āpiti Stream", "unmacronised"),
    ("Aapiti Stream", "Āpiti Stream", "double-vowel"),
    ("Āpiti Stream ", "Āpiti Stream", "exact"),           # trailing space stripped
    ("Motu-whāngai-kīrehe Island", "Motu-whāngai-kīrehe Island", "exact"),
    ("Motu-whangai-kirehe Island", "Motu-whāngai-kīrehe Island", "unmacronised"),
    ("Motu-whaangai-kiirehe Island", "Motu-whāngai-kīrehe Island", "double-vowel"),
    ("Motu-whāngai-kirehe Island", "Motu-whāngai-kīrehe Island", "other"),  # one macron missing
    ("Awahōhonu Stream", "Awahōhonu Stream", "exact"),
    ("Awahohonu Stream", "Awahōhonu Stream", "unmacronised"),
]
FOLD = [
    # (a, b, same key?)
    ("Taupō", "Taupo", True),
    ("Taupō", "Taupoo", True),
    ("Taupō", "TAUPO", True),
    ("Castle Island / Ngātūturu", "Castle Island/Ngatuturu", True),
    ("Motu-whāngai-kīrehe Island", "Motu whangai kirehe Island", True),
    ("Waimate Stream", "Waimate Stream", True),
    ("Waimate Stream", "Waimata Stream", False),
    ("Āpiti Stream", "Apiti Bay", False),
    ("Awahōhonu Stream", "Awahohonu", False),
    ("Ōtaki", "Otaki River", False),
]


def main():
    bad = 0
    for name, ref, want in CASES:
        got = classify(name, ref)
        if got != want:
            bad += 1
            print(f"CLASS FAIL {name!r} vs {ref!r}: got {got}, want {want}")
    for a, b, want in FOLD:
        got = fold(a) == fold(b)
        if got != want:
            bad += 1
            print(f"FOLD FAIL {a!r} ~ {b!r}: got {got}, want {want}")
    assert double_vowel("Ōtaki") == "Ootaki" and strip_macrons("Ōtaki") == "Otaki"
    print(f"{len(CASES)} class cases, {len(FOLD)} fold cases, {bad} failures")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
