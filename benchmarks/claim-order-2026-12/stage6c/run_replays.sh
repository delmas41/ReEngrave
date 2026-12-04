#!/bin/sh
# ROADMAP 2.378 stage 6c: the one-page replay (`claim_order replay`) of the bracket switch, ON against the saved page and the no-change re-read, one page at a time.
# Unattended: writes out/lane-report/s6c/replay/<plate><page>.txt and a one-line-per-page summary. Not a gather (no detector, no OCR): needs no machine lock.
cd "$(dirname "$0")/../../.." || exit 1
export OMR_SURYA_KEEP_ALIVE=0
mkdir -p out/lane-report/s6c/replay
: > out/lane-report/s6c/replay/summary.txt
for a in "$@"; do
  plate=${a%%:*}; page=${a##*:}
  python3 -m tools.omr.staged.claim_order replay "$plate" "$page" --env OMR_BRACKET_OWN_INK=1 --out "out/lane-report/s6c/replay/$plate$page" > "out/lane-report/s6c/replay/$plate$page.txt" 2>&1
  echo "$plate p$page exit $?" >> out/lane-report/s6c/replay/summary.txt
done
echo ALLDONE >> out/lane-report/s6c/replay/summary.txt
