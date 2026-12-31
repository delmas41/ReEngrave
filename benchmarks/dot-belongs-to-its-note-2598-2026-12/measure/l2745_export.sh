#!/bin/zsh
# usage: l2745_export.sh NAME... -- MusicXML/LilyPond from a saved gather: origin/main, this tree switch unset, "0" (OFF), and "1" (ON). Not a page read.
HERE=${0:A:h}; TREE=${HERE:h:h:h}
L=/Users/seanjohnson/Desktop/ReEngrave/library
W=$L/_manager-reads-1231/l2745; mkdir -p $W/maintree
git -C $TREE archive origin/main tools data | tar -x -C $W/maintree
for a in tools/omr/training/data; do [ -e $W/maintree/$a ] || true; done
A=$L/_scratch-saved-1231/manager-856574397030; C=$L/_scratch-saved-1231/prev-manager-939606582134/casebook-v2
typeset -A G=(bra1419u $A/l2737/rec/bra1419.unset.record.json bra1226 $C/bra1226.gathered.json)
for k in ${(k)parameters[(I)OMR_*]}; do [ $k = OMRNED_PYTHON ] || unset $k; done
export PYTHONHASHSEED=0
S=OMR_DOT_ONE_PART_LACKS_AND_OTHERS_PRINT_IS_BLUE
run() { python3 -u $HERE/l2745_replay.py $1 $G[$2] $W/x.$2.$3 > $W/x.$2.$3.log 2>&1; rm -f $W/x.$2.$3.pkl; }
for n in "$@"; do
  run $W/maintree $n main
  run $TREE $n unset
  env_off() { export $S=0; run $TREE $n off; unset $S; }; env_off
  export $S=1; run $TREE $n on; unset $S
  for f in musicxml ly; do
    cmp -s $W/x.$n.main.$f $W/x.$n.unset.$f && echo "$n $f unset == main" || echo "$n $f unset DIFFERS from main"
    cmp -s $W/x.$n.unset.$f $W/x.$n.off.$f && echo "$n $f off == unset" || echo "$n $f off DIFFERS"
    echo "$n $f ON diff lines: $(diff $W/x.$n.unset.$f $W/x.$n.on.$f | grep -c '^[<>]')"
  done >> $W/export.summary
done
echo ALLDONE >> $W/export.summary
