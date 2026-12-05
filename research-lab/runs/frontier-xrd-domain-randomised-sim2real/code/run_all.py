"""Run the 36 main training runs (plan.md sections 3 and 6), at most --conc at a time on the one GPU.

  nohup venv/bin/python -I code/run_all.py [--conc 4] > logs/run_all.log 2>&1 &

Order follows plan.md section 6's dropping rule: A and B (seeds 0-2) first, then every C arm at seed 0, then seed 1,
then seed 2; so if time runs out, C-arm seed 2 goes first, then C-arm seed 1. Resumable: a run whose
results/tables/synval/main/<arm>_s<seed>.json exists is skipped. No new run starts after the deadline minus 70 min,
and every run has train.py's 3-hour cap plus a 3 h 10 min hard timeout.
"""
import argparse
import subprocess
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
NZDT = timezone(timedelta(hours=13))
DEADLINE = datetime(2026, 12, 8, 8, 0, tzinfo=NZDT)
JOBS = [(arm, s) for s in (0, 1, 2) for arm in ("A", "B")] + \
       [(f"C{k}", s) for s in (0, 1, 2) for k in range(1, 11)]


def done(arm, s):
    return (RUN / "results" / "tables" / "synval" / "main" / f"{arm}_s{s}.json").exists()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--conc", type=int, default=4)
    a = ap.parse_args()
    queue = [j for j in JOBS if not done(*j)]
    running = {}
    print(f"{datetime.now(NZDT):%Y-%m-%d %H:%M} start: {len(queue)} runs queued, concurrency {a.conc}", flush=True)
    while queue or running:
        for j, p in list(running.items()):
            if p.poll() is not None:
                print(f"{datetime.now(NZDT):%Y-%m-%d %H:%M} finished {j[0]}_s{j[1]} exit {p.returncode}"
                      f"{'' if done(*j) else ' (NO RESULT)'}", flush=True)
                del running[j]
        while queue and len(running) < a.conc:
            if datetime.now(NZDT) > DEADLINE - timedelta(minutes=70):
                print(f"deadline: not starting {len(queue)} queued runs: {queue}", flush=True)
                queue = []
                break
            arm, s = queue.pop(0)
            log = open(RUN / "logs" / f"main_{arm}_s{s}.log", "w")
            p = subprocess.Popen(["timeout", "11400", str(RUN / "venv" / "bin" / "python"), "-I",
                                  str(RUN / "code" / "train.py"), "--arm", arm, "--seed", str(s), "--tag", "main",
                                  "--max-minutes", "180"], stdout=log, stderr=subprocess.STDOUT, cwd=RUN)
            running[(arm, s)] = p
            print(f"{datetime.now(NZDT):%Y-%m-%d %H:%M} started {arm}_s{s} pid {p.pid}", flush=True)
        time.sleep(20)
    print(f"{datetime.now(NZDT):%Y-%m-%d %H:%M} ALL DONE: {sum(done(*j) for j in JOBS)}/{len(JOBS)} runs have results",
          flush=True)


if __name__ == "__main__":
    main()
