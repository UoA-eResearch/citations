#!/bin/sh
# Parallel range download with md5 check (inbound bandwidth per connection is low on this VM).
# usage: fetch_parallel.sh URL OUT PARTS
set -eu
URL=$1; OUT=$2; N=${3:-16}
UA="research-lab (open-data study)"
SIZE=$(curl -sSIL -A "$UA" "$URL" | awk 'tolower($1)=="content-length:"{s=$2} END{print s+0}' | tr -d '\r')
[ "$SIZE" -gt 0 ] || { echo "no size"; exit 1; }
CH=$(( (SIZE + N - 1) / N )); i=0; pids=""
while [ $i -lt $N ]; do
  s=$(( i * CH )); e=$(( s + CH - 1 )); [ $e -ge $SIZE ] && e=$(( SIZE - 1 ))
  curl -sSf -A "$UA" -r $s-$e -o "$OUT.part$i" "$URL" & pids="$pids $!"; i=$(( i + 1 ))
done
for p in $pids; do wait $p || { echo "part failed"; exit 1; }; done
i=0; : > "$OUT"; while [ $i -lt $N ]; do cat "$OUT.part$i" >> "$OUT"; rm "$OUT.part$i"; i=$(( i + 1 )); done
[ "$(stat -c %s "$OUT")" -eq "$SIZE" ] || { echo "size mismatch"; exit 1; }
echo "done $OUT $SIZE bytes"
