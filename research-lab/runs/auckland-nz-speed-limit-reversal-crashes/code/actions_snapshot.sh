#!/bin/bash
# GitHub Actions: daily NSLR attribute snapshot (full layer on Sundays, NZ time), bundled (zstd --long) and uploaded
# as a release asset (release nslr-snapshots-YYYY-MM). Needs GH_TOKEN.
set -eu
RUN=$(cd "$(dirname "$0")/.." && pwd); O=$RUN/data/nslr_snapshots
python3 -I "$RUN/code/nslr_snapshot.py"
[ "$(TZ=Pacific/Auckland date +%u)" = "7" ] && python3 -I "$RUN/code/nslr_snapshot.py" --full
DAY=$(TZ=Pacific/Auckland date +%F); TAG="nslr-snapshots-$(TZ=Pacific/Auckland date +%Y-%m)"; OUT="nslr_${DAY}.tar.zst"
W=$(mktemp -d); for f in "$O"/*; do case "$f" in *.gz) gzip -dc "$f" > "$W/$(basename "${f%.gz}")";; *) cp "$f" "$W/";; esac; done
tar -C "$W" -cf - . | zstd -19 --long=27 -T0 -q -o "$OUT"
gh release view "$TAG" >/dev/null 2>&1 || gh release create "$TAG" --title "NZ speed-limit register snapshots $TAG" --notes "Snapshots by .github/workflows/nslr-snapshot.yml (auckland-nz-speed-limit-reversal-crashes); unpack with: zstd -dc --long=31 FILE | tar xf -. Contains data from the NZ Transport Agency National Speed Limit Register (CC BY 4.0)." --latest=false
gh release upload "$TAG" "$OUT" --clobber
echo "uploaded $OUT to $TAG"
