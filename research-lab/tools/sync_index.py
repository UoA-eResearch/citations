#!/usr/bin/env python3
"""Copy leads.json into the explorer's embedded data block in index.html.

The Golden Quadrant explorer (index.html) carries its own copy of leads.json in
<script type="application/json" id="data">, serialised compactly. Run this after every change to leads.json, then
rebuild and republish the claude.ai artifact (build_artifact.py).

Usage:  python3 -I research-lab/tools/sync_index.py           # update index.html
        python3 -I research-lab/tools/sync_index.py --check   # exit 1 if index.html is out of date; writes nothing
"""
import json
import re
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
BLOCK = re.compile(r'(<script type="application/json" id="data">)(.*?)(</script>)', re.S)


def main():
    page = (LAB / "index.html").read_text()
    data = json.dumps(json.loads((LAB / "leads.json").read_text()), separators=(",", ":"))
    if re.search(r"</script", data, re.I):
        sys.exit("leads.json contains '</script', which would end the data block early")
    m = BLOCK.search(page)
    if not m:
        sys.exit("no data block found in index.html")
    if m.group(2) == data:
        print("index.html is in sync with leads.json")
        return
    if "--check" in sys.argv:
        print("index.html is OUT OF SYNC with leads.json")
        sys.exit(1)
    (LAB / "index.html").write_text(page[:m.start(2)] + data + page[m.end(2):])
    print("index.html updated from leads.json")


if __name__ == "__main__":
    main()
