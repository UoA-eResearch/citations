#!/bin/sh
# Full exposure run (plan section 2), after both fetches have finished and the PLOS extraction is final.
# Run from the run folder:  nohup timeout 6h sh code/run_full.sh > logs/run_full.log 2>&1 &
# Order: extract F1000 and eLife -> clean -> recall check at cap 500 (raise to 1,000, then 2,000, if recall < 0.99)
#        -> detect at the first passing cap -> exposure table SHA-256 printed (to be recorded in deviations.md before
#        any outcome is linked). Stops on the first failure.
set -eu
PY=venv/bin/python
echo "start $(date '+%Y-%m-%d %H:%M')"
python3 -I code/extract.py f1000
python3 -I code/extract.py elife
$PY -I code/clean.py
CAP=""
for c in 500 1000 2000; do
    $PY -I code/recall_check.py --cap $c
    if $PY -I -c "import json,sys; sys.exit(0 if json.load(open('results/tables/recall_cap$c.json'))['passes_0.99'] else 1)"; then
        CAP=$c; break
    fi
done
if [ -z "$CAP" ]; then echo "recall < 0.99 at every cap; stopping (plan section 2)"; exit 3; fi
echo "cap chosen: $CAP"
$PY -I code/detect.py --cap $CAP
sha256sum data/exposure.tsv
echo "done $(date '+%Y-%m-%d %H:%M')"
