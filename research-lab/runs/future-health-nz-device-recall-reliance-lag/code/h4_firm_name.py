"""H4 sensitivity (D5 item 5, made mechanical in D6): is a Pharmac brand string really a firm name?

A matching brand counts as a firm name if firm_core(brand) is non-empty and is
  (a) firm_core(s) for some supplier s on the Pharmac schedule used for H4 (the 1 February 2027 schedule), or
  (b) a key or a value in code/firm_aliases.tsv.
There is no word-count test, so two-word names ("ge healthcare", "boston scientific") and alias keys ("bd") count.
The H4 sensitivity excludes recalls all of whose matching brands are firm names. It does not decide H4.

  venv/bin/python -I code/h4_firm_name.py      (self-test on fixed examples; reads no H4 data)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import match as M  # noqa: E402

ALIAS_TERMS = set(M.ALIASES) | set(M.ALIASES.values())


def is_firm_name(brand, supplier_cores):
    c = M.firm_core(brand)
    return bool(c) and (c in supplier_cores or c in ALIAS_TERMS)


def supplier_cores(supplier_names):
    return {c for c in (M.firm_core(s) for s in supplier_names) if c}


if __name__ == "__main__":
    sup = supplier_cores(["GE Healthcare Limited", "Boston Scientific (NZ) Ltd", "Becton Dickinson Limited",
                          "Medtronic New Zealand Limited"])
    cases = {"bd": True, "BD": True, "ge healthcare": True, "Boston Scientific": True, "Medtronic": True,
             "becton dickinson": True, "Accu-Chek Guide": False, "Freestyle Libre": False}
    bad = [(b, want, is_firm_name(b, sup), M.firm_core(b)) for b, want in cases.items() if is_firm_name(b, sup) != want]
    for b, want in cases.items():
        print(f"{b!r:22} core={M.firm_core(b)!r:14} firm_name={is_firm_name(b, sup)}")
    assert not bad, bad
    print("self-test passed")
