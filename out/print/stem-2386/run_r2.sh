#!/bin/zsh
# 2.386 r2/r3: arms off, grp (OMR_STEM_GROUP_BY_INK), ovh (OMR_STEM_DIRECTION_NEEDS_AN_OVERHANG), both on Litolff 6, 12, 15; Brahms 5, 16.
# Waits (sleep 120) until the replay lock directory and the three overnight runners are gone, takes the lock itself with mkdir (atomic), reads, deletes its raw
# page output, and removes the lock ONLY if its own mkdir made it. Summary: $SUM. Start: nohup zsh out/print/stem-2386/run_r2.sh >/dev/null 2>&1 &
cd "$(dirname $0)/../../.."
export OMR_SURYA_KEEP_ALIVE=0
LOCK=/private/tmp/claude-501/reengrave-replay.lock
RAW=/Users/seanjohnson/Desktop/ReEngrave-measure-raw-1202/lane-2.386-r2
SUM=/Users/seanjohnson/Desktop/ReEngrave-measure-raw-1202/lane-2.386-r2-summary.txt
MINE=0
trap '[ "$MINE" = 1 ] && rmdir $LOCK' EXIT
while true; do
  if [ ! -d $LOCK ] && ! pgrep -f "run_nigh[t].sh" >/dev/null && ! pgrep -f "word-proof/ru[n].sh" >/dev/null && ! pgrep -f "run_r[6].sh" >/dev/null; then
    if mkdir $LOCK 2>/dev/null; then MINE=1; break; fi
  fi
  sleep 120
done
mkdir -p $RAW
echo "lock taken $(date)" > $RAW/run.log
for pp in litolff:6 litolff:12 litolff:15 brahms:5 brahms:16; do
  pl=${pp%%:*}; pg=${pp##*:}
  for arm in off grp ovh both; do
    python3 out/print/stem-2386/arm_r2.py $pl $pg $arm $RAW >> $RAW/run.log 2>&1
  done
done
python3 out/print/stem-2386/summary_r2.py $RAW $SUM litolff:6 litolff:12 litolff:15 brahms:5 brahms:16 >> $RAW/run.log 2>&1
rm -f $RAW/*.record.json $RAW/*.notes.json $RAW/*.judged.json
echo "done $(date)" >> $RAW/run.log
