#!/bin/zsh
# 2.595 r4: EXPORT only, on an arm's saved re-adjudicated records (r3_arm.sh made them): export, bar_truth, count.py, judged.
#   zsh r4_export_arm.sh ARM OUTROOT DATA [ENV=1 ...]     (an EXPORT-only switch needs no re-adjudication)
set -u
ROOT=$PWD; ARM=$1; O=${2:A}/$ARM; DATA=${3:A}; shift 3
for kv in "$@"; do export "$kv"; done
export OMR_SURYA_KEEP_ALIVE=0 NOT_DROPPED_ON=""
A=$ROOT/benchmarks/not-dropped-without-a-trace-2594-2026-12/measure/arm.py; M=$ROOT/benchmarks/ties-and-slurs-2595-2026-12/measure
for pl in litolff brahms; do pg=2,3; [[ $pl == brahms ]] && pg=1
  python3 $A $ROOT $DATA/$pl.on.gathered.record.json $pl $ARM $pg $O export > $O/$pl.export.log 2>&1
  python3 -m tools.omr.staged.judged score $O/$pl.$ARM.readj.record.json --doc $pl > $O/judged_$pl.txt 2>&1
  rm -f $O/$pl.$ARM.mini-record.json
done
for pp in litolff:2 litolff:3 brahms:1; do pl=${pp%%:*}; pg=${pp#*:}
  python3 -m tools.omr.staged.bar_truth score $O/$pl.$ARM.musicxml --plate $pl --page $pg --json $O/score_${pl}_$pg.json > $O/score_${pl}_$pg.txt 2>&1
  python3 $M/count.py $O/$pl.$ARM.musicxml $O/score_${pl}_$pg.json $O/items_${pl}_$pg.json > $O/count_${pl}_$pg.txt 2>&1; done
echo DONE > $O/done.txt
