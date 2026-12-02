#!/bin/bash
# GitHub Actions wrapper for collect.py: calls it once a minute (as cron did on the VM) for DUR seconds, but only from
# the switch-over time (2026-12-08 18:00 NZDT, when the VM collector stops), so the two never double the API calls.
set -u
DUR=${1:-20400}
RUN=$(cd "$(dirname "$0")/.." && pwd)
START=$(TZ=Pacific/Auckland date -d "2026-12-08 18:00" +%s)
if [ -z "${AT_API_KEY:-}" ]; then echo "AT_API_KEY secret not set; nothing collected"; exit 0; fi
if [ $(( START - $(date +%s) )) -gt "$DUR" ]; then echo "before the switch-over (2026-12-08 18:00 NZDT); nothing to do"; exit 0; fi
mkdir -p ~/.config/at; (umask 077; printf '%s' "$AT_API_KEY" > ~/.config/at/key)
end=$(( $(date +%s) + DUR ))
n=0
while [ "$(date +%s)" -lt "$end" ]; do
  if [ "$(date +%s)" -ge "$START" ]; then
    python3 -I "$RUN/code/collect.py" || echo "collect.py exited $?"
    n=$((n + 1))
  fi
  sleep $(( 60 - $(date +%s) % 60 ))
done
rm -f ~/.config/at/key
echo "collector ticks: $n"
