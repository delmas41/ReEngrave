cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a9d7314a401c88bc4
t(){ python3 -m tools.omr.staged.note_journey read --plate $1 --pages $2 --record /private/tmp/claude-501/s/856574397030/scratchpad/l2726/reads/saved/$3.rec.json --export --out /private/tmp/claude-501/s/856574397030/scratchpad/probeEH/nj/$3 > /private/tmp/claude-501/s/856574397030/scratchpad/probeEH/nj/$3.log 2>&1; echo $3 $? >> /private/tmp/claude-501/s/856574397030/scratchpad/probeEH/nj/done.txt; }
t litolff-fullsize 5 lit45
t litolff-fullsize 1,2,3 lit03
t litolff-fullsize 7,8,9 lit69
t brahms 14 bra1314
t brahms 19 bra1819
t brahms 4,5 bra35
python3 -m tools.omr.staged.note_journey read --plate brahms --pages 1 --record /private/tmp/claude-501/s/856574397030/scratchpad/l2743/arm/brahms.bra01.mini-record.json --written /private/tmp/claude-501/s/856574397030/scratchpad/l2743/arm/brahms.bra01 --out /private/tmp/claude-501/s/856574397030/scratchpad/probeEH/nj/bra01 > /private/tmp/claude-501/s/856574397030/scratchpad/probeEH/nj/bra01.log 2>&1; echo bra01 $? >> /private/tmp/claude-501/s/856574397030/scratchpad/probeEH/nj/done.txt
