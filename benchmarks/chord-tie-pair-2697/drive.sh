#!/bin/bash
# usage: drive.sh "read:page ..." "arm ..."   (arms: unset one two both) -- one process at a time
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ae2cfa10eb66d0e71
for rp in $1; do
  read=${rp%%:*}; rest=${rp#*:}
  for arm in $2; do
    case $arm in unset) val="";; one) val="one";; two) val="two";; both) val="1";; esac
    args="$read ${rest//:/ } $arm"
    # page spec "page" or "page:slice:sys:staff"
    p=${rest%%:*}; extra=${rest#*:}; if [ "$extra" = "$rest" ]; then extra=""; else extra=${extra//:/ }; fi
    if [ -z "$val" ]; then env -u OMR_CHORD_TWO_TIES_READ_AS_A_PAIR python3 /private/tmp/claude-501/s/939606582134/scratchpad/lane-2697/page_run.py $read $p $arm $extra
    else OMR_CHORD_TWO_TIES_READ_AS_A_PAIR=$val python3 /private/tmp/claude-501/s/939606582134/scratchpad/lane-2697/page_run.py $read $p $arm $extra; fi 2>&1 | grep -v Warning | tail -4
  done
done
echo DRIVE DONE
