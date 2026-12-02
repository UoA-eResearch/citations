#!/bin/bash
# Nightly until the VM allocation ends (2026-12-09): bundle newly completed days/weeks (lfs_archive.py), then commit
# ONLY the archive paths (pathspec commit: other staged work is left alone) and push. Logged to the run's archive.
set -u
cd /mnt/citations || exit 1
exec 9>/tmp/lfs_archive.lock; flock -n 9 || { echo "$(date -Is) another archive run holds the lock"; exit 0; }
LOG=/mnt/citations/research-lab/runs/movement-akl-crl-full-timetable-reliability/archive/nightly.log
{
  echo "== $(date -Is) start"
  python3 -I research-lab/tools/lfs_archive.py "$@" || { echo "archive FAILED"; exit 1; }
  P="research-lab/runs/movement-akl-crl-full-timetable-reliability/archive research-lab/runs/auckland-nz-speed-limit-reversal-crashes/archive"
  git add $P
  if ! git diff --cached --quiet -- $P; then
    git -c user.name=Claude -c user.email=noreply@anthropic.com commit -q -m "research-lab: nightly LFS archive of the AT GTFS-Realtime feed and NZ speed-limit register snapshots ($(date +%F))

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01F4XU94RLz4kFVSs5LcJjTK" -- $P && echo "committed $(git log --oneline -1 | cut -c1-12)"
  fi
  for i in 1 2 3; do timeout 1800 git push -q origin main && { echo "pushed"; break; }; echo "push attempt $i failed"; sleep 60; done
  echo "== $(date -Is) end"
} >> "$LOG" 2>&1
