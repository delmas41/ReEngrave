#!/bin/zsh
# ROADMAP 2.378 stage 3: did making `ink_consult` follow the order change any written file? The same three bench orders, replayed by the stage-2 page script on a
# `git archive` of origin/main (where `ink_consult` still reads `TIERS`), to be compared with the bench's own replays of this tree (`stage3_first_runs.sh`).
#   benchmarks/claim-order-2026-12/stage3_consult_control.sh MAIN_TREE_DIR
# One page at a time. Outputs under out/claim-order-bench/consult-control/<order>/.
export OMR_SURYA_KEEP_ALIVE=0
cd "${0:A:h}/../.."
TREE=$1
D=benchmarks/claim-order-2026-12
OUT=out/claim-order-bench/consult-control
for o in order_barline_above_meter_box order_hairpin_above_arc order_word_above_arc; do
  for pl in "brahms 8" "litolff 2"; do
    set -- ${=pl}
    OMR_CLAIM_ORDER_FILE=$D/$o.json STAGE2_TREE=$TREE python3 $D/stage2_page_run.py $1 $2 $OUT/$o 2>&1 | tail -1
  done
done
echo ALLDONE > $OUT/done
