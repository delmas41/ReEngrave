#!/bin/bash
# one group at a time: strip the saved record, replay the post-pass reader ON, decide ON, compare with the lane's saved OFF and ON files
S=/private/tmp/claude-501/s/856574397030/scratchpad; L=$S/l2751; F=$S/l2751f; cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a7d0a1ae4a8395a75
export OMR_SURYA_KEEP_ALIVE=0 PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python; N=OMR_SIGN_READ_AT_ITS_OWN_NOTES_HEIGHT
mkdir -p $F/rp $F/arm
for spec in "$@"; do IFS=: read name plate pages <<< "$spec"
  [ "$(df -g / | tail -1 | awk '{print $4}')" -lt 30 ] && { echo STOP disk; exit 5; }
  if [ $name = litU ]; then python3 $L/slice.py /Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/beethoven5-litolff-fullsize-mvt1-whole-20261226-night.record.json $F/rp/$name.g.json $pages 2>&1 | tail -3
  else python3 $F/strip.py $S/l2726/reads/saved/$name.rec.json $F/rp/$name.g.json >/dev/null || continue; fi
  P=""; for p in ${pages//,/ }; do P="$P --page $p"; done
  env $N=1 nice -n 5 python3 -m tools.omr.staged.claim_order_replay --record $F/rp/$name.g.json --from gather_signs_before_notes $P --force --changed-switch $N --out $F/rp/$name.on.json 2>&1 | grep -v differs | tail -2
  nice -n 5 python3 $F/decide.py $F/rp/$name.on.json $F/arm/$name $plate $pages 2>&1 | grep -v Warning | tail -6
  rm -f $F/rp/$name.on.json
  d=$F/arm/$name; t=$plate; [ $plate = litolff ] && t=litolff-fullsize
  for x in musicxml ly; do cmp -s $L/arm/$name/$plate.on.$x $d/$plate.on.$x && echo "$name $x same as lane ON" || echo "$name $x DIFFERS from lane ON"; done
  python3 -m tools.omr.staged.bar_truth compare --plate $t $L/arm/$name/$plate.off.musicxml $d/$plate.on.musicxml --off-symbols $L/arm/$name/$plate.off.symbols.json --on-symbols $d/$plate.on.symbols.json > $d/bt.txt 2>&1
  grep -E "right->wrong +[1-9]|right->gone +[1-9]|unwritten->[a-z]+ +[1-9]|CHECK|FAIL|Error" $d/bt.txt | head
  python3 -m tools.omr.staged.judged score $d/$plate.on.mini-record.json --doc $t > $d/judged.on.txt 2>&1; diff $L/arm/$name/judged.on.txt $d/judged.on.txt >/dev/null && echo "$name judged tiles same as lane ON" || echo "$name judged DIFF"
  rm -f $d/*.mini-record.json $d/*.extra.json
  echo "DONE $name $(date +%H:%M)"
done
echo QUEUE END
