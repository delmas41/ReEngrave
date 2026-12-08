#!/bin/zsh
# 2.386 step 0: one saved page at a time on this tree (probe386.py); waits for the shared replay lock, holds it, releases on exit.
cd "$(dirname $0)/../../.."
export OMR_SURYA_KEEP_ALIVE=0
OUT=${OUT:-/Users/seanjohnson/Desktop/ReEngrave-measure-raw-1202/lane-2.386/step0}
LOCK=/private/tmp/claude-501/reengrave-replay.lock
mkdir -p $OUT
while true; do
  if ! pgrep -f "loving-hellman-5d6a6a.*scratchpad/run_" >/dev/null && ! pgrep -f "lane_report.*OMR_HEADER_OWN_INK" >/dev/null; then
    mkdir $LOCK 2>/dev/null && break
  fi
  sleep 60
done
trap "rmdir $LOCK" EXIT
echo "lock taken $(date)" >> $OUT/run.log
for pp in ${=PAGES:-"brahms:3 brahms:4 brahms:16 brahms:23 litolff:3 litolff:12 litolff:15 brahms:2 brahms:24 brahms:5 litolff:6 litolff:13 litolff:8 litolff:9"}; do
  pl=${pp%%:*}; pg=${pp##*:}
  python3 out/print/stem-2386/probe386.py $pl $pg $OUT/$pl-p$pg.json >> $OUT/run.log 2>&1
done
echo "done $(date)" >> $OUT/run.log
