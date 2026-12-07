#!/bin/bash
# Main run (plan section 7): extraction, verification, validation sample. Hard cap set by the caller (timeout).
set -eu
cd "$(dirname "$0")/.."
echo "$(date '+%H:%M:%S') extract"; python3 -I code/extract_claims.py main
echo "$(date '+%H:%M:%S') verify"; python3 -I code/verify.py main
echo "$(date '+%H:%M:%S') sample"; python3 -I code/validation.py sample
echo "$(date '+%H:%M:%S') done"
