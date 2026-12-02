#!/bin/bash
# 2.372 r3: re-adjudicate ONE saved Brahms page at a time (serial), flags OFF then ON, into r3_work. No gather, no OCR.
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-aa033bb521ce70eac || exit 1
export OMR_SURYA_KEEP_ALIVE=0
for p in "$@"; do
  for a in off on; do
    python3 out/print/size-rules-2372/readj_page.py $p $a out/print/size-rules-2372/r3_work 2>&1 | tail -1
  done
done
echo ALLDONE
