cd /private/tmp/claude-501/s/939606582134/scratchpad/gwt7
export OMR_SURYA_KEEP_ALIVE=0 OMR_CLEF_CHANGE_BAR_FROM_ITS_INK=1
PLATES=litolff python3 benchmarks/notehead-place-from-ink-2593-2026-12/read2/run_r2.py "/private/tmp/claude-501/s/939606582134/scratchpad/gwt7" /private/tmp/claude-501/s/939606582134/scratchpad/read2593r7 OMR_HEAD_PLACE_FROM_INK > /private/tmp/claude-501/s/939606582134/scratchpad/read2593r7/d1.log 2>&1
PLATES=brahms python3 benchmarks/notehead-place-from-ink-2593-2026-12/read2/run_r2.py "/private/tmp/claude-501/s/939606582134/scratchpad/gwt7" /private/tmp/claude-501/s/939606582134/scratchpad/read2593r7 OMR_HEAD_PLACE_FROM_INK > /private/tmp/claude-501/s/939606582134/scratchpad/read2593r7/d2.log 2>&1
echo ALLDONE > /private/tmp/claude-501/s/939606582134/scratchpad/read2593r7/done
