#!/bin/sh
# ROADMAP 2.564: the real EXPORT on every page of a record, one small slice at a time (page N with page N-1 for context).
#   sh export_all.sh OUTDIR FIRST_PAGE LAST_PAGE      (OUTDIR is extract.py's; writes OUTDIR/exp/sN.json and a context check)
set -e
O="$1"; F="$2"; L="$3"; D=$(dirname "$0"); mkdir -p "$O/exp"
export OMR_SURYA_KEEP_ALIVE=0
p=$F
while [ $p -le $L ]; do
  if [ $p -eq $F ]; then pg=$p; else pg="$((p-1)),$p"; fi
  python3 "$D/export_slice.py" "$O/slices" "$pg" "$p" "$O/exp/s$p.json"
  p=$((p+1))
done
# context control: the third page exported with two pages before it instead of one -- its fates must not move
c=$((F+2)); python3 "$D/export_slice.py" "$O/slices" "$F,$((F+1)),$c" "$c" "$O/exp/ctx$c.json"
echo "ALLDONE $(date)"
