#!/bin/bash
# ROADMAP 2.378 stage 6i. usage: stage6i_lockrun.sh LOGFILE command args...
# Takes the shared replay lock (mkdir, poll every 30 s), runs the command, releases ONLY the lock this script's own mkdir made.
LOCK=/private/tmp/claude-501/reengrave-replay.lock
LOG=$1; shift
until mkdir "$LOCK" 2>/dev/null; do sleep 30; done
trap 'rmdir "$LOCK"' EXIT
export OMR_SURYA_KEEP_ALIVE=0
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-abb96d4c4000e6aa3 || exit 9
"$@" > "$LOG" 2>&1
echo "exit $?" >> "$LOG"
