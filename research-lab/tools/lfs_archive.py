#!/usr/bin/env python3
"""Archive irreplaceable in-progress collections into git (Git LFS) before the VM allocation ends (2026-12-09).

Bundles are tar streams compressed with zstd -19 --long=31 (consecutive snapshots are near-identical, so long-range
matching shrinks them 10-20x). A bundle is written once and never rewritten (closed days / closed weeks only), so no
LFS object is superseded. Every bundle is verified after writing:
  - AT GTFS-Realtime: one bundle per COMPLETED day of data/gtfsrt/<day>/ holding each response DECOMPRESSED (the
    collector's index records the sha256 of the raw response body); verification re-reads the bundle and checks every
    member's sha256 against the index lines. Weekly index files are copied as plain text; static GTFS zips are copied
    as-is (LFS) with SHA256SUMS and versions.jsonl.
  - NZ speed-limit register snapshots: one bundle per COMPLETED ISO week of data/nslr_snapshots/ (JSON decompressed,
    parquet as-is); verification compares the member sha256s with the source files' content.
  - Small one-off inputs (static GTFS snapshot, coverage and waitlist inputs, sealed crash file): one bundle per run.

  lfs_archive.py [--final]     (--final also bundles today's partial day and the current week; use at shutdown)
Writes a manifest (archive/MANIFEST.tsv) per run; idempotent.
"""
import gzip
import hashlib
import io
import json
import subprocess
import sys
import tarfile
from datetime import date, timedelta
from pathlib import Path

ROOT = Path("/mnt/citations/research-lab/runs")
FINAL = "--final" in sys.argv
TODAY = date.today()


def zstd_write(tar_bytes_iter, out: Path):
    tmp = out.with_suffix(out.suffix + ".tmp")
    p = subprocess.Popen(["zstd", "-19", "--long=31", "-T8", "-q", "-f", "-o", str(tmp)], stdin=subprocess.PIPE)
    with tarfile.open(fileobj=p.stdin, mode="w|") as tf:
        for name, data, mtime in tar_bytes_iter:
            ti = tarfile.TarInfo(name); ti.size = len(data); ti.mtime = mtime; ti.mode = 0o644
            tf.addfile(ti, io.BytesIO(data))
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError(f"zstd failed for {out}")
    tmp.rename(out)


def read_bundle(path: Path):
    p = subprocess.Popen(["zstd", "-dc", "--long=31", str(path)], stdout=subprocess.PIPE)
    with tarfile.open(fileobj=p.stdout, mode="r|") as tf:
        for m in tf:
            yield m.name, tf.extractfile(m).read()
    if p.wait() != 0:
        raise RuntimeError(f"zstd -d failed for {path}")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def manifest_add(arc: Path, line: str):
    with open(arc / "MANIFEST.tsv", "a") as f:
        f.write(line + "\n")


def at_feed():
    run = ROOT / "movement-akl-crl-full-timetable-reliability"
    data, arc = run / "data", run / "archive"
    (arc / "gtfsrt").mkdir(parents=True, exist_ok=True); (arc / "static").mkdir(exist_ok=True)
    expected = {}
    for idx in sorted((data / "gtfsrt").glob("index_*.jsonl")):
        for line in open(idx):
            r = json.loads(line)
            if r.get("file") and r.get("sha256"):
                expected[r["file"][:-3] if r["file"].endswith(".gz") else r["file"]] = r["sha256"]
        (arc / "gtfsrt" / idx.name).write_bytes(idx.read_bytes())          # plain text, appended daily
    for day in sorted(p for p in (data / "gtfsrt").iterdir() if p.is_dir()):
        d = date.fromisoformat(day.name)
        out = arc / "gtfsrt" / f"gtfsrt_{day.name}.tar.zst"
        if out.exists() or (d >= TODAY and not FINAL):
            continue
        files = sorted(day.iterdir())
        def members():
            for f in files:
                raw = gzip.decompress(f.read_bytes()) if f.suffix == ".gz" else f.read_bytes()
                yield f"gtfsrt/{day.name}/{f.name[:-3] if f.suffix == '.gz' else f.name}", raw, int(f.stat().st_mtime)
        zstd_write(members(), out)
        n = bad = unindexed = 0
        for name, b in read_bundle(out):
            n += 1
            e = expected.get(name)
            if e is None:
                unindexed += 1
            elif e != sha(b):
                bad += 1
        if n != len(files) or bad:
            out.unlink(); raise RuntimeError(f"verification failed for {out}: {n}/{len(files)} members, {bad} bad")
        manifest_add(arc, f"gtfsrt\t{day.name}\t{n}\t{out.stat().st_size}\t{sha(out.read_bytes())}\tunindexed={unindexed}\tverified")
        print(f"{out.name}: {n} files, {out.stat().st_size / 1e6:.1f} MB, verified ({unindexed} without index line)")
    for f in sorted((data / "static").iterdir()):
        dst = arc / "static" / f.name
        if f.suffix == ".part" or (f.suffix == ".zip" and dst.exists()):
            continue
        dst.write_bytes(f.read_bytes())
    (arc / "logs").mkdir(exist_ok=True)                # collector log: failed polls and static downloads
    for f in sorted((run / "logs").glob("*.log")):
        (arc / "logs" / f.name).write_bytes(f.read_bytes())


def nslr():
    run = ROOT / "auckland-nz-speed-limit-reversal-crashes"
    src, arc = run / "data" / "nslr_snapshots", run / "archive"
    (arc / "nslr").mkdir(parents=True, exist_ok=True)
    weeks = {}
    for f in sorted(src.iterdir()):
        try:
            d = date.fromisoformat(f.name[:10])
        except ValueError:
            continue
        y, w, _ = d.isocalendar()
        weeks.setdefault(f"{y}-W{w:02d}", []).append(f)
    cur_y, cur_w, _ = TODAY.isocalendar(); current = f"{cur_y}-W{cur_w:02d}"
    for wk, files in sorted(weeks.items()):
        out = arc / "nslr" / f"nslr_{wk}.tar.zst"
        if out.exists() or (wk == current and not FINAL):
            continue
        srcsha = {}
        def members():
            for f in files:
                raw = gzip.decompress(f.read_bytes()) if f.suffix == ".gz" else f.read_bytes()
                name = f"nslr/{f.name[:-3] if f.suffix == '.gz' else f.name}"
                srcsha[name] = sha(raw)
                yield name, raw, int(f.stat().st_mtime)
        zstd_write(members(), out)
        ok = all(srcsha.get(n) == sha(b) for n, b in read_bundle(out))
        if not ok:
            out.unlink(); raise RuntimeError(f"verification failed for {out}")
        manifest_add(arc, f"nslr\t{wk}\t{len(files)}\t{out.stat().st_size}\t{sha(out.read_bytes())}\tverified")
        print(f"{out.name}: {len(files)} files, {out.stat().st_size / 1e6:.1f} MB, verified")
    for f in (src / "cron.log", src / "daemon.log"):
        if f.exists():
            (arc / "nslr" / f.name).write_bytes(f.read_bytes())


def one_off(run_id, paths, label):
    run = ROOT / run_id; arc = run / "archive"; arc.mkdir(exist_ok=True)
    out = arc / f"{label}.tar.zst"
    if out.exists():
        return
    files = sorted(q for p in paths for q in ([p] if p.is_file() else sorted(x for x in p.rglob("*") if x.is_file())))
    srcsha = {}
    def members():
        for f in files:
            b = f.read_bytes(); name = str(f.relative_to(run)); srcsha[name] = sha(b)
            yield name, b, int(f.stat().st_mtime)
    zstd_write(members(), out)
    if not all(srcsha.get(n) == sha(b) for n, b in read_bundle(out)):
        out.unlink(); raise RuntimeError(f"verification failed for {out}")
    manifest_add(arc, f"{label}\t{TODAY}\t{len(files)}\t{out.stat().st_size}\t{sha(out.read_bytes())}\tverified")
    print(f"{run_id}/{out.name}: {len(files)} files, {out.stat().st_size / 1e6:.1f} MB, verified")


def main():
    at_feed()
    nslr()
    s = ROOT / "auckland-nz-speed-limit-reversal-crashes" / "data"
    one_off("auckland-nz-speed-limit-reversal-crashes", [s / "sealed", s / "raw", s / "segments.parquet", s / "seg_class.parquet",
            s / "hist_segments.parquet", s / "hist_crashpts_pre.parquet"] + sorted(s.glob("crashes_pre*.parquet")), "inputs_and_sealed")
    one_off("auckland-nz-crl-structural-uplift-prereg", [ROOT / "auckland-nz-crl-structural-uplift-prereg" / "data"], "data")
    one_off("auckland-nz-immunisation-cascade-forecast", [ROOT / "auckland-nz-immunisation-cascade-forecast" / "data"], "data")
    one_off("auckland-nz-equity-adjustor-waitlist-did", [ROOT / "auckland-nz-equity-adjustor-waitlist-did" / "data"], "data")
    r = ROOT / "energy-movement-rooftop-solar-equity-cost-shift" / "data" / "raw"   # the EA keeps no history
    one_off("energy-movement-rooftop-solar-equity-cost-shift", [r / "snapshots", r / "census", r / "nzdep", r / "ea",
            r / "comcom", r / "manifest.tsv"], "inputs_20261205")
    one_off("energy-movement-rooftop-solar-equity-cost-shift", [r / "sa2", r / "pvgis"], "inputs_20261206")
    m = ROOT / "ancestral-maori-placename-orthography-propagation" / "data" / "archive"   # code/archive_prep.py
    one_off("ancestral-maori-placename-orthography-propagation", [m], "inputs_20261206")
    w = ROOT / "future-health-waitlist-validation-sweeps" / "data" / "raw"   # Health NZ replaces the rolling extract
    one_off("future-health-waitlist-validation-sweeps", [w], "inputs_20261206")
    x = ROOT / "frontier-xrd-domain-randomised-sim2real" / "data"   # D4: review without weights on a new machine
    if (x / "eval_probs_main.npz").exists():
        one_off("frontier-xrd-domain-randomised-sim2real", [x / "eval_probs_main.npz"], "eval_probs_main")


if __name__ == "__main__":
    main()
