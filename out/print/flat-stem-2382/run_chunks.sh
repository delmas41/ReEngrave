#!/bin/bash
# 2.382: the shared lane report in SMALL chunks (<= 3 pages, one arm process at a time, adjudicate only) while another lane holds the machine lock.
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a103d4ab5dbab17ce || exit 1
D=out/print/flat-stem-2382
mk() {  # name plate pages-json context
  cat > $D/sample_$1.json <<EOF
{"what": "2.382 chunk $1", "seed": 2188, "n_per_plate": 3, "record_tag": "20261127-night",
 "plates": {"litolff": {"candidates": [1], "pages": $([ "$2" = litolff ] && echo "$3" || echo "[]"), "context_pages": [1]},
            "brahms": {"candidates": [0], "pages": $([ "$2" = brahms ] && echo "$3" || echo "[]"), "context_pages": [0]}}}
EOF
}
run() {
  mk $1 $2 "$3"
  LANE_REPORT_SAMPLE=$D/sample_$1.json OMR_SURYA_KEEP_ALIVE=0 python3 -m tools.omr.staged.lane_report \
    --flag OMR_FLAT_ON_A_HEAD_IS_ITS_STEM --from adjudicate --tag 20261127-night --plates $2 --workers 1 --out $D/lr_$1 > $D/lr_$1.log 2>&1
  echo "chunk $1 done $(date +%T)" >> $D/chunks.log
}
run bA brahms "[3, 6]"
run bB brahms "[4, 5, 14]"
run bC brahms "[18, 23, 25]"
run lA litolff "[4, 6]"
run lB litolff "[12, 14]"
echo ALLDONE >> $D/chunks.log
