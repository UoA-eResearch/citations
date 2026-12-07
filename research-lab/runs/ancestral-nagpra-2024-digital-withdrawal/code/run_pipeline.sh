#!/bin/bash
# Driver: extract each DPLA month once its fetch manifest exists; then fetch and extract 2025-04 (t1 set).
# Usage: bash code/run_pipeline.sh FETCH_PID
set -u
cd "$(dirname "$0")/.."
FPID=$1
for m in 2023-10 2024-04 2023-04 2022-10 2022-04; do
  while [ ! -f data/dpla/$m/manifest.json ]; do
    if ! kill -0 $FPID 2>/dev/null; then echo "fetch $FPID ended without manifest for $m"; exit 2; fi
    sleep 30
  done
  echo "$(date '+%H:%M') extract $m"
  venv/bin/python -I code/extract_dpla.py data/dpla/$m data/slim/dpla_$m --workers 24 || { echo "extract $m failed"; exit 3; }
done
echo "$(date '+%H:%M') fetch 2025-04 (t1 set)"
timeout 14400 venv/bin/python -I code/fetch_dpla.py data/dpla 2025/04 --set t1 --workers 160 || { echo "fetch 2025-04 failed"; exit 4; }
venv/bin/python -I code/extract_dpla.py data/dpla/2025-04 data/slim/dpla_2025-04 --workers 24 --no-classify || { echo "extract 2025-04 failed"; exit 5; }
echo "$(date '+%H:%M') pipeline done"
