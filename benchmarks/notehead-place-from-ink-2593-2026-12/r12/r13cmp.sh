#!/bin/zsh
# nevercmp.sh -- main's bar_truth: the shared e05e3d7a6 baseline OFF against the r12 replay ON, Litolff pages 2 4 6 8 9 10
S=/private/tmp/claude-501/s/939606582134/scratchpad
B=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a9032957f80b2958c/library/_shared-records/sample-baselines/e05e3d7a6cd116eb18c65f8e4aa6bbb99849cbda/litolff
ON=$S/r12/r13
cd $S/mainT
for p in 2 4 6 8 9 10; do
  python3 -m tools.omr.staged.bar_truth compare --plate litolff --page $p --off-symbols $B/litolff.off.symbols.json --on-symbols $ON/litolff.on.symbols.json \
    --json $S/r12/r13-p$p.json $B/litolff.off.musicxml $ON/litolff.on.musicxml > $S/r12/r13-p$p.txt 2>&1
done
python3 - <<'PY'
import json, collections
S = "/private/tmp/claude-501/s/939606582134/scratchpad/r12/"
c = collections.Counter(); L = []
for p in (2, 4, 6, 8, 9, 10):
    for r in json.load(open(S + "r13-p%d.json" % p))["rows"]:
        if r["move"] == "wrong->wrong": continue
        c[(r["kind"], r["move"])] += 1
        if r["move"] in ("right->wrong", "right->gone", "unwritten->wrong") and r["kind"] != "mark:word" or r["kind"] in ("pitch",) and r["move"] != "wrong->right":
            L.append((p, r["kind"], r["move"], r["where"], r["sub"], "T", r["truth"], "OFF", r["off"], "ON", r["on"], r.get("on_flag"), r.get("seen")))
for k, v in sorted(c.items()): print(v, *k)
for l in L: print(*l)
PY
