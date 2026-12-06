"""Fill each lead's date_scouted and date_published in research-lab/leads.json (standard library only).

  python3 -I research-lab/tools/lead_dates.py            # fill missing dates, write leads.json
  python3 -I research-lab/tools/lead_dates.py --check    # exit 1 if a lead lacks a date it should have

- date_scouted: the NZ date of the first commit whose leads.json contains the lead. A lead not yet in any commit
  gets today's date.
- date_published: the NZ date of the first commit whose leads.json gives the lead a report_url (the publishing
  checklist sets report_url at publication, so this is when the report appeared in the explorer). A lead with a
  report_url not yet committed gets today's date. Leads without a report_url have none.

Existing values are never overwritten, so a date can be corrected by hand. Run it before sync_index.py whenever
leads are added or published.
"""
import datetime as dt
import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
REL = "research-lab/leads.json"
LEADS = REPO / REL


def git(*args):
    env = dict(os.environ, TZ="Pacific/Auckland")
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, check=True, env=env).stdout


def history():
    """{id: first date seen}, {id: first date with a report_url}, from oldest to newest commit."""
    log = git("log", "--reverse", "--format=%H %ad", "--date=format-local:%Y-%m-%d", "--", REL).split("\n")
    seen, pub = {}, {}
    for line in filter(None, log):
        sha, day = line.split()
        try:
            data = json.loads(git("show", f"{sha}:{REL}"))
        except (subprocess.CalledProcessError, json.JSONDecodeError):
            continue
        leads = data["leads"] if isinstance(data, dict) else data
        for lead in leads:
            i = lead.get("id")
            if not i:
                continue
            seen.setdefault(i, day)
            if lead.get("report_url"):
                pub.setdefault(i, day)
    return seen, pub


def main():
    data = json.loads(LEADS.read_text())
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=13))).date().isoformat()  # NZDT; good enough for a day
    seen, pub = history()
    filled = {"date_scouted": 0, "date_published": 0}
    missing = []
    for lead in data["leads"]:
        if not lead.get("date_scouted"):
            missing.append((lead["id"], "date_scouted"))
            lead["date_scouted"] = seen.get(lead["id"], today)
            filled["date_scouted"] += 1
        if lead.get("report_url") and not lead.get("date_published"):
            missing.append((lead["id"], "date_published"))
            lead["date_published"] = pub.get(lead["id"], today)
            filled["date_published"] += 1
    if "--check" in sys.argv:
        for i, k in missing:
            print(f"missing {k}: {i}")
        sys.exit(1 if missing else 0)
    LEADS.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")  # the file's existing style
    print("filled", filled)


if __name__ == "__main__":
    main()
