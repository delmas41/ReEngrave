#!/bin/bash
# ROADMAP 2.477 confirming gather: Simrock p4-6 and Novello p4-5, OFF vs ON (OMR_METER_LINE_START + OMR_METER_CARRY_FROM_A_READ_CHANGE).
# Runs the four small reads one after another beside the large gather (manager, 2026-12-14).
set -uo pipefail
WT=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a2904713266fa44c4
M=/Users/seanjohnson/Desktop/ReEngrave; L=$M/library/editions; OUT=$M/library/_shared-records/lane-2477
LOG=$OUT/run.log; DEADLINE=$(( $(date +%s) + 3*3600 ))
busy() { [ "$(ps -eo command | grep -cE '[l]ane_report.*--from gather|[-]m tools.omr.staged /')" -ge 1 ]; }
waitslot() {
  while :; do
    while busy; do [ $(date +%s) -gt $DEADLINE ] && { echo "$(date -u +%FT%TZ) GAVE UP: slot not free in 3h" >> $LOG; exit 3; }; sleep 120; done
    sleep ${1:-0}; busy || return 0
  done
}
cd $WT || exit 2
export OMR_SURYA_KEEP_ALIVE=0 OMRNED_PYTHON=$M/.venv-omrned/bin/python
echo "$(date -u +%FT%TZ) waiting $(git rev-parse HEAD)" >> $LOG
# manager 2026-12-14: run beside the large gather (small page checks allowed, CLAUDE s6); no slot wait
for job in "simrock|$L/dvorak/symphony-9-op95/dvorak--symphony-9-op95--simrock-1894--imslp405834.pdf|4-6" \
           "novello|$L/dvorak/symphony-8-op88/dvorak--symphony-8-op88--novello-1892--imslp405841.pdf|4-5"; do
  IFS='|' read -r tag pdf pages <<< "$job"
  for arm in off on; do
    if [ $arm = on ]; then export OMR_METER_LINE_START=1 OMR_METER_CARRY_FROM_A_READ_CHANGE=1; else unset OMR_METER_LINE_START OMR_METER_CARRY_FROM_A_READ_CHANGE; fi
    echo "$(date -u +%FT%TZ) start $tag.$arm" >> $LOG
    python3 -m tools.omr.staged "$pdf" --pages "$pages" --dpi 600 --weights auto --route-weights \
      --out $OUT/$tag.$arm.record.json --musicxml $OUT/$tag.$arm.musicxml > $OUT/$tag.$arm.stdout.txt 2> $OUT/$tag.$arm.stderr.txt
    echo "$(date -u +%FT%TZ) exit $? $tag.$arm" >> $LOG
  done
done
echo "$(date -u +%FT%TZ) ALL DONE" >> $LOG
