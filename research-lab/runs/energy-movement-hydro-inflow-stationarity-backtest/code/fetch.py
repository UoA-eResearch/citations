"""Download the HMD inputs named in plan.md section 0 (EA public blob, no key) into data/raw/, with SHA256SUMS.

  python3 -I code/fetch.py

Prints file names and byte counts only: no flow values.
"""
import hashlib
import re
import urllib.parse
import urllib.request
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
RAW = RUN / "data" / "raw"
BASE = "https://emidatasets.blob.core.windows.net/publicdata"
ROOT = "Datasets/Environment/HydrologicalModellingDataset/"
LAKES = ["NI_TPO_Natural_LakeTaupo_Inflow", "NI_WKA_Natural_LakeWaikaremoana_Inflow", "SI_TEK_Natural_LakeTekapo_Inflow",
         "SI_PKI_Natural_LakePukaki_Inflow", "SI_OHU_Natural_LakeOhau_Inflow", "SI_HWE_Natural_LakeHawea_Inflow",
         "SI_WAN_Natural_LakeWanaka_Outflow", "SI_TAU_Natural_LakeTeAnau_Inflow",
         "SI_MAN_Natural_LakeManapouri(NoMararoaSpill)_Inflow"]


def listing(prefix):
    url = f"{BASE}?restype=container&comp=list&prefix={urllib.parse.quote(ROOT + prefix)}"
    with urllib.request.urlopen(url, timeout=60) as r:
        return re.findall(r"<Name>([^<]+)</Name>", r.read().decode())


def want(name):
    f = name.split("/")[-1]
    if "2_Flows_20251231/" in name:
        return any(f.startswith(s) for s in LAKES) or f.startswith("FileIndex_Flows") or f.startswith("2 HMD Report 2")
    if "1_InfrastructureAndHydroConstraintAttributes/" in name:
        return f.endswith(".pdf") or f.startswith("20251231_")
    return False


def main():
    names = [n for p in ("2_Flows_20251231/", "1_InfrastructureAndHydroConstraintAttributes/") for n in listing(p) if want(n)]
    RAW.mkdir(parents=True, exist_ok=True)
    sums = []
    for n in names:
        out = RAW / n.split(ROOT, 1)[1]
        out.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(f"{BASE}/{urllib.parse.quote(n)}", timeout=300) as r:
            b = r.read()
        out.write_bytes(b)
        sums.append(f"{hashlib.sha256(b).hexdigest()}  {out.relative_to(RAW)}")
        print(f"{len(b):>10,d}  {out.relative_to(RAW)}")
    (RAW / "SHA256SUMS").write_text("\n".join(sums) + "\n")
    lakes_found = sum(1 for n in names if any(s in n for s in LAKES))
    print(f"{len(names)} files; {lakes_found} of {len(LAKES)} lake series")
    assert lakes_found == len(LAKES), "a lake series is missing"


if __name__ == "__main__":
    main()
