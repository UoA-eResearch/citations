#!/bin/sh
# Launch the confirmatory checks, one detached process per repository; PIDs in logs/checks.pids (plan section 6).
R=/mnt/citations/research-lab/runs/trust-availability-reviewer-only-links
cd "$R" || exit 1
: > logs/checks.pids
for repo in osf zenodo figshare_api dryad mendeley; do
  nohup timeout 30h python3 -I "$R/code/check.py" "$repo" main > "$R/logs/check_$repo.log" 2>&1 &
  echo "$repo $!" >> logs/checks.pids
done
nohup env -u DISPLAY timeout 30h /mnt/citations/impact/.venv/bin/python -I "$R/code/check.py" figshare_s main > "$R/logs/check_figshare_s.log" 2>&1 &
echo "figshare_s $!" >> logs/checks.pids
cat logs/checks.pids
