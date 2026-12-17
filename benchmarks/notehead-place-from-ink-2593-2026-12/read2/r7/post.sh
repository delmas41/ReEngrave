#!/bin/bash
# r7 read: re-adjudicate each kept gather on the lane tree, export the arms. Usage: post.sh PLATE PAGES
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a9032957f80b2958c
S=/private/tmp/claude-501/s/939606582134/scratchpad/read2593r7; P=$1; PG=$2
export OMR_SURYA_KEEP_ALIVE=0 PYTHONPATH=.
RJ=benchmarks/notehead-place-from-ink-2593-2026-12/read2/readj.py
mkdir -p $S/A_off $S/B_on6 $S/C_on7
OMR_HEAD_PLACE_FROM_INK=0 python3 $RJ $S/off/$P.off.gathered.record.json $S/A_off/$P.off.readj.record.json > $S/A_off/$P.readj.log 2>&1
OMR_HEAD_PLACE_FROM_INK=1 python3 $RJ $S/on/$P.on.gathered.record.json $S/B_on6/$P.on.readj.record.json > $S/B_on6/$P.readj.log 2>&1
OMR_HEAD_PLACE_FROM_INK=1 OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD=1 python3 $RJ $S/on/$P.on.gathered.record.json $S/C_on7/$P.on.readj.record.json > $S/C_on7/$P.readj.log 2>&1
OMR_HEAD_PLACE_FROM_INK=0 OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD=0 OMR_OPEN_ARC_CHORD_MEMBERS=0 OMR_CLEF_CHANGE_BAR_FROM_ITS_INK=0 \
  python3 -u -m tools.omr.staged.lane_report arm --plate $P --arm off --pages $PG --gathered $S/A_off/$P.off.readj.record.json --from gather --work $S/A_off > $S/A_off/$P.arm.log 2>&1; echo "$P A_off rc=$?"
OMR_HEAD_PLACE_FROM_INK=1 OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD=0 OMR_OPEN_ARC_CHORD_MEMBERS=1 OMR_CLEF_CHANGE_BAR_FROM_ITS_INK=1 \
  python3 -u -m tools.omr.staged.lane_report arm --plate $P --arm on --pages $PG --gathered $S/B_on6/$P.on.readj.record.json --from gather --work $S/B_on6 > $S/B_on6/$P.arm.log 2>&1; echo "$P B_on6 rc=$?"
OMR_HEAD_PLACE_FROM_INK=1 OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD=1 OMR_OPEN_ARC_CHORD_MEMBERS=1 OMR_CLEF_CHANGE_BAR_FROM_ITS_INK=1 \
  python3 -u -m tools.omr.staged.lane_report arm --plate $P --arm on --pages $PG --gathered $S/C_on7/$P.on.readj.record.json --from gather --work $S/C_on7 > $S/C_on7/$P.arm.log 2>&1; echo "$P C_on7 rc=$?"
