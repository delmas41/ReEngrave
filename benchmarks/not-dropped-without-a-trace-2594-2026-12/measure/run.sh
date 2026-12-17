#!/bin/zsh
# 2.594 measure: re-adjudicate the saved gathered records OFF and ON (the three
# OMR_NOT_DROPPED_* switches) on this tree, then bar_truth score/compare, hidden->marked
# and newly marked bars per page; round 3: a third arm `stem` = ON + OMR_ARC_END_AT_ITS_STEM + OMR_NOT_DROPPED_ARC_BOTH_NOTES,
# compared against ON (stemcmp_*, stemhid_*, stemjudged_*); round 4: a fourth arm `join` = stem + OMR_ARC_JOIN_ACROSS_CROSSING_INK,
# compared against stem (joincmp_*, joinhid_*, joinjudged_*).  One command, from the repo root:
#   [KEEP=1] zsh benchmarks/not-dropped-without-a-trace-2594-2026-12/measure/run.sh OUTDIR [DATA]   (KEEP=1 keeps the re-adjudicated records)
# DATA defaults to ~/Desktop/ReEngrave-manager-briefs/2026-12-14/data_2594 (the saved
# litolff/brahms .on.gathered.record.json).  One re-adjudicate at a time, OCR off.
set -u
M=${0:A:h}; ROOT=$PWD; OUT=${1:A}; DATA=${2:-$HOME/Desktop/ReEngrave-manager-briefs/2026-12-14/data_2594}
mkdir -p $OUT; export OMR_SURYA_KEEP_ALIVE=0
export NOT_DROPPED_ON=${NOT_DROPPED_ON:-OMR_NOT_DROPPED_FERMATA_ON_ITS_MARK,OMR_NOT_DROPPED_FERMATA_ON_THE_BAR_REST,OMR_NOT_DROPPED_ARC_OPEN_MARKED}
for arm in off on stem join; do for p in litolff:2,3 brahms:1; do pl=${p%%:*}; pg=${p#*:}
  ND=$NOT_DROPPED_ON; [[ $arm == stem ]] && ND=$NOT_DROPPED_ON,OMR_ARC_END_AT_ITS_STEM,OMR_NOT_DROPPED_ARC_BOTH_NOTES
  [[ $arm == join ]] && ND=$NOT_DROPPED_ON,OMR_ARC_END_AT_ITS_STEM,OMR_NOT_DROPPED_ARC_BOTH_NOTES,OMR_ARC_JOIN_ACROSS_CROSSING_INK
  NOT_DROPPED_ON=$ND python3 $M/arm.py $ROOT $DATA/$pl.on.gathered.record.json $pl $arm $pg $OUT readj > $OUT/$arm.$pl.log 2>&1
  echo "$pl $arm rc=$?"; [[ -n ${KEEP:-} ]] || rm -f $OUT/$pl.$arm.readj.record.json; done; done
for pp in litolff:2 litolff:3 brahms:1; do pl=${pp%%:*}; pg=${pp#*:}
  python3 -m tools.omr.staged.bar_truth compare $OUT/$pl.off.musicxml $OUT/$pl.on.musicxml --plate $pl --page $pg > $OUT/cmp_${pl}_$pg.txt 2>&1
  python3 -m tools.omr.staged.bar_truth compare $OUT/$pl.on.musicxml $OUT/$pl.stem.musicxml --plate $pl --page $pg > $OUT/stemcmp_${pl}_$pg.txt 2>&1
  python3 -m tools.omr.staged.bar_truth compare $OUT/$pl.stem.musicxml $OUT/$pl.join.musicxml --plate $pl --page $pg > $OUT/joincmp_${pl}_$pg.txt 2>&1
  for arm in off on stem join; do python3 -m tools.omr.staged.bar_truth score $OUT/$pl.$arm.musicxml --plate $pl --page $pg --json $OUT/score_${arm}_${pl}_$pg.json > $OUT/score_${arm}_${pl}_$pg.txt 2>&1; done
  python3 $M/hid.py $OUT/score_off_${pl}_$pg.json $OUT/score_on_${pl}_$pg.json > $OUT/hid_${pl}_$pg.txt
  python3 $M/newmarks.py $OUT/score_off_${pl}_$pg.json $OUT/score_on_${pl}_$pg.json > $OUT/newmarks_${pl}_$pg.txt
  python3 $M/hid.py $OUT/score_on_${pl}_$pg.json $OUT/score_stem_${pl}_$pg.json > $OUT/stemhid_${pl}_$pg.txt
  python3 $M/hid.py $OUT/score_stem_${pl}_$pg.json $OUT/score_join_${pl}_$pg.json > $OUT/joinhid_${pl}_$pg.txt
done
for pl in litolff brahms; do python3 -m tools.omr.staged.judged score-file --doc $pl $OUT/$pl.off.musicxml $OUT/$pl.on.musicxml > $OUT/judged_$pl.txt 2>&1
  python3 -m tools.omr.staged.judged score-file --doc $pl $OUT/$pl.on.musicxml $OUT/$pl.stem.musicxml > $OUT/stemjudged_$pl.txt 2>&1
  python3 -m tools.omr.staged.judged score-file --doc $pl $OUT/$pl.stem.musicxml $OUT/$pl.join.musicxml > $OUT/joinjudged_$pl.txt 2>&1; done
echo DONE $OUT
