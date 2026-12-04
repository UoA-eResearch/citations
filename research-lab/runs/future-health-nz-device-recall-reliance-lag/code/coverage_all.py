"""G2: merge every stage into results/tables/coverage.json (crawl, TGA months, parse, matcher LLM calls).

  python3 -I code/coverage_all.py
"""
import json
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
TAB = RUN / "results" / "tables"
sys.path.insert(0, str(RUN.parents[1] / "tools"))
from coverage import Coverage  # noqa: E402

out = TAB / "coverage.json"
if out.exists():
    out.unlink()
for f in ("coverage_crawl.json", "coverage_parse.json", "coverage_matcher_primary.json", "coverage_matcher_pilot.json"):
    p = TAB / f
    if not p.exists():
        continue
    for stage, d in json.loads(p.read_text()).items():
        cov = Coverage(stage, out, allowed=())
        cov.add_counts(ok=d["ok"], drops=d["drop_reasons"])
        cov.save()
# TGA months: counted from the files' own content (tga_month_checks.json, written by parse_sources.py), not from the
# extractor's log, which a second concurrent extractor session corrupted (D1). A month is ok if its file exists and
# every dated row falls inside that month.
mc = json.loads((TAB / "tga_month_checks.json").read_text())
expected = [f"{y}-{m:02d}" for y in range(2012, 2027) for m in range(1, 13) if (2012, 7) <= (y, m) <= (2026, 11)]
cov = Coverage("TGA monthly exports (Medical Device), Jul 2012 - Nov 2026, validated by content", out, allowed=())
drops = {}
for m in expected:
    if m not in mc:
        drops["no file"] = drops.get("no file", 0) + 1
    elif mc[m]["outside_month"]:
        drops["rows outside the month"] = drops.get("rows outside the month", 0) + 1
cov.add_counts(ok=len(expected) - sum(drops.values()), drops=drops)
cov.save()
print(json.dumps(json.loads(out.read_text()), indent=1)[:3000])
