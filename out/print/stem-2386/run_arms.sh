#!/bin/zsh
# 2.386 micro measure: each flag alone on the pages where its cause stands (probe386.py; OFF arms are step0/*.all.json from run_step0.sh).
# Waits for the shared replay lock, holds it, releases on exit.
cd "$(dirname $0)/../../.."
export OMR_SURYA_KEEP_ALIVE=0
R=/Users/seanjohnson/Desktop/ReEngrave-measure-raw-1202/lane-2.386
LOCK=/private/tmp/claude-501/reengrave-replay.lock
while true; do
  if ! pgrep -f "loving-hellman-5d6a6a.*scratchpad/run_" >/dev/null && ! pgrep -f "lane_report.*OMR_HEADER_OWN_INK" >/dev/null; then
    mkdir $LOCK 2>/dev/null && break
  fi
  sleep 60
done
trap "rmdir $LOCK" EXIT
echo "lock taken $(date)" >> $R/arms.log
for pp in litolff:12 litolff:6 brahms:3; do
  pl=${pp%%:*}; pg=${pp##*:}
  OMR_STEM_FROM_PAGE_INK=1 python3 out/print/stem-2386/probe386.py $pl $pg $R/page1/$pl-p$pg.json >> $R/arms.log 2>&1
done
for pp in brahms:16 litolff:3; do
  pl=${pp%%:*}; pg=${pp##*:}
  OMR_STEM_ON_ITS_HEAD_IS_NOT_AN_ACCIDENTAL=1 python3 out/print/stem-2386/probe386.py $pl $pg $R/acc1/$pl-p$pg.json >> $R/arms.log 2>&1
done
echo "done $(date)" >> $R/arms.log
