#!/bin/sh
R=/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records
for p in "beethoven5-litolff:lit" "brahms1-breitkopf:br"; do
 for n in 20261202:base 20261208:tag; do
  python3 benchmarks/acceptance/overnight/20261208-night/by-cause/slim2.py $R/${p%%:*}-mvt1-whole-${n%%:*}-night.record.json /private/tmp/claude-501/scr/${p##*:}-${n##*:}.slim.json
 done
done
