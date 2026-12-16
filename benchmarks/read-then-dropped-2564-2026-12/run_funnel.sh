#!/bin/sh
# ROADMAP 2.564: the whole funnel on one finished record, read-only, one process at a time.
#   nohup sh benchmarks/read-then-dropped-2564-2026-12/run_funnel.sh RECORD.json OUTDIR FIRST_PAGE LAST_PAGE > OUTDIR.log 2>&1 &
# 1 streaming pass (extract.py), the real EXPORT one two-page slice at a time (export_all.sh), the funnel (funnel.py).
set -e
REC="$1"; OUT="$2"; D=$(dirname "$0")
mkdir -p "$OUT"
python3 "$D/extract.py" "$REC" "$OUT"
sh "$D/export_all.sh" "$OUT" "$3" "$4"
python3 "$D/funnel.py" "$OUT" > "$OUT/funnel.out"
echo "ALLDONE $(date)" >> "$OUT/funnel.out"
