#!/bin/sh
# Two download streams at most (plan.md section 6). Stream A waits for the station fetch (PID $1), then primary.
# Stream B: pilot (IC 2011), then the rest of the secondary sample. Each stream is capped at 14 h.
cd "$(dirname "$0")/.." || exit 1
( while kill -0 "$1" 2>/dev/null; do sleep 20; done
  timeout 14h python3 -I code/fetch.py primary > logs/fetch_primary.log 2>&1
  echo "EXIT primary $?" >> logs/fetch_primary.log ) &
echo "streamA $!" > logs/fetch_chain.pids
( timeout 14h python3 -I code/fetch.py pilot > logs/fetch_pilot.log 2>&1
  echo "EXIT pilot $?" >> logs/fetch_pilot.log
  timeout 14h python3 -I code/fetch.py secondary > logs/fetch_secondary.log 2>&1
  echo "EXIT secondary $?" >> logs/fetch_secondary.log ) &
echo "streamB $!" >> logs/fetch_chain.pids
wait
