#!/bin/zsh
# the switch-OFF half of the one-page read of Brahms p1 (the ON half is saved: p1.words.*)
P=/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL
T=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a7abe3486c230926e
LOCK=/Users/seanjohnson/Desktop/ReEngrave/library/_heavy-job.lock.d
PDF=/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf
export OMR_SURYA_KEEP_ALIVE=0 PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python
until mkdir $LOCK 2>/dev/null; do sleep 60; done
trap 'rm -f $LOCK/probe-EL; rmdir $LOCK' EXIT
trap 'exit 143' TERM INT HUP
echo "probe EL one-page read pid $$" > $LOCK/probe-EL
cd $T
date; PYTHONPATH=$T nice -n 5 python3 -u $P/allon-scripts/full_on.py $PDF 1 $P/p1.unset > $P/p1.unset.log 2>&1; echo unset rc $?
date
