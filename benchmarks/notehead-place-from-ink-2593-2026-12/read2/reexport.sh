# Re-adjudicate a kept gathered record (no new gather), then export it: reexport.sh SCRATCH PLATE ARM PAGES
S=$1; P=$2; A=$3; PG=$4; F=0; [ "$A" = on ] && F=1
export OMR_SURYA_KEEP_ALIVE=0 OMR_HEAD_PLACE_FROM_INK=$F
PYTHONPATH=. python3 benchmarks/notehead-place-from-ink-2593-2026-12/read2/readj.py $S/$A/$P.$A.gathered.record.json $S/$A/$P.$A.readj.record.json || exit 1
python3 -u -m tools.omr.staged.lane_report arm --plate $P --arm $A --pages $PG --gathered $S/$A/$P.$A.readj.record.json --from gather --work $S/$A > $S/$A/$P.arm.log 2>&1
echo rc=$?
