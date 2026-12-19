#!/bin/zsh
S=/private/tmp/claude-501/s/939606582134/scratchpad
OUT=$S/r16read; mkdir -p $OUT
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ad45538b60db3ee15
export OMR_SURYA_KEEP_ALIVE=0
echo "queued $(date +%H:%M:%S)" > $OUT/STATUS.txt
HEAVY=$S/heavy-job.lock.d; SMALL=$S/small-gather.lock.d
held=""
cleanup() { [ "$held" = heavy ] && rmdir $HEAVY; [ "$held" = small ] && rmdir $SMALL; echo "end $(date +%H:%M:%S)" >> $OUT/STATUS.txt; touch $OUT/DONE; }
trap cleanup EXIT
until mkdir $HEAVY 2>/dev/null; do sleep 60; done; held=heavy; echo "lane-2.593-r16 landing read" > $S/heavy-job.owner
echo "start full $(date +%H:%M:%S)" >> $OUT/STATUS.txt
/usr/bin/time -l python3 -u -m tools.omr.staged.lane_report --flag OMR_HEAD_PLACE_FROM_INK --flag OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD --flag OMR_OPEN_ARC_CHORD_MEMBERS --flag OMR_CLEF_CHANGE_BAR_FROM_ITS_INK --from gather --cell-map master --baseline shared --baseline-commit d1f8983df4747699c96fe071a9145d10796fa6ec --baseline-required --check-page litolff:2 --check-page brahms:0 --workers 1 --out $OUT > $OUT/lane_report.log 2>&1
echo "full rc=$? $(date +%H:%M:%S)" >> $OUT/STATUS.txt
rmdir $HEAVY; held=""
until mkdir $SMALL 2>/dev/null; do sleep 60; done; held=small; echo "lane-2.593-r16 companion" > $S/small-gather.owner
echo "start companion $(date +%H:%M:%S)" >> $OUT/STATUS.txt
export OMR_HEAD_PLACE_FROM_INK=1 OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD=1 OMR_OPEN_ARC_CHORD_MEMBERS=1 OMR_CLEF_CHANGE_BAR_FROM_ITS_INK=1
/usr/bin/time -l python3 -u -m tools.omr.staged.loss_ledger companion --pages litolff:3,brahms:1 --root $OUT/companion --like d1f8983df4747699c96fe071a9145d10796fa6ec > $OUT/companion.log 2>&1
echo "companion rc=$? $(date +%H:%M:%S)" >> $OUT/STATUS.txt
