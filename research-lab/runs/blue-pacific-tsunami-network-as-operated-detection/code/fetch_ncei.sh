#!/bin/sh
# Range-download the three NCEI recovered DART files (8 connections each), then CRC-test each zip.
cd "$(dirname "$0")/.." || exit 1
mkdir -p data/provenance/ncei
for spec in 21413_20080423to20100615-ed.dat.zip:29364684 32412_20071101to20091012-ed.dat.zip:33669533 52401_20070714to20090809-ed.dat.zip:28593005; do
  f=${spec%%:*}; n=${spec##*:}
  sh code/fetch_ranges.sh "https://www.ngdc.noaa.gov/hazard/data/DART/$f" "data/provenance/ncei/$f" "$n" 8 &
done
wait
for f in data/provenance/ncei/*.zip; do unzip -tq "$f" || echo "ZIP TEST FAILED $f"; done
