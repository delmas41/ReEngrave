#!/bin/zsh
# arm.sh TREE OUTNAME SAMPLED(comma list or -) slice... : one slice at a time, each started only under load 15, nice 19
P=${0:a:h}
W=/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/l2770
TREE=$1; OUT=$2; SAMP=$3; shift 3
mkdir -p $W/$OUT
for s in "$@"; do
  while (( $(sysctl -n vm.loadavg | awk '{print ($2>=15) ? 1 : 0}') )); do sleep 30; done
  extra=""
  [[ ",$SAMP," == *",$s,"* ]] && extra="--sample"
  echo "$OUT $s start $(date +%T) $(sysctl -n vm.loadavg)" >> $W/status.txt
  env PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 nice -n 19 python3 $P/run.py $TREE $s $W/$OUT/$s $extra > $W/$OUT/$s.log 2>&1
  echo "$OUT $s done rc=$? $(date +%T) $(tail -1 $W/$OUT/$s.log | cut -c1-200)" >> $W/status.txt
done
