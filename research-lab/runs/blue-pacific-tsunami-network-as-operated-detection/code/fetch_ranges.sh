#!/bin/sh
# Parallel range download (per-connection inbound speed is low on this machine). Usage: fetch_ranges.sh URL OUT SIZE N
URL=$1; OUT=$2; SIZE=$3; N=$4
CH=$(( (SIZE + N - 1) / N ))
mkdir -p "$OUT.parts"
i=0
while [ $i -lt $N ]; do
  a=$(( i * CH )); b=$(( a + CH - 1 )); [ $b -ge $SIZE ] && b=$(( SIZE - 1 ))
  curl -s -S --retry 5 -m 3600 -A "research-lab (open-data study)" -r $a-$b -o "$OUT.parts/$(printf %03d $i)" "$URL" &
  i=$(( i + 1 ))
done
wait
cat "$OUT.parts"/* > "$OUT" && rm -r "$OUT.parts"
echo "assembled $(stat -c %s "$OUT") of $SIZE bytes"
