#!/bin/zsh
# varcmp.sh V -- bar truth: variant V (one switch off) as OFF, the full wide-read ON as ON, pages 2 4 6 8 9 10
S=/private/tmp/claude-501/s/939606582134/scratchpad; V=$1
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a9032957f80b2958c
ON=${2:-$S/r11/wide-litolff/work}
for p in 2 4 6 8 9 10; do
  python3 -m tools.omr.staged.bar_truth compare --plate litolff --page $p --off-symbols $S/r12/$V/litolff.on.symbols.json --on-symbols $ON/litolff.on.symbols.json \
    --json $S/r12/cmp-$V-p$p.json $S/r12/$V/litolff.on.musicxml $ON/litolff.on.musicxml > $S/r12/cmp-$V-p$p.txt 2>&1
done
python3 - $V <<'PY'
import json,sys,collections
S="/private/tmp/claude-501/s/939606582134/scratchpad/r12/"; V=sys.argv[1]; c=collections.Counter(); L=[]
for p in (2,4,6,8,9,10):
    for r in json.load(open(S+"cmp-%s-p%d.json"%(V,p)))["rows"]:
        if r["move"] in ("wrong->wrong",) : continue
        c[(r["kind"],r["move"])]+=1
        if r["kind"] in ("tie","slur","pitch","mark:word"): L.append((p,r["kind"],r["move"],r["where"],r["sub"],"T",r["truth"],"OFF",r["off"],"ON",r["on"],r.get("on_flag")))
print(V, "(OFF = this switch off, ON = all four on)")
for k,v in sorted(c.items()): print(" ",v,*k)
for l in L: print(*l)
PY
