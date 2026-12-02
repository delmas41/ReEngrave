#!/bin/zsh
# ROADMAP 2.369 r3: one arm over the judged arc tiles' pages, one page per process, serially (micro tests). Flags come from the caller's env.
#   ARM=off   benchmarks/arc-unwitnessed-2026-11/r3_arm.sh
#   ARM=r2on OMR_ARC_SECOND_IS_NOT_BETWEEN=1 OMR_ARC_END_AT_STEM_INK=1 OMR_ARC_END_AT_REACHED_COLUMN=1 benchmarks/arc-unwitnessed-2026-11/r3_arm.sh
# Pages: LITOLFF / BRAHMS env override the judged tiles' pages.
cd "${0:A:h}/../.."
export OMR_SURYA_KEEP_ALIVE=0
OUT=/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-runs/$ARM
mkdir -p $OUT
for p in ${=${LITOLFF:-2 3 4 5 6 7 8 9 10 11 12 13 15 16}}; do python3 benchmarks/arc-unwitnessed-2026-11/r3_page_run.py litolff $p $OUT 2>&1 | tail -1; done
for p in ${=${BRAHMS:-2 3 5 6 7 8 11 13 15 16 17 19 21 23 26}}; do python3 benchmarks/arc-unwitnessed-2026-11/r3_page_run.py brahms $p $OUT 2>&1 | tail -1; done
python3 benchmarks/arc-unwitnessed-2026-11/score_judged_arcs.py $OUT --label $ARM --json $OUT/score.json > $OUT/score.txt
head -4 $OUT/score.txt
