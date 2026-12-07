#!/bin/sh
# Main travel-time runs on the 2 arc-minute grid: H1/H2 sources, S6 shifted sources, S7 capitals.
cd "$(dirname "$0")/.." || exit 1
venv/bin/python -I code/travel.py run || exit 1
venv/bin/python -I code/travel.py points results/tables/sources_s6.csv results/tables/travel_times_s6.csv || exit 1
venv/bin/python -I code/travel.py capitals || exit 1
echo "all travel runs done"
