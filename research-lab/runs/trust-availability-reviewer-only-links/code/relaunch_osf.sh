#!/bin/sh
# D6: when the first OSF checker (PID given) exits at its 30 h cap, relaunch it on the same code until the plan's
# stopping time (2026-12-08 09:00 NZDT). check.py skips targets already in data/checks/osf.jsonl.
R=/mnt/citations/research-lab/runs/trust-availability-reviewer-only-links
OLD=$1
while kill -0 "$OLD" 2>/dev/null; do sleep 30; done
sleep 10
END=$(TZ=Pacific/Auckland date -d '2026-12-08 09:00' +%s)
LEFT=$(( END - $(date +%s) ))
[ "$LEFT" -gt 60 ] || { echo "no time left"; exit 0; }
cd "$R" || exit 1
nohup timeout "$LEFT" python3 -I "$R/code/check.py" osf main > "$R/logs/check_osf_2.log" 2>&1 &
echo "osf $!" >> "$R/logs/checks.pids"
echo "relaunched osf as $! at $(TZ=Pacific/Auckland date '+%Y-%m-%d %H:%M') for ${LEFT}s"
