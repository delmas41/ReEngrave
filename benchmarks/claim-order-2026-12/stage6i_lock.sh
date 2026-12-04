#!/bin/bash
# ROADMAP 2.378 stage 6i. usage: stage6i_lock.sh OUTDIR PLATE PAGE [replay args...]
# Takes the shared replay lock (poll every 30 s), runs ONE replay, releases ONLY the lock this script's own mkdir made.
LOCK=/private/tmp/claude-501/reengrave-replay.lock
OUT=$1; shift
mkdir -p "$OUT"
until mkdir "$LOCK" 2>/dev/null; do sleep 30; done
trap 'rmdir "$LOCK"' EXIT
export OMR_SURYA_KEEP_ALIVE=0
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-abb96d4c4000e6aa3 || exit 9
python3 -m tools.omr.staged.claim_order replay "$@" --out "$OUT" > "$OUT.log" 2>&1
echo "exit $?" >> "$OUT.log"
