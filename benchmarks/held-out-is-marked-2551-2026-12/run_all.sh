#!/bin/zsh
# Lane 2.551: re-export the four saved records OFF/ON (one record at a time, one process each), then engrave.
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-add759b9409db9a9e
export OMR_SURYA_KEEP_ALIVE=0
S=/private/tmp/claude-501/s/939606582134/scratchpad/2551
R=/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records
O=$S/arms
mkdir -p $O
for spec in "tch tchaikovsky4-jurgenson-mvt1-whole-20261215-fourth" "moz mozart40-barenreiter-mvt1-whole-20261214-third" \
            "lit beethoven5-litolff-mvt1-whole-20261213-night" "bra brahms1-breitkopf-mvt1-whole-20261213-night"; do
  set -- ${=spec}
  tag=$1; rec=$2
  if [ $tag = moz ]; then
    python3 $S/arms.py $R/$rec.record.json $O $tag "off=" "on=OMR_HELD_OUT_IS_MARKED:1" "off527=OMR_JOIN_BY_FIRST_LINEUP:1" \
      "on527=OMR_JOIN_BY_FIRST_LINEUP:1;OMR_HELD_OUT_IS_MARKED:1" > $O/$tag.log 2>&1
  elif [ $tag = lit -o $tag = bra ]; then
    python3 $S/arms.py $R/$rec.record.json $O $tag "off=" "on=OMR_HELD_OUT_IS_MARKED:1" --symbols > $O/$tag.log 2>&1
  else
    python3 $S/arms.py $R/$rec.record.json $O $tag "off=" "on=OMR_HELD_OUT_IS_MARKED:1" > $O/$tag.log 2>&1
  fi
  echo "$tag exit $?" >> $O/progress.txt
done
# engrave every arm except Mozart's 395-part fragments file (OFF of 2.527)
cd $O
for ly in *.ly; do
  case $ly in moz.off.ly|moz.on.ly) continue;; esac
  b=${ly%.ly}
  lilypond -dno-point-and-click -o $b $ly > $b.lily.log 2>&1
  echo "$b lilypond exit $? barcheck_failures $(grep -c 'barcheck failed' $b.lily.log) pages $(python3 -c "import sys;d=open('$b.pdf','rb').read();print(d.count(b'/Type /Page')-d.count(b'/Type /Pages'))" 2>/dev/null)" >> $O/progress.txt
done
echo ALLDONE >> $O/progress.txt
