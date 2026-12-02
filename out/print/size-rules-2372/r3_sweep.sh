#!/bin/bash
# 2.372 r3: the re-adjudication writes a ~0.7 GB verdicts file per page and arm that nothing here reads; drop them while the run goes.
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-aa033bb521ce70eac/out/print/size-rules-2372/r3_work || exit 1
while ! grep -q ALLDONE run.log; do
  rm -f p*.verdicts.json
  sleep 15
done
rm -f p*.verdicts.json
