#!/bin/zsh
# ROADMAP 2.378 stage 3: the bench's first real use -- default against (a) barline before the detector's time-signature box, (b) hairpin before slur,
# (c) words before slurs. One page replay at a time (4 orders a page); about 3 min on Brahms p8, 6 min on Litolff p2. Outputs under out/claim-order-bench/first-runs/.
export OMR_SURYA_KEEP_ALIVE=0
cd "${0:A:h}/../.."
D=benchmarks/claim-order-2026-12
mkdir -p out/claim-order-bench
for pl in "brahms 8" "litolff 2"; do
  set -- ${=pl}
  python3 -m tools.omr.staged.claim_order bench $1 $2 --order default --order $D/order_barline_above_meter_box.json --order $D/order_hairpin_above_arc.json \
      --order $D/order_word_above_arc.json --out out/claim-order-bench/first-runs/$1.p$2 > out/claim-order-bench/first-runs-$1.p$2.txt 2>&1
done
echo ALLDONE > out/claim-order-bench/first-runs.done
