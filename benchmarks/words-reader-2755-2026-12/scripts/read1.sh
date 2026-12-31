#!/bin/zsh
P=/private/tmp/claude-501/s/856574397030/scratchpad/probeEL
T=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a075ebf3d18b5c336
LOCK=/private/tmp/claude-501/s/939606582134/scratchpad/heavy-job.lock.d
PDF=/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf
export OMR_SURYA_KEEP_ALIVE=0 PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python
until mkdir $LOCK 2>/dev/null; do sleep 30; done
trap 'rm -f $LOCK/who; rmdir $LOCK' EXIT
echo "probe EL one-page read pid $$" > $LOCK/who
cd $T
date; PYTHONPATH=$T nice -n 5 python3 -u $P/../allon/full_on.py $PDF 1 $P/p1.words OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE=1 > $P/p1.words.log 2>&1; echo words rc $?
date; PYTHONPATH=$T nice -n 5 python3 -u $P/../allon/full_on.py $PDF 1 $P/p1.unset > $P/p1.unset.log 2>&1; echo unset rc $?
date
