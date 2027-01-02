#!/bin/zsh
# proof.sh BASE_TREE BRANCH_TREE slice... : per slice, base then branch (no sampler), compare file and every row, keep
# the sha of each and drop the rows files (hundreds of MB each). One process at a time, each only under load 15.
P=${0:a:h}
W=/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/l2770
BASE=$1; NEW=$2; shift 2
for s in "$@"; do
  zsh $P/arm.sh $BASE arm-base - $s
  zsh $P/arm.sh $NEW new - $s
  x=DIFFERS
  cmp -s $W/arm-base/$s.musicxml $W/new/$s.musicxml && x=same
  r=DIFFERS; cmp -s $W/arm-base/$s.rows.jsonl $W/new/$s.rows.jsonl && r=same
  echo "$s musicxml=$x rows=$r sha=$(shasum $W/new/$s.rows.jsonl | cut -c1-12) xmlsha=$(shasum $W/new/$s.musicxml | cut -c1-12)" >> $W/proof.txt
  [[ $r == same ]] && rm $W/arm-base/$s.rows.jsonl $W/new/$s.rows.jsonl
done
echo ALLDONE >> $W/proof.txt
