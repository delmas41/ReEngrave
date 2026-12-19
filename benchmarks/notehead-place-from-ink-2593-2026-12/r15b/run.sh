#!/bin/zsh
R=/private/tmp/claude-501/s/939606582134/scratchpad/r15b/replay
WT=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-aea7238d9621edd56
B=/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/sample-baselines/6937ae8823556fe887e92bcd973c4e6e116c523b
R14=/private/tmp/claude-501/s/939606582134/scratchpad/r14/replay
echo "queued $(date +%H:%M:%S)" > $R/STATUS.txt
while pgrep -f "[t]ools.omr.staged /Users" >/dev/null || pgrep -f "[r]eadj1[0-4]" >/dev/null || pgrep -f "[l]ane_report" >/dev/null; do sleep 60; done
echo "start $(date +%H:%M:%S)" >> $R/STATUS.txt
cd $WT
export OMR_SURYA_KEEP_ALIVE=0 OMR_HEAD_PLACE_FROM_INK=1 OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD=1 OMR_OPEN_ARC_CHORD_MEMBERS=1 OMR_CLEF_CHANGE_BAR_FROM_ITS_INK=1
for plate in litolff brahms; do for arm in ctl on; do
  /usr/bin/time -l python3 -u $R/readj15.py $plate $arm $R/$plate-$arm > $R/$plate-$arm.log 2>&1
  echo "$(date +%H:%M:%S) $plate $arm rc=$?" >> $R/STATUS.txt
done; done
R14F=(litolff:$R14/litolff-ink2/litolff.on.musicxml brahms:$R14/brahms-ink/brahms.on.musicxml)
for pf in $R14F; do p=${pf%%:*}; f=${pf#*:}; diff $f $R/$p-ctl/$p.on.musicxml > $R/ctl-vs-r14-$p.diff; echo "$p ctl vs r14 diff lines $(grep -c '^[<>]' $R/ctl-vs-r14-$p.diff)" >> $R/STATUS.txt; done
for pg in 2 4 6 8 9 10; do
  python3 -m tools.omr.staged.bar_truth compare --plate litolff --page $pg $B/litolff/litolff.off.musicxml $R/litolff-on/litolff.on.musicxml > $R/cmp-off-on-litolff-$pg.txt 2>&1
  python3 -m tools.omr.staged.bar_truth compare --plate litolff --page $pg $R/litolff-ctl/litolff.on.musicxml $R/litolff-on/litolff.on.musicxml > $R/cmp-ctl-on-litolff-$pg.txt 2>&1
done
python3 -m tools.omr.staged.bar_truth compare --plate brahms --page 4 $B/brahms/brahms.off.musicxml $R/brahms-on/brahms.on.musicxml > $R/cmp-off-on-brahms-4.txt 2>&1
python3 -m tools.omr.staged.bar_truth compare --plate brahms --page 4 $R/brahms-ctl/brahms.on.musicxml $R/brahms-on/brahms.on.musicxml > $R/cmp-ctl-on-brahms-4.txt 2>&1
python3 -m tools.omr.staged.judged score $R/litolff-on/litolff.on.mini-record.json --doc litolff > $R/judged-litolff.txt 2>&1
python3 -m tools.omr.staged.judged score $R/brahms-on/brahms.on.mini-record.json --doc brahms > $R/judged-brahms.txt 2>&1
echo "end $(date +%H:%M:%S)" >> $R/STATUS.txt
touch $R/DONE
