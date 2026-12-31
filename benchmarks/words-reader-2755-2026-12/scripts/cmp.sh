# cmp.sh NAME PAGE : control vs last night's ON file (is the replay faithful), ON vs rules, OFF (all 24 unset) vs rules
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a7abe3486c230926e; L=/Users/seanjohnson/Desktop/ReEngrave/library; P=$L/_manager-reads-1231/probeEL; n=$1; p=$2
case $n in bra*) pl=brahms;; *) pl=litolff-fullsize;; esac
U=$L/_manager-reads-1230/unset/$n.unset.musicxml; [ -f $U ] || U=$L/_manager-reads-1230/unset/$n.full.musicxml; O=$L/_manager-reads-1230/allon/$n.on.musicxml
go(){ PYTHONPATH=$PWD python3 $P/allon-scripts/bt.py compare --plate $pl --page $p --no-record $1 $2 --json $P/cmp.$n.p$p.$3.json > $P/cmp.$n.p$p.$3.txt 2>&1; echo "== $n p$p $3"; grep -E "RIGHT->|WRONG->|UNWRITTEN->|BAR TRUTH|Error" $P/cmp.$n.p$p.$3.txt | cut -c1-190; }
go $O $P/combined.$n.control.musicxml on-control; go $P/combined.$n.control.musicxml $P/combined.$n.rules.musicxml control-rules; go $U $P/combined.$n.rules.musicxml unset-rules
