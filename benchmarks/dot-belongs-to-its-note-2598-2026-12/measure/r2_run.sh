#!/bin/zsh
# 2.598 r2: re-adjudicate the two saved gathered page records (Litolff pp 2-3, Brahms p1) on THIS tree, the switch OFF then ON (every other flag at main's
# defaults), keep the re-adjudicated records, export, score against his bar truth per truth page.   zsh r2_run.sh OUTDIR  (run from the worktree root)
set -u
ROOT=$PWD; OUT=${1:A}; DATA=$HOME/Desktop/ReEngrave-manager-briefs/2026-12-14/data_2594
A=$ROOT/benchmarks/not-dropped-without-a-trace-2594-2026-12/measure/arm.py
mkdir -p $OUT; export OMR_SURYA_KEEP_ALIVE=0; export NOT_DROPPED_ON=OMR_DOT_NEVER_ANOTHER_MARKS_INK
for arm in ${=ARMS:-off on}; do for pl in litolff brahms; do pg=2,3; [[ $pl == brahms ]] && pg=1
  python3 $A $ROOT $DATA/$pl.on.gathered.record.json $pl $arm $pg $OUT readj > $OUT/$arm.$pl.log 2>&1; echo "$arm $pl rc=$?" >> $OUT/summary.txt; done; done
for arm in ${=ARMS:-off on}; do for pp in litolff:2 litolff:3 brahms:1; do pl=${pp%%:*}; pg=${pp#*:}
  python3 -m tools.omr.staged.bar_truth score $OUT/$pl.$arm.musicxml --plate $pl --page $pg --json $OUT/score_${arm}_${pl}_$pg.json > $OUT/score_${arm}_${pl}_$pg.txt 2>&1; done; done
echo DONE >> $OUT/summary.txt
