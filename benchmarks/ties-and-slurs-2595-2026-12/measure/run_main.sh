#!/bin/zsh
# 2.595 round 1, A: re-adjudicate the two saved gathered records on THIS tree with main's defaults
# (2.594's arm.py, NOT_DROPPED_ON empty, ARM "main" = no flag touched), keep the records, export, bar_truth score.
#   zsh benchmarks/ties-and-slurs-2595-2026-12/measure/run_main.sh OUTDIR DATA
# DATA holds COPIES of litolff/brahms .on.gathered.record.json. One re-adjudicate at a time, OCR off.
set -u
ROOT=$PWD; OUT=${1:A}; DATA=${2:A}; A=$ROOT/benchmarks/not-dropped-without-a-trace-2594-2026-12/measure/arm.py
mkdir -p $OUT; export OMR_SURYA_KEEP_ALIVE=0; export NOT_DROPPED_ON=""
for pl in litolff brahms; do pg=2,3; [[ $pl == brahms ]] && pg=1
  python3 $A $ROOT $DATA/$pl.on.gathered.record.json $pl main $pg $OUT readj > $OUT/main.$pl.log 2>&1; echo "$pl rc=$?" >> $OUT/summary.txt; done
for pp in litolff:2 litolff:3 brahms:1; do pl=${pp%%:*}; pg=${pp#*:}
  python3 -m tools.omr.staged.bar_truth score $OUT/$pl.main.musicxml --plate $pl --page $pg --json $OUT/score_${pl}_$pg.json > $OUT/score_${pl}_$pg.txt 2>&1; done
echo DONE >> $OUT/summary.txt
