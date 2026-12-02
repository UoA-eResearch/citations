"""Run the specification grid (plan.md sections 0 and 1, order and stopping rule).

  run_grid.py            (from anywhere; works in the PyPSA-Eur checkout)

One builder at a time builds a weather year's composed networks (horizons 2030/2040/2050 = cost years), ahead of the
solves; three solves run at a time (Gurobi, 8 threads each). Near-optimal runs wait for their e100-vopt reference
of the same weather and cost year. A solve that fails is retried once with the numeric-focus option set
(configs/numeric/). No solve or build is launched after STOP. Every launch and outcome goes to results/grid_log.jsonl
(times, exit codes, attempt; no model results).
"""
import datetime as dt
import json
import os
import subprocess
import time
from pathlib import Path
from zoneinfo import ZoneInfo

RUN = Path(__file__).resolve().parents[1]
EUR = Path("/mnt/work/pypsa/pypsa-eur-v2026.09.0")
BIN = EUR / ".pixi/envs/default/bin"
ARCHIVE = RUN / "code/setup/archive_sources.yaml"
LOG = RUN / "results/grid_log.jsonl"
NZ = ZoneInfo("Pacific/Auckland")
STOP = dt.datetime(2026, 12, 6, 12, 0, tzinfo=NZ)
ORDER = [2013, 2021, 2012, 2022, 2020, 2010, 2023, 2024, 2019, 2009]
HORIZONS = [2030, 2040, 2050]
TIER1 = ["e95-vopt", "e95-autarky", "e95-v1.0", "e95-v1.09", "e95-v1.5",
         "e100-vopt", "e100-autarky", "e100-lossless",
         "e100-mga10-wind", "e100-mga10-h2", "e100-mga10-grid", "e100-mga10-battery"]
TIER2 = ["e100-mga8-wind", "e100-mga8-h2", "e100-mga8-grid"]
MAX_SOLVES, SOLVE_CAP, BUILD_CAP = 3, 3 * 3600, 4 * 3600
TMP = Path("/mnt/data/tmp/pypsa-grid")      # linopy writes each LP (~0.5 GB) to TMPDIR; the root disk is too small
ENV = dict(os.environ, PATH=f"{BIN}:{os.environ['PATH']}", TMPDIR=str(TMP))
ENV.pop("DISPLAY", None)


def log(**row):
    row["nz"] = dt.datetime.now(NZ).isoformat(timespec="seconds")
    with open(LOG, "a") as f:
        f.write(json.dumps(row) + "\n")


def solved(run, h):
    return (EUR / "results" / run / "networks" / f"solved_{h}.nc").exists()


def built(y):
    return all((EUR / "resources" / f"w{y}" / "networks" / f"composed_{h}.nc").exists() for h in HORIZONS)


def launch(targets, configs, cores, cap, logname):
    cmd = ["timeout", str(cap), str(BIN / "snakemake"), *targets, "--configfile", str(ARCHIVE), *map(str, configs),
           "--cores", str(cores), "--nolock", "--rerun-triggers", "mtime", "--keep-going", "--rerun-incomplete"]
    out = open(RUN / "results" / "gridlogs" / f"{logname}.log", "ab")
    return subprocess.Popen(cmd, cwd=EUR, env=ENV, stdout=out, stderr=subprocess.STDOUT, start_new_session=True)


class Adopted:
    """A job launched by a previous scheduler instance that is still running (restart without duplicate solves)."""
    def __init__(self, pid):
        self.pid, self.returncode = pid, None

    def poll(self):
        try:
            os.kill(self.pid, 0)
            return None
        except ProcessLookupError:
            self.returncode = 0          # exit code unknown; success is judged by the output file, as for any job
            return 0


def live_jobs():
    """Launches since the previous instance's start without a matching done event, whose process is still alive."""
    if not LOG.exists():
        return {}, None
    rows = [json.loads(l) for l in open(LOG)]
    starts = [i for i, r in enumerate(rows) if r["event"] == "start"]
    rows = rows[starts[-1]:] if starts else rows
    solves, build = {}, None
    for r in rows:
        if r["event"] == "solve_launch":
            solves[(r["year"], r["variant"], r["horizon"])] = (r["attempt"], r["pid"])
        elif r["event"] == "solve_done":
            solves.pop((r["year"], r["variant"], r["horizon"]), None)
        elif r["event"] == "build_launch":
            build = ((r["year"], r["horizon"]), r["pid"])
        elif r["event"] == "build_done":
            build = None
    alive = lambda pid: Adopted(pid).poll() is None          # noqa: E731
    return {k: v for k, v in solves.items() if alive(v[1])}, (build if build and alive(build[1]) else None)


def main():
    (RUN / "results" / "gridlogs").mkdir(parents=True, exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)
    adopt_solves, adopt_build = live_jobs()
    log(event="start", pid=os.getpid(), stop=STOP.isoformat())
    queue = []                                    # (year, variant, horizon) in preregistered order
    for tier in (TIER1, TIER2):
        for y in ORDER:
            for h in HORIZONS:
                queue += [(y, v, h) for v in tier]
    attempts, running, builder, build_attempts = {}, {}, None, {}
    for key, (attempt, pid) in adopt_solves.items():
        running[key], attempts[key] = Adopted(pid), attempt
        queue.remove(key)
        log(event="solve_adopted", year=key[0], variant=key[1], horizon=key[2], attempt=attempt, pid=pid)
    to_build = [(y, h) for y in ORDER for h in HORIZONS
                if not (EUR / 'resources' / f'w{y}' / 'networks' / f'composed_{h}.nc').exists()]
    if adopt_build:
        builder = (adopt_build[0], Adopted(adopt_build[1]))
        to_build = [b for b in to_build if b != adopt_build[0]]
        log(event="build_adopted", year=adopt_build[0][0], horizon=adopt_build[0][1], pid=adopt_build[1])
    while True:
        now = dt.datetime.now(NZ)
        # builder
        if builder and builder[1].poll() is not None:
            (y, h), p = builder
            ok = (EUR / "resources" / f"w{y}" / "networks" / f"composed_{h}.nc").exists()
            log(event="build_done", year=y, horizon=h, code=p.returncode, built=ok)
            builder = None
            if not ok:
                build_attempts[(y, h)] = build_attempts.get((y, h), 1) + 1
                if build_attempts[(y, h)] <= 2:
                    to_build.insert(0, (y, h))
                else:
                    dropped = [k for k in queue if k[0] == y and k[2] == h]
                    queue[:] = [k for k in queue if not (k[0] == y and k[2] == h)]
                    log(event="build_failed", year=y, horizon=h, solves_dropped=len(dropped))
        if builder is None and to_build and now < STOP:
            y, h = to_build.pop(0)
            builder = ((y, h), launch([f"resources/w{y}/networks/composed_{h}.nc"], [RUN / "configs" / f"w{y}_h{h}.yaml"],
                                      12, BUILD_CAP, f"build_w{y}_h{h}"))
            log(event="build_launch", year=y, horizon=h, pid=builder[1].pid)
        # finished solves
        for key, p in list(running.items()):
            if p.poll() is None:
                continue
            y, v, h = key
            ok = solved(f"w{y}-{v}", h)
            log(event="solve_done", year=y, variant=v, horizon=h, attempt=attempts[key], code=p.returncode, solved=ok)
            del running[key]
            if not ok and attempts[key] < 2:
                queue.insert(0, key)              # retry next with the numeric-focus set
            elif not ok:
                log(event="solve_failed", year=y, variant=v, horizon=h)
        # launch solves
        if now < STOP:
            for key in list(queue):
                if len(running) >= MAX_SOLVES:
                    break
                y, v, h = key
                if solved(f"w{y}-{v}", h):
                    queue.remove(key); continue
                if not (EUR / "resources" / f"w{y}" / "networks" / f"composed_{h}.nc").exists():
                    continue
                if "mga" in v and not solved(f"w{y}-e100-vopt", h):
                    if attempts.get((y, "e100-vopt", h), 0) >= 2 and (y, "e100-vopt", h) not in running \
                            and (y, "e100-vopt", h) not in queue:
                        queue.remove(key); log(event="solve_skipped", year=y, variant=v, horizon=h, reason="reference failed")
                    continue
                queue.remove(key)
                attempts[key] = attempts.get(key, 0) + 1
                cfgdir = RUN / "configs" / ("numeric" if attempts[key] == 2 else "")
                running[key] = launch([f"results/w{y}-{v}/networks/solved_{h}.nc"], [cfgdir / f"w{y}-{v}_h{h}.yaml"],
                                      8, SOLVE_CAP, f"solve_w{y}-{v}_{h}_a{attempts[key]}")
                log(event="solve_launch", year=y, variant=v, horizon=h, attempt=attempts[key], pid=running[key].pid)
        if not running and builder is None and (not queue or now >= STOP):
            log(event="end", remaining=len(queue), past_stop=now >= STOP)
            break
        time.sleep(30)


if __name__ == "__main__":
    main()
