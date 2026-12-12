#!/bin/bash
# ROADMAP 2.437 -- the one page read, OFF vs ON (OMR_DOT_JOINS_BY_INK), on the 4 Brahms pages with the most theme items (2, 8, 11, 16; context p0
# loaded, never counted), replayed --from gather on the 20261210-night record, 2 workers. Waits until no other lane_report runs.
#   nohup bash benchmarks/value-marks-joined-2026-12/read_2437.sh > /dev/null 2>&1 &
WT=$(cd "$(dirname "$0")/../.." && pwd)
OUT=$WT/out/lane-report/2437
mkdir -p "$OUT"
cd "$WT" || exit 1
while [ "$(ps -eo command | grep -cE '[t]ools.omr.staged.lane_report|[b]ycause_arm')" -ge 1 ]; do sleep 120; done
export OMR_SURYA_KEEP_ALIVE=0
cat > "$OUT/sample.json" <<'JSON'
{"what": "ROADMAP 2.437 development read (NOT the frozen sample): the Brahms pages with the most dot-join items", "seed": 2188, "n_per_plate": 4,
 "record_tag": "20261210-night", "plates": {"brahms": {"candidates": [0, 2, 8, 11, 16], "pages": [2, 8, 11, 16], "context_pages": [0]}}}
JSON
export LANE_REPORT_SAMPLE="$OUT/sample.json"
python3 -m tools.omr.staged.lane_report --flag OMR_DOT_JOINS_BY_INK --plates brahms --from gather --tag 20261210-night --workers 2 \
  --out "$OUT/read" > "$OUT/read.log" 2>&1
echo "exit $?" >> "$OUT/read.log"
touch "$OUT/DONE"
