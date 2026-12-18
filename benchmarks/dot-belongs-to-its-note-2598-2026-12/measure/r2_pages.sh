#!/bin/zsh
# 2.598 r2 step 4: re-adjudicate SELECTED PAGES (never a movement) of saved whole records, the switch OFF then ON, via readj_pages.py (READ ONLY on the source).
#   zsh r2_pages.sh OUTDIR     (from the worktree root)
set -u
ROOT=$PWD; OUT=${1:A}; mkdir -p $OUT; export OMR_SURYA_KEEP_ALIVE=0
LIB=$HOME/Desktop/ReEngrave/library/_shared-records
R=$ROOT/benchmarks/dot-belongs-to-its-note-2598-2026-12/measure/readj_pages.py
for arm in off on; do
  v=0; [[ $arm == on ]] && v=1
  OMR_DOT_NEVER_ANOTHER_MARKS_INK=$v python3 $R $LIB/brahms1-breitkopf-mvt1-whole-m4b-sample.record.json 0,5,8 $OUT/brahms058.$arm.readj.record.json > $OUT/brahms058.$arm.log 2>&1; echo "$arm brahms058 rc=$?" >> $OUT/summary.txt
  OMR_DOT_NEVER_ANOTHER_MARKS_INK=$v python3 $R $LIB/mozart40-barenreiter-mvt1-whole-20261214-third.record.json 4,8 $OUT/mozart48.$arm.readj.record.json > $OUT/mozart48.$arm.log 2>&1; echo "$arm mozart48 rc=$?" >> $OUT/summary.txt
done
echo DONE >> $OUT/summary.txt
