#!/bin/bash
# ROADMAP 2.378 stage 6m page proof: Brahms page 8 and Litolff page 2, each GATHERED for real (not the replay) with OMR_HAIRPIN_PAGE_INK unset (OFF) and =1 (ON), one gather at a
# time under the shared machine lock, then compared (stage6m_compare.py). Run from the worktree root:
#   nohup bash benchmarks/claim-order-2026-12/stage6m_run.sh > out/lane-report/s6m/run.log 2>&1 &
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
OUT="$ROOT/out/lane-report/s6m"
LOCK=/private/tmp/claude-501/reengrave-replay.lock
LIBR=/Users/seanjohnson/Desktop/ReEngrave/library
LIB="$LIBR/_shared-records"
pdf_of() { if [ "$1" = b8 ]; then echo "$LIBR/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"; else echo "$LIBR/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf"; fi; }
page_of() { if [ "$1" = b8 ]; then echo 8; else echo 2; fi; }
mkdir -p "$OUT"
export OMR_SURYA_KEEP_ALIVE=0 OMR_DETECTOR_CACHE="$LIB/detector-cache" OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python
for page in b8 l2; do
  for arm in off on; do
    t0=$(date +%s)
    until mkdir "$LOCK" 2>/dev/null; do sleep 30; done      # the lock is ours only once this mkdir succeeds
    echo "lock taken $(date +%T) for $page $arm (waited $(( $(date +%s) - t0 )) s)" | tee -a "$OUT/status.txt"
    if [ "$arm" = on ]; then export OMR_HAIRPIN_PAGE_INK=1; else unset OMR_HAIRPIN_PAGE_INK; fi
    python3 -u -m tools.omr.staged "$(pdf_of $page)" --pages "$(page_of $page)" --dpi 600 --weights auto --route-weights \
        --cell-map "$LIB/cell-maps" --out "$OUT/$page.$arm.record.json" --musicxml "$OUT/$page.$arm.musicxml" > "$OUT/gather.$page.$arm.log" 2>&1
    rc=$?
    rmdir "$LOCK"                                            # released the moment this gather ends (our own mkdir made it)
    echo "rc=$rc released $(date +%T) ($page $arm)" | tee -a "$OUT/status.txt"
  done
done
unset OMR_HAIRPIN_PAGE_INK
python3 benchmarks/claim-order-2026-12/stage6m_compare.py "$OUT" > "$OUT/summary.txt" 2>&1
echo "done $(date +%T)" | tee -a "$OUT/status.txt"
