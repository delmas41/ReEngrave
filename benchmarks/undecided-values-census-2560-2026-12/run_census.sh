#!/bin/sh
# ROADMAP 2.560: the whole census on one finished record, one process at a time, read-only.
#   nohup sh benchmarks/undecided-values-census-2560-2026-12/run_census.sh RECORD.json OUTDIR > OUTDIR.log 2>&1 &
# Writes OUTDIR/extract.pkl (one streaming pass; peak RSS printed), OUTDIR/census.json, OUTDIR/census.groups.json (small),
# OUTDIR/tags.json and OUTDIR/summary.txt. No crops (crops.py renders pages: run it only when the machine is free).
set -e
REC="$1"; OUT="$2"; D=$(dirname "$0")
mkdir -p "$OUT"
python3 "$D/extract.py" "$REC" "$OUT/extract.pkl"
python3 "$D/census.py" "$OUT/extract.pkl" "$OUT/census.json" > "$OUT/summary.txt"
python3 "$D/causes.py" "$OUT/extract.pkl" "$OUT/census.json" "$OUT/tags.json" >> "$OUT/summary.txt"
echo "ALLDONE $(date)" >> "$OUT/summary.txt"
