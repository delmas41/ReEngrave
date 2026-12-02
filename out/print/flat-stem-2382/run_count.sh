#!/bin/bash
# 2.382 step 0 count under the machine lock: waits for /private/tmp/claude-501/reengrave-replay.lock, runs count.py, releases the lock.
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a103d4ab5dbab17ce || exit 1
LOCK=/private/tmp/claude-501/reengrave-replay.lock
until mkdir "$LOCK" 2>/dev/null; do sleep 60; done
trap 'rmdir "$LOCK"' EXIT
OMR_SURYA_KEEP_ALIVE=0 python3 out/print/flat-stem-2382/count.py out/print/flat-stem-2382/count.json > out/print/flat-stem-2382/count.log 2>&1
tail -1 out/print/flat-stem-2382/count.log
