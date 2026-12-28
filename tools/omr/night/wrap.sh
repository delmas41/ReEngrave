#!/bin/bash
# Holds the managers' heavy-job lock for the whole re-gather, so no lane starts a full page-sample read beside it.
#   usage: wrap.sh TAG EXPECT_SHA [both|litolff|brahms]     (HEAVY_LOCK overrides the lock directory)
HL=${HEAVY_LOCK:-/private/tmp/claude-501/s/939606582134/scratchpad/heavy-job.lock.d}
until mkdir "$HL" 2>/dev/null; do sleep 60; done
echo "full re-gather $1 (tools/omr/night/wrap.sh)" > "$(dirname "$HL")/heavy-job.owner"
trap 'rmdir "$HL" 2>/dev/null' EXIT
trap 'exit 1' INT TERM HUP
bash "$(dirname "$0")/night.sh" "$@"
