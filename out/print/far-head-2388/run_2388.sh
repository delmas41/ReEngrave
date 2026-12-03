#!/bin/bash
# ROADMAP 2.388 queued measure. Waits for the machine (lock dir and the three overnight processes), takes the lock itself,
# runs measure_2388.py, deletes its raw output, releases ONLY a lock it made. Start: nohup bash run_2388.sh > run.log 2>&1 &
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3edffeedbd375a82 || exit 1
L=/private/tmp/claude-501/reengrave-replay.lock
HERE=out/print/far-head-2388
MINE=0
cleanup() {
  rm -rf "$HERE/work"
  if [ "$MINE" = "1" ]; then rmdir "$L" 2>/dev/null; fi
}
trap cleanup EXIT
while true; do
  if [ ! -d "$L" ] && ! pgrep -f "run_nigh[t].sh" >/dev/null && ! pgrep -f "word-proof/ru[n].sh" >/dev/null && ! pgrep -f "run_r[6].sh" >/dev/null; then
    if mkdir "$L" 2>/dev/null; then MINE=1; break; fi
  fi
  sleep 120
done
export OMR_SURYA_KEEP_ALIVE=0
export OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python
mkdir -p "$HERE/work"
python3 "$HERE/measure_2388.py" "$HERE/summary.txt" "$HERE/work"
echo "EXIT $?" >> "$HERE/summary.txt"
