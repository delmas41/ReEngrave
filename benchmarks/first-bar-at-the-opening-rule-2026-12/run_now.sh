#!/bin/bash
# ROADMAP 2.479 confirming gather: Simrock p4 and Novello p5, each OFF and ON on the same short gather. Waits per the frame's form.
set -uo pipefail
WT=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a2d455cf74a2cde14
M=/Users/seanjohnson/Desktop/ReEngrave
OUT=$WT/out/2479/gather
LOCK=/private/tmp/claude-501/reengrave-replay.lock
E=$M/library/editions
cd "$WT" || exit 2
export OMR_SURYA_KEEP_ALIVE=0 OMRNED_PYTHON=$M/.venv-omrned/bin/python
one() {  # TAG PDF PAGE FLAG
  echo "$(date -u +%FT%TZ) waiting $1" >> "$OUT/run.log"
  echo "$(date -u +%FT%TZ) start $1 $(git rev-parse HEAD)" >> "$OUT/run.log"
  OMR_FIRST_BAR_AT_OPENING_RULE=$4 python3 -m tools.omr.staged "$2" --pages "$3" --weights auto \
    --out "$OUT/$1.record.json" --musicxml "$OUT/$1.musicxml" > "$OUT/$1.stdout.txt" 2> "$OUT/$1.stderr.txt"
  echo "$(date -u +%FT%TZ) exit $? $1" >> "$OUT/run.log"
}
SIM=$E/dvorak/symphony-9-op95/dvorak--symphony-9-op95--simrock-1894--imslp405834.pdf
NOV=$E/dvorak/symphony-8-op88/dvorak--symphony-8-op88--novello-1892--imslp405841.pdf
one sim4-off "$SIM" 4 0
one sim4-on "$SIM" 4 1
one nov5-off "$NOV" 5 0
one nov5-on "$NOV" 5 1
echo ALLDONE >> "$OUT/run.log"
