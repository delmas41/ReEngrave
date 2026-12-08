#!/bin/bash
# ROADMAP 2.383 r2 -- the queued measure (Litolff p2 p4 p13, Brahms p2 p5; context pages p1 / p0 are loaded, never counted).
#   nohup bash benchmarks/claim-order-2026-12/r2_measure_2383.sh > /dev/null 2>&1 &
# WAITS (sleep 120) until the whole-movement lock directory and the three overnight processes are gone, takes the lock itself with an atomic mkdir, reads, deletes its raw page
# output, and removes the lock ONLY if its own mkdir made it. Summary: $OUT/summary.txt
#   run A: OMR_WORD_OWN_INK=1 in both arms; OFF = both new flags 0, ON = OMR_INK_GATE_NAMED_INK=1 and OMR_INK_GATE_MORE_DECIDERS=1 (a word names its letters, the gate reads them)
#   run B: OMR_WORD_OWN_INK default; OFF/ON = OMR_INK_GATE_MORE_DECIDERS only (the dynamic / ledger / arpeggiato deciders and the head asking the dynamic's ink)
WT=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-adbdf0749393c9a46
LOCK=/private/tmp/claude-501/reengrave-replay.lock
OUT=$WT/out/lane-report/2383-r2
MADE=0
cleanup() {
  rm -f "$OUT"/A/work/*.mini-record.json "$OUT"/B/work/*.mini-record.json "$OUT"/A/work/*gathered* "$OUT"/B/work/*gathered* 2>/dev/null
  if [ "$MADE" = "1" ]; then rmdir "$LOCK" 2>/dev/null; fi
}
trap cleanup EXIT
mkdir -p "$OUT"
cd "$WT" || exit 1
while true; do
  if [ ! -d "$LOCK" ] && ! pgrep -f "run_nigh[t].sh" > /dev/null && ! pgrep -f "word-proof/ru[n].sh" > /dev/null && ! pgrep -f "run_r[6].sh" > /dev/null; then
    if mkdir "$LOCK" 2> /dev/null; then MADE=1; break; fi
  fi
  sleep 120
done
export OMR_SURYA_KEEP_ALIVE=0
cat > "$OUT/sample.json" <<'EOF'
{"what": "ROADMAP 2.383 r2 development control (NOT the frozen sample)", "seed": 2188, "n_per_plate": 3, "record_tag": "20261029-night",
 "plates": {"litolff": {"candidates": [1, 2, 4, 13], "pages": [2, 4, 13], "context_pages": [1]}, "brahms": {"candidates": [0, 2, 5], "pages": [2, 5], "context_pages": [0]}}}
EOF
export LANE_REPORT_SAMPLE="$OUT/sample.json"
{
  echo "2.383 r2 measure, tree $(git rev-parse --short HEAD), started $(date)"
  echo "== run A: OMR_WORD_OWN_INK=1 both arms; OFF vs (NAMED_INK + MORE_DECIDERS)"
  OMR_WORD_OWN_INK=1 python3 -m tools.omr.staged.lane_report --from gather --cell-map master --plates litolff,brahms --workers 2 \
      --flag OMR_INK_GATE_NAMED_INK --flag OMR_INK_GATE_MORE_DECIDERS --out "$OUT/A" > "$OUT/A.log" 2>&1
  grep -v "^$" "$OUT/A/report.txt" 2> /dev/null | cut -c1-400
  echo "-- tiles of the 24-tile sheet (run A)"
  python3 benchmarks/claim-order-2026-12/r2_tiles_check.py "$OUT/A/work" 2>&1
  for p in litolff brahms; do
    for arm in off on; do
      f="$OUT/A/work/$p.$arm.mini-record.json"
      [ -f "$f" ] && { echo "-- judged score A $p $arm"; python3 -m tools.omr.staged.judged score "$f" --doc $p 2>&1 | tail -6 | cut -c1-300; }
    done
  done
  for p in litolff brahms; do echo "-- gate removals A $p"; python3 benchmarks/claim-order-2026-12/r2_removals.py "$OUT/A/work" $p 2>&1 | tail -40 | cut -c1-300; done
  echo "== run B: default word reader; OFF vs MORE_DECIDERS"
  python3 -m tools.omr.staged.lane_report --from gather --cell-map master --plates litolff,brahms --workers 2 \
      --flag OMR_INK_GATE_MORE_DECIDERS --out "$OUT/B" > "$OUT/B.log" 2>&1
  grep -v "^$" "$OUT/B/report.txt" 2> /dev/null | cut -c1-400
  echo "-- tiles of the 24-tile sheet (run B)"
  python3 benchmarks/claim-order-2026-12/r2_tiles_check.py "$OUT/B/work" 2>&1
  for p in litolff brahms; do
    for arm in off on; do
      f="$OUT/B/work/$p.$arm.mini-record.json"
      [ -f "$f" ] && { echo "-- judged score B $p $arm"; python3 -m tools.omr.staged.judged score "$f" --doc $p 2>&1 | tail -6 | cut -c1-300; }
    done
  done
  for p in litolff brahms; do echo "-- gate removals B $p"; python3 benchmarks/claim-order-2026-12/r2_removals.py "$OUT/B/work" $p 2>&1 | tail -40 | cut -c1-300; done
  echo "finished $(date)"
} > "$OUT/summary.txt" 2>&1
