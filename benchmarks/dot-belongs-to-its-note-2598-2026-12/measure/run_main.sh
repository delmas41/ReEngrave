#!/bin/zsh
# 2.596 r1: re-adjudicate the two saved gathered page records (Litolff pp 1-3, Brahms p0-1) on THIS tree with main's
# defaults (2.594's arm.py, no flag touched), keep the re-adjudicated records, export, bar_truth score per truth page.
#   zsh benchmarks/narrowed-note-not-written-2596-2026-12/measure/run_main.sh OUTDIR [DATA]
# DATA defaults to the manager's copy of the saved records (~/Desktop/ReEngrave-manager-briefs/2026-12-14/data_2594).
# One re-adjudicate at a time, OCR off.
set -u
ROOT=$PWD; OUT=${1:A}; DATA=${2:-$HOME/Desktop/ReEngrave-manager-briefs/2026-12-14/data_2594}
A=$ROOT/benchmarks/not-dropped-without-a-trace-2594-2026-12/measure/arm.py
mkdir -p $OUT; export OMR_SURYA_KEEP_ALIVE=0; export NOT_DROPPED_ON=""
for pl in litolff brahms; do pg=2,3; [[ $pl == brahms ]] && pg=1
  python3 $A $ROOT $DATA/$pl.on.gathered.record.json $pl main $pg $OUT readj > $OUT/main.$pl.log 2>&1; echo "$pl rc=$?" >> $OUT/summary.txt; done
for pp in litolff:2 litolff:3 brahms:1; do pl=${pp%%:*}; pg=${pp#*:}
  python3 -m tools.omr.staged.bar_truth score $OUT/$pl.main.musicxml --plate $pl --page $pg --json $OUT/score_${pl}_$pg.json > $OUT/score_${pl}_$pg.txt 2>&1; done
echo DONE >> $OUT/summary.txt
