#!/bin/bash
# ROADMAP 2.378 stage 6g page proof: Brahms p8 gathered with OMR_GATHER_LEDGER_EARLY unset (OFF) and =1 (ON), one gather at a time under the shared lock, then compared.
# Run from the worktree root:  nohup bash benchmarks/claim-order-2026-12/stage6g_run.sh > out/lane-report/s6g/run.log 2>&1 &
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
OUT="$ROOT/out/lane-report/s6g"
LOCK=/private/tmp/claude-501/reengrave-replay.lock
PDF=/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf
LIB=/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records
mkdir -p "$OUT"
export OMR_SURYA_KEEP_ALIVE=0 OMR_DETECTOR_CACHE="$LIB/detector-cache" OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python
for arm in off on; do
  t0=$(date +%s)
  until mkdir "$LOCK" 2>/dev/null; do sleep 30; done      # the lock is ours only once this mkdir succeeds
  echo "$(date +%T) lock taken for $arm (waited $(( $(date +%s) - t0 )) s)"
  if [ "$arm" = on ]; then export OMR_GATHER_LEDGER_EARLY=1; else unset OMR_GATHER_LEDGER_EARLY; fi
  S6G_PROBE="$OUT/probe.$arm.json" python3 -u benchmarks/claim-order-2026-12/stage6g_proof_main.py "$PDF" --pages 8 --dpi 600 --weights auto --route-weights \
      --cell-map "$LIB/cell-maps" --out "$OUT/b8.$arm.record.json" --musicxml "$OUT/b8.$arm.musicxml" > "$OUT/gather.$arm.log" 2>&1
  echo "$(date +%T) $arm gather exit $?"
  rmdir "$LOCK"                                            # released the moment this gather ends
done
python3 benchmarks/claim-order-2026-12/stage6g_compare.py "$OUT" > "$OUT/summary.txt" 2>&1
echo "$(date +%T) done"
