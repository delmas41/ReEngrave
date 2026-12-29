#!/bin/bash
# lane 2.719: ONE real default-settings page read, GATHER to EXPORT.  gather.sh lit|bra PAGE on|unset.  Takes and releases NO lock and deletes nothing: the caller holds the slot.
S=/private/tmp/claude-501/s/939606582134/scratchpad; L=$S/l2719; ED=/Users/seanjohnson/Desktop/ReEngrave/library/editions; pl=$1; p=$2; arm=$3; o=$L/gather/$pl.p$p.$arm
if [ $pl = bra ]; then f=$ED/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf; cap=24
else f=$ED/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf; cap=12; fi
if [ "$(df -g / | tail -1 | awk '{print $4}')" -lt 60 ]; then echo "$pl p$p $arm NOT RUN: under 60 GB free"; exit 1; fi
cd $L/gtree || exit 1; t0=$(date +%s); env PYTHONPATH=$L/gtree python3 -u $L/gather_arm.py $f $p $o $arm > $o.log 2>&1 & pid=$!; peak=0; why=
while kill -0 $pid 2>/dev/null; do r=$(ps -o rss= -p $pid | awk '{printf "%d",$1/1048576}'); [ "${r:-0}" -gt $peak ] && peak=$r; if [ "${r:-0}" -ge $cap ]; then why="stopped: over $cap GB"; kill $pid; fi; sleep 5; done
wait $pid; echo "$pl p$p $arm rc=$? peak ${peak}GB $(( $(date +%s)-t0 ))s $why"
