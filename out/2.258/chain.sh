#!/bin/bash
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-adc85d68bd29e9729
while ! grep -q ALLDONE-off out/2.258/g/gather.done 2>/dev/null; do sleep 20; done
./out/2.258/gather.sh on
