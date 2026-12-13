#!/bin/bash
# GitHub Actions: NSLR attribute snapshot (plus the full layer on Sundays, NZ time), bundled (zstd --long) and uploaded
# as a release asset (release nslr-snapshots-YYYY-MM). Needs GH_TOKEN; NSLR_REFERENCE, if set, overrides the reference
# row count. The workflow runs several times a day (D11):
#   - the first accepted snapshot of the NZ day is kept as nslr_<day>.tar.zst, and later runs that day do nothing;
#   - a run with no accepted snapshot after three attempts, ten minutes apart, uploads its last attempt as
#     nslr_<day>_unverified.tar.zst and leaves a warning; the next run that day tries again;
#   - every attempt is logged in the release's nslr_index.tsv (checks in nslr_snapshot.py), carried over from the
#     previous month's release at the start of a month;
#   - the run fails if no snapshot could be fetched at all, or if the last accepted one is over 3 days old.
set -eu
RUN=$(cd "$(dirname "$0")/.." && pwd); O=$RUN/data/nslr_snapshots; IDX=$RUN/data/nslr_index.tsv
nz() { TZ=Pacific/Auckland date "$@"; }
DAY=$(nz +%F); TAG="nslr-snapshots-$(nz +%Y-%m)"; PREV="nslr-snapshots-$(nz -d "$(nz +%Y-%m-01) -1 day" +%Y-%m)"
OUT="nslr_${DAY}.tar.zst"
mkdir -p "$O"
gh release view "$TAG" >/dev/null 2>&1 || gh release create "$TAG" --title "NZ speed-limit register snapshots $TAG" --notes "Snapshots by .github/workflows/nslr-snapshot.yml (auckland-nz-speed-limit-reversal-crashes); unpack with: zstd -dc --long=31 FILE | tar xf -. nslr_index.tsv logs every attempt; *_unverified files failed the completeness checks (deviations.md D11). Contains data from the NZ Transport Agency National Speed Limit Register (CC BY 4.0)." --latest=false
ASSETS=$(gh release view "$TAG" --json assets --jq '.assets[].name')
if grep -qx "$OUT" <<<"$ASSETS"; then echo "$OUT is already in $TAG"; exit 0; fi
if grep -qx nslr_index.tsv <<<"$ASSETS"; then
  gh release download "$TAG" -p nslr_index.tsv -D "$RUN/data" --clobber
else
  gh release download "$PREV" -p nslr_index.tsv -D "$RUN/data" --clobber 2>/dev/null \
    || echo "no nslr_index.tsv in $TAG or $PREV: the seed reference applies"
fi
REF=(); [ -z "${NSLR_REFERENCE:-}" ] || REF=(--reference "$NSLR_REFERENCE")
SNAP=(python3 -I "$RUN/code/nslr_snapshot.py" --index "$IDX" "${REF[@]}")
ok=0
for try in 1 2 3; do
  rm -f "$O"/*
  if "${SNAP[@]}" && { [ "$(nz +%u)" != 7 ] || "${SNAP[@]}" --full; }; then ok=1; break; fi
  [ "$try" = 3 ] || { echo "attempt $try not accepted; next in 10 minutes"; sleep 600; }
done
if ! ls "$O"/*.json.gz >/dev/null 2>&1; then echo "::error::no NSLR snapshot could be fetched"; exit 1; fi
[ "$ok" = 1 ] || OUT="nslr_${DAY}_unverified.tar.zst"
W=$(mktemp -d); for f in "$O"/*; do case "$f" in *.gz) gzip -dc "$f" > "$W/$(basename "${f%.gz}")";; *) cp "$f" "$W/";; esac; done
tar -C "$W" -cf - . | zstd -19 --long=27 -T0 -q -o "$OUT"
gh release upload "$TAG" "$OUT" --clobber
gh release upload "$TAG" "$IDX" --clobber
echo "uploaded $OUT and nslr_index.tsv to $TAG"
if [ "$ok" != 1 ]; then
  echo "::warning::no accepted NSLR snapshot yet for $DAY; the last attempt is $OUT (reasons in nslr_index.tsv)"
  python3 -I "$RUN/code/nslr_snapshot.py" --index "$IDX" --check-fresh 3 \
    || { echo "::error::no accepted NSLR snapshot for over 3 days: the register may be stuck part-loaded"; exit 1; }
fi
