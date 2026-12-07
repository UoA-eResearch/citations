#!/bin/bash
# (bash: dash's kill rejects "--", which made the first watchdog exit at once.)
# Hard cap for a job whose own cap had to be replaced: at DEADLINE (epoch s), TERM the recorded process group.
#   nohup code/watchdog.sh PGID DEADLINE_EPOCH > logs/watchdog_<tag>.log 2>&1 &
PG=$1; DL=$2
while [ "$(date +%s)" -lt "$DL" ]; do
  kill -0 -- "-$PG" 2>/dev/null || { echo "group $PG gone $(date '+%F %T')"; exit 0; }
  sleep 30
done
echo "deadline reached $(date '+%F %T'); TERM group $PG"; kill -TERM -- "-$PG" 2>/dev/null; exit 0
