#!/bin/bash
# Bundle the responses collected in this Actions run (decompressed, zstd -19 --long) with this week's index and any new
# static GTFS zips, verify, and upload as a release asset (release at-gtfsrt-YYYY-MM). Needs GH_TOKEN.
set -eu
RUN=$(cd "$(dirname "$0")/.." && pwd); D=$RUN/data
n=$(find "$D/gtfsrt" -name '*.gz' 2>/dev/null | wc -l)
[ "$n" -gt 0 ] || { echo "no responses collected; nothing to upload"; exit 0; }
STAMP=$(date -u +%Y%m%dT%H%MZ); TAG="at-gtfsrt-$(TZ=Pacific/Auckland date +%Y-%m)"
W=$(mktemp -d); mkdir -p "$W/gtfsrt"
( cd "$D/gtfsrt" && find . -name '*.gz' | while read -r f; do mkdir -p "$W/gtfsrt/$(dirname "$f")"; gzip -dc "$f" > "$W/gtfsrt/${f%.gz}"; done )
cp "$D"/gtfsrt/index_*.jsonl "$W/gtfsrt/" 2>/dev/null || true
[ -d "$D/static" ] && cp -r "$D/static" "$W/static"
[ -d "$RUN/logs" ] && cp -r "$RUN/logs" "$W/logs"
OUT="gtfsrt_${STAMP}_run${GITHUB_RUN_ID:-local}.tar.zst"
tar -C "$W" -cf - . | zstd -19 --long=27 -T0 -q -o "$OUT"
m=$(zstd -dc --long=31 "$OUT" | tar tf - | grep -c '\.json$' || true)
echo "responses: $n collected, $m in bundle"; [ "$m" -eq "$n" ] || { echo "bundle verification failed"; exit 1; }
gh release view "$TAG" >/dev/null 2>&1 || gh release create "$TAG" --title "AT GTFS-Realtime archive $TAG" --notes "Responses collected by .github/workflows/at-gtfsrt-collector.yml (movement-akl-crl-full-timetable-reliability). Each asset: one Actions run; responses decompressed, with the call index and any new static GTFS; unpack with: zstd -dc --long=31 FILE | tar xf -. Contains data from Auckland Transport (CC BY 4.0)." --latest=false
gh release upload "$TAG" "$OUT" --clobber
echo "uploaded $OUT to $TAG"
