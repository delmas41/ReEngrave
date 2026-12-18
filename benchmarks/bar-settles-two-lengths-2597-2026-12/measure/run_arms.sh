#!/bin/zsh
# 2.597 r1: re-adjudicate the two saved gathered page records (Litolff pp 2-3, Brahms p1) on THIS tree, once per arm, with 2.594's arm.py,
# export, bar_truth score per truth page. Arms: one (OMR_BAR_FILLS_WITH_THE_LONGER), two (OMR_BAR_SETTLES_STEMLESS_BLACK_HEAD), both.
# The OFF arm is `run_main.sh` of 2.596 (benchmarks/narrowed-note-not-written-2596-2026-12/measure) -- the same stages, no flag touched.
#   zsh benchmarks/bar-settles-two-lengths-2597-2026-12/measure/run_arms.sh OUTDIR [DATA]
set -u
ROOT=$PWD; OUT=${1:A}; DATA=${2:-$HOME/Desktop/ReEngrave-manager-briefs/2026-12-14/data_2594}
A=$ROOT/benchmarks/not-dropped-without-a-trace-2594-2026-12/measure/arm.py
export OMR_SURYA_KEEP_ALIVE=0
typeset -A FL; FL=(one OMR_BAR_FILLS_WITH_THE_LONGER two OMR_BAR_SETTLES_STEMLESS_BLACK_HEAD both OMR_BAR_FILLS_WITH_THE_LONGER,OMR_BAR_SETTLES_STEMLESS_BLACK_HEAD)
for arm in one two both; do
  W=$OUT/$arm; mkdir -p $W; export NOT_DROPPED_ON=$FL[$arm]
  for pl in litolff brahms; do pg=2,3; [[ $pl == brahms ]] && pg=1
    python3 $A $ROOT $DATA/$pl.on.gathered.record.json $pl on $pg $W readj > $W/$pl.log 2>&1; echo "$arm $pl rc=$?" >> $OUT/summary.txt; done
  for pp in litolff:2 litolff:3 brahms:1; do pl=${pp%%:*}; pg=${pp#*:}
    python3 -m tools.omr.staged.bar_truth score $W/$pl.on.musicxml --plate $pl --page $pg --json $W/score_${pl}_$pg.json > $W/score_${pl}_$pg.txt 2>&1; done
done
# sensitivity: what each guard holds back (a count of notes, never a result)
for pl in litolff brahms; do
  PROBE_RELAX=refusal python3 $ROOT/benchmarks/bar-settles-two-lengths-2597-2026-12/measure/probe.py $ROOT $DATA/$pl.on.gathered.record.json $pl $OUT/relax_refusal.$pl.json > $OUT/relax_refusal.$pl.log 2>&1
  PROBE_RELAX=voices python3 $ROOT/benchmarks/bar-settles-two-lengths-2597-2026-12/measure/probe.py $ROOT $DATA/$pl.on.gathered.record.json $pl $OUT/relax_voices.$pl.json > $OUT/relax_voices.$pl.log 2>&1
done
echo DONE >> $OUT/summary.txt
