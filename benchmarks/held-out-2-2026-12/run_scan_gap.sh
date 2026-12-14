#!/bin/bash
# ROADMAP 2.471: one whole-STAGED-pipeline scan, unattended. usage: run_scan.sh TAG PDF PAGES
# waits for any other gather (frame wait form) and for the replay lock; quiet; writes OUT/TAG.summary.txt
set -uo pipefail
TAG=$1; PDF=$2; PAGES=$3
WT=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-aaf5e2c993887a1f1
M=/Users/seanjohnson/Desktop/ReEngrave
OUT=$M/library/_shared-records/held-out-2471
LOCK=/private/tmp/claude-501/reengrave-replay.lock
mkdir -p "$OUT"
cd "$WT" || exit 2
echo "$(date -u +%FT%TZ) waiting $TAG (15 min gap first, manager 12-13)" >> "$OUT/$TAG.log"; sleep 900
while [ "$(ps -eo command | grep -cE '[l]ane_report.*--from gather|[-]m tools.omr.staged /')" -ge 1 ] || [ -e "$LOCK" ]; do sleep 120; done
sleep 15
if [ "$(ps -eo command | grep -cE '[l]ane_report.*--from gather|[-]m tools.omr.staged /')" -ge 1 ]; then
  while [ "$(ps -eo command | grep -cE '[l]ane_report.*--from gather|[-]m tools.omr.staged /')" -ge 1 ]; do sleep 120; done
fi
echo "$(date -u +%FT%TZ) start $TAG $(git rev-parse HEAD)" >> "$OUT/$TAG.log"
export OMR_SURYA_KEEP_ALIVE=0 OMRNED_PYTHON=$M/.venv-omrned/bin/python
python3 -m tools.omr.staged "$PDF" --pages "$PAGES" --weights auto \
  --out "$OUT/$TAG.record.json" --musicxml "$OUT/$TAG.musicxml" --lilypond "$OUT/$TAG.ly" --pdf "$OUT/$TAG.pdf" \
  > "$OUT/$TAG.stdout.txt" 2> "$OUT/$TAG.stderr.txt"
echo "$(date -u +%FT%TZ) exit $? $TAG" >> "$OUT/$TAG.log"
echo "DONE $TAG" >> "$OUT/$TAG.summary.txt"
